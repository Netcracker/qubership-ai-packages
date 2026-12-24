import { test } from 'node:test'
import assert from 'node:assert/strict'
import { mkdirSync, rmSync, writeFileSync } from 'node:fs'
import { spawnSync } from 'node:child_process'
import { DatabaseSync } from 'node:sqlite'
import { join } from 'node:path'
import { extract, planRates } from '../../agent-packages/allowance/.apm/skills/allowance/scripts/plans.mjs'
import { catalog } from '../../agent-packages/allowance/.apm/skills/allowance/scripts/prices.mjs'
import { claudeSession, cliPath, fixture } from './fixture.mjs'

const task = ['--session', 'task:demo']
// The bundled price of this model is $4 per million input tokens and $5 per million cache-write tokens.
const opus5 = 'claude-opus-5-5'
// No bundled price and no weekly equivalent exists for this one.
const opus6 = 'claude-opus-5-6'
const sol = 'gpt-6.2-sol'
const opus6Price = opus6 + '=input:5,cache_read:0.5,output:25'

const reserve = (home, model, usd) => ['reserve', '--case-dir', home, '--model', model, '--estimate', `${model}=${usd}`]

// A T3 thread whose Claude session holds no usage, and its child, both named after their native sessions.
function t3Threads(home, env) {
  const folder = join(home, '.t3/userdata')
  mkdirSync(folder, { recursive: true })
  const path = join(folder, 'statev2.sqlite')
  const db = new DatabaseSync(path)
  db.exec(`CREATE TABLE orchestration_v2_projection_subagents(thread_id,child_thread_id);
    INSERT INTO orchestration_v2_projection_subagents VALUES ('root','child');
    CREATE TABLE orchestration_v2_projection_provider_threads(thread_id,driver,payload_json);`)
  const projects = join(home, '.claude/projects/work')
  mkdirSync(projects, { recursive: true })
  for (const id of ['root', 'child']) {
    const native = JSON.stringify({ nativeThreadRef: { nativeId: id } })
    db.prepare('INSERT INTO orchestration_v2_projection_provider_threads VALUES(?,?,?)').run(id, 'claudeAgent', native)
    writeFileSync(join(projects, id + '.jsonl'), '')
  }
  db.close()
  env.T3CODE_THREAD_ID = 'root'
  return { database: path, childTranscript: join(projects, 'child.jsonl') }
}

test('a planned amount stays known when the session used the same model without a price', (t) => {
  const { home, env, invoke } = fixture(t)
  const session = claudeSession(home, env, null)
  invoke(0, 'start', '--usd', '10')
  session.write(opus6, 1000)
  const { models, batch } = invoke(1, 'budget', '--estimate', opus6 + '=5')
  assert.deepEqual([models[0].usd, batch.models[0].usd], [null, 5])
})

test('a budget stopped without the transcript of a child reports a lower bound and no verdict', (t) => {
  const { home, env, invoke, text } = fixture(t)
  const { childTranscript } = t3Threads(home, env)
  invoke(0, 'start', '--usd', '10')
  const { attempt } = invoke(0, ...reserve(home, 'opus', 1))
  invoke(0, 'settle', '--attempt', attempt, '--actual', 'opus=0.5')
  rmSync(childTranscript)
  const r = invoke(1, 'stop')
  assert.deepEqual(
    [r.known_usd, r.fits, r.remaining_usd, r.incomplete],
    [0.5, null, null, ['Missing transcript for claudeAgent:child']],
  )
  assert.doesNotMatch(text('history').stdout, /Within budget|OVER BUDGET/)
})

for (const [condition, damage] of [
  ['missing', (file) => rmSync(file)],
  ['not a database', (file) => writeFileSync(file, 'private words '.repeat(100))],
])
  test(`with a T3 database that is ${condition}, a child settles its run and launches no other`, (t) => {
    const { home, env, invoke } = fixture(t)
    const { database } = t3Threads(home, env)
    invoke(0, 'start', '--usd', '10')
    env.T3CODE_THREAD_ID = 'child'
    const { attempt } = invoke(0, ...reserve(home, 'opus', 1))
    damage(database)
    invoke(2, ...reserve(home, 'opus', 1))
    const settled = invoke(1, 'settle', '--attempt', attempt, '--actual', 'opus=0.5')
    assert.deepEqual([settled.scope, settled.known_usd, settled.pending], ['t3:root', 0.5, []])
    env.T3CODE_THREAD_ID = 'root'
    assert.equal(invoke(1, 'stop').known_usd, 0.5)
  })

test('stop prints for each pending run the command that settles it', (t) => {
  const { home, env, invoke, text } = fixture(t)
  invoke(0, 'start', ...task, '--usd', '10')
  invoke(0, ...reserve(home, 'opus', 1), ...task)
  invoke(0, ...reserve(home, 'sonnet', 2), ...task)
  const refused = text('stop', ...task)
  assert.equal(refused.status, 2)
  const commands = refused.stderr.split('\n').filter((line) => line.startsWith('node '))
  assert.equal(commands.length, 2, refused.stderr)
  for (const command of commands) {
    const r = spawnSync('sh', ['-c', command.replace('=USD', '=0.25')], { env, encoding: 'utf8' })
    assert.equal(r.status, 0, command + '\n' + r.stderr)
  }
  assert.equal(invoke(0, 'stop', ...task).known_usd, 0.5)
})

test('usage that disappears from the transcript is noticed while a run is pending', (t) => {
  const { home, env, invoke } = fixture(t)
  const session = claudeSession(home, env, opus5, 100000)
  invoke(0, 'start', '--usd', '10')
  invoke(0, ...reserve(home, opus5, 1))
  session.write(opus5, 50000)
  assert.deepEqual(invoke(1, 'status').warnings, ['History changed for ' + opus5])
})

test('a reservation is shown apart from the recorded spend of its model', (t) => {
  const { home, invoke, text } = fixture(t)
  invoke(0, 'start', ...task, '--usd', '10')
  const { attempt } = invoke(0, ...reserve(home, 'opus', 1), ...task)
  invoke(0, 'settle', ...task, '--attempt', attempt, '--actual', 'opus=0.5')
  invoke(0, ...reserve(home, 'opus', 2), ...task)
  const { stdout } = text('status', ...task)
  assert.match(stdout, /^claude opus \$2\.5000 unknown tokens including \$2\.0000 reserved$/m)
  assert.match(stdout, /^Known API equivalent: \$0\.5000$/m)
  assert.match(stdout, /^Including reservations: \$2\.5000$/m)
})

test('the limits in the report say that they include reservations only while a run is pending', (t) => {
  const { home, invoke, text } = fixture(t)
  invoke(0, 'start', ...task, '--usd', '10', '--claude', '10%', '--weekly', 'opus=100')
  const limits = () => text('status', ...task).stdout.split('\n').filter((line) => / of .* remaining /.test(line))
  assert.deepEqual(limits(), [
    'usd $0.0000 used of $10.0000 remaining $10.0000',
    'claude 0.0000% used of 10.0000% remaining 10.0000%',
  ])
  invoke(0, ...reserve(home, 'opus', 2), ...task)
  assert.deepEqual(limits(), [
    'usd $2.0000 used of $10.0000 remaining $8.0000 (including reservations)',
    'claude 2.0000% used of 10.0000% remaining 8.0000% (including reservations)',
  ])
})

test('a limit of a provider without pending runs says nothing about reservations', (t) => {
  const { home, invoke, text } = fixture(t)
  invoke(0, 'start', ...task, '--claude', '10%', '--codex', '10%', '--weekly', 'opus=100', '--codex-weekly-usd', '100')
  invoke(0, ...reserve(home, 'opus', 2), ...task)
  const { stdout } = text('status', ...task)
  assert.match(stdout, /^codex 0\.0000% used of 10\.0000% remaining 10\.0000%$/m)
  assert.match(stdout, /^codex shared remainder: codex \$10\.0000$/m)
  assert.match(stdout, /^claude shared remainder after reservations: opus \$8\.0000$/m)
})

test('a dollar limit shared with a pending run marks the remainder of the other provider', (t) => {
  const { home, invoke, text } = fixture(t)
  invoke(0, 'start', ...task, '--usd', '10', '--codex', '50%', '--codex-weekly-usd', '100')
  invoke(0, 'extend', ...task, '--weekly', 'opus=100')
  invoke(0, ...reserve(home, 'opus', 2), ...task)
  assert.match(text('status', ...task).stdout, /^codex shared remainder after reservations: codex \$8\.0000$/m)
})

test('a refused launch says that the remainder leaves out the reservations of other runs', (t) => {
  const { home, invoke, text } = fixture(t)
  invoke(0, 'start', ...task, '--usd', '10')
  invoke(0, ...reserve(home, 'opus', 2), ...task)
  const { stderr } = text(...reserve(home, 'opus', 9), ...task)
  assert.match(stderr, /usd has \$8\.0000 left of \$10\.0000 after reservations and the estimate takes \$9\.0000/)
})

test('the tree is reported as unavailable when a child lost usage that the baseline counts', (t) => {
  const { home, env, invoke, text } = fixture(t)
  const { childTranscript } = t3Threads(home, env)
  const message = { id: 'a', model: opus5, usage: { input_tokens: 1000, output_tokens: 0 } }
  writeFileSync(childTranscript, JSON.stringify({ type: 'assistant', message }))
  invoke(0, 'start', '--usd', '10')
  writeFileSync(childTranscript, '')
  const r = text('status', '--tree')
  assert.equal(r.status, 1)
  assert.match(r.stderr, /^Breakdown unavailable\. Use status --total --tree for transcript history\.$/m)
})

test('the tree is reported as unavailable when the main session grew by more than a child lost', (t) => {
  const { home, env, invoke, text } = fixture(t)
  const { childTranscript } = t3Threads(home, env)
  const write = (file, id, tokens) => {
    const message = { id, model: opus5, usage: { input_tokens: tokens, output_tokens: 0 } }
    writeFileSync(file, JSON.stringify({ type: 'assistant', message }))
  }
  const main = join(home, '.claude/projects/work/root.jsonl')
  write(main, 'a', 1000)
  write(childTranscript, 'b', 1000)
  invoke(0, 'start', '--usd', '10')
  write(main, 'a', 3000)
  write(childTranscript, 'b', 500)
  assert.match(text('status', '--tree').stderr, /^Breakdown unavailable\./m)
})

test('a refused launch names the limit, what is left of it and where the estimate comes from', (t) => {
  const { home, invoke, text } = fixture(t)
  invoke(0, 'start', ...task, '--usd', '2', '--default-estimate', 'opus=3')
  const r = text('reserve', ...task, '--case-dir', home, '--model', 'opus')
  assert.equal(r.status, 3)
  assert.match(
    r.stderr,
    /^Not launched: the \$3\.0000 estimate for opus \(--default-estimate of the budget\) .*usd has \$2\.0000 left of \$2\.0000 and the estimate takes \$3\.0000/,
  )
})

test('an active budget keeps the prices it started with after the cached catalog changes', (t) => {
  const { home, env, invoke } = fixture(t)
  const cache = (input) =>
    writeFileSync(join(home, 'prices.json'), JSON.stringify({ time: Date.now(), rates: { [opus5]: { input, cache_read: 0.2, output: 20, cache_write: 5, cache_write_long: 8, threshold: null } } }))
  const session = claudeSession(home, env, null)
  cache(4)
  invoke(0, 'start', '--usd', '10')
  cache(40)
  session.write(opus5, 100000)
  assert.equal(invoke(0, 'status').known_usd, 0.4)
  assert.equal(invoke(0, 'status', '--total').known_usd, 4, 'the whole session uses the cached catalog')
})

test('extend --price adds a cache-write price the budget lacks', (t) => {
  const { home, env, invoke } = fixture(t)
  const { file } = claudeSession(home, env, null)
  invoke(0, 'start', '--usd', '10', '--price', opus6Price)
  const usage = { input_tokens: 0, output_tokens: 0, cache_creation_input_tokens: 100000 }
  writeFileSync(file, JSON.stringify({ type: 'assistant', message: { id: 'a', model: opus6, usage } }))
  assert.deepEqual(invoke(1, 'status').warnings, [`Unknown cost for ${opus6}: no price for cache_write`])
  invoke(0, 'extend', '--price', opus6 + '=cache_write:6')
  assert.equal(invoke(0, 'status').known_usd, 0.6)
})

// 200000 cache-read tokens are above the 100000-token threshold of this model, which has a long-context price for a
// five-minute cache write ($0.625) and none for a one-hour write.
const haiku = 'claude-haiku-5-5'
const haikuPrice = haiku + '=input:0.1,cache_read:0.01,output:0.5'
function longRequest(home, env, cacheCreation, cacheRead = 200000) {
  const { file } = claudeSession(home, env, null)
  const usage = {
    input_tokens: 0,
    output_tokens: 0,
    cache_read_input_tokens: cacheRead,
    cache_creation_input_tokens: 100000,
    cache_creation: cacheCreation,
  }
  writeFileSync(file, JSON.stringify({ type: 'assistant', message: { id: 'a', model: haiku, usage } }))
}
const hourWrites = { ephemeral_1h_input_tokens: 100000, ephemeral_5m_input_tokens: 0 }

test('a one-hour price for ordinary requests leaves the cost of a long-context request unknown', (t) => {
  const { home, env, invoke } = fixture(t)
  longRequest(home, env, hourWrites)
  const { models, warnings } = invoke(1, 'status', '--price', haikuPrice + ',cache_write_long:0.2')
  assert.equal(models[0].usd, null)
  assert.deepEqual(warnings, [`Unknown cost for ${haiku}: no price for above_cache_write_long`])
})

test('extend --price adds only the one-hour price of long-context requests', (t) => {
  const { home, env, invoke } = fixture(t)
  claudeSession(home, env, null)
  invoke(0, 'start', '--usd', '10')
  invoke(0, 'extend', '--price', haiku + '=above_cache_write_long:1')
  longRequest(home, env, hourWrites)
  // $0.05 per million for the cache read above the threshold, and the supplied $1 for the write.
  assert.equal(invoke(0, 'status').known_usd, 0.11)
  // Without the cache read, the request is not above the threshold and costs the $0.20 per million pinned at start.
  longRequest(home, env, hourWrites, 0)
  assert.equal(invoke(0, 'status').known_usd, 0.02)
})

test('extend --price accepts the values it already saved', (t) => {
  const { invoke } = fixture(t)
  invoke(0, 'start', ...task, '--usd', '10')
  const priced = ['extend', ...task, '--price', haiku + '=cache_write_long:0.2,above_cache_write_long:1']
  invoke(0, ...priced)
  invoke(0, ...priced)
})

test('a refusal to change a price lists the prices of both context sizes', (t) => {
  const { invoke, text } = fixture(t)
  invoke(0, 'start', ...task, '--usd', '10')
  const r = text('extend', ...task, '--price', haiku + '=above_input:1')
  assert.equal(r.status, 2)
  assert.match(r.stderr, /cache_write_long:0\.2,threshold:100000,above_input:0\.5,/)
})

test('a long-context price is refused for a model without a long-context threshold', (t) => {
  const { invoke, text } = fixture(t)
  invoke(0, 'start', ...task, '--usd', '10')
  const r = text('extend', ...task, '--price', opus5 + '=above_input:8')
  assert.equal(r.status, 2)
  assert.match(r.stderr, new RegExp(opus5 + ' has no long-context threshold'))
})

test('a supplied cache-write price does not replace the long-context price of the catalog', (t) => {
  const { home, env, invoke } = fixture(t)
  longRequest(home, env, { ephemeral_1h_input_tokens: 0, ephemeral_5m_input_tokens: 100000 })
  assert.equal(invoke(0, 'status', '--price', haikuPrice + ',cache_write:0.125').known_usd, 0.0725)
})

test('a model without a weekly equivalent is named at start and gets one from extend --weekly', (t) => {
  const { home, env, invoke } = fixture(t)
  const session = claudeSession(home, env, opus6, 100000)
  const weekly = ['--weekly', opus5 + '=100']
  const started = invoke(0, 'start', '--claude', '10%', ...weekly, '--price', opus6Price)
  assert.deepEqual(started.missing_weekly, [opus6])
  session.write(opus6, 300000)
  assert.deepEqual(invoke(1, 'status').warnings, ['Missing weekly USD equivalent for ' + opus6])
  invoke(0, 'extend', '--weekly', opus6 + '=50')
  assert.equal(invoke(0, 'status').limits.claude.spent, 2)
})

test('extend --weekly refuses to change an equivalent the budget started with', (t) => {
  const { invoke } = fixture(t)
  invoke(0, 'start', ...task, '--claude', '10%', '--weekly', opus5 + '=100')
  invoke(2, 'extend', ...task, '--weekly', opus5 + '=200')
  assert.equal(invoke(0, 'status', ...task).alternatives.claude[opus5], 10)
})

test('extend --weekly refuses a model that the default of its provider already covers', (t) => {
  const { home, env, invoke } = fixture(t)
  const session = claudeSession(home, env, null)
  invoke(0, 'start', '--claude', '1%', '--claude-weekly-usd', '100')
  session.write(opus5, 500000)
  invoke(2, 'extend', '--weekly', opus5 + '=100000')
  assert.equal(invoke(3, 'status').limits.claude.spent, 2)
})

const misspelled = 'claude-opus-5.5'
const unlisted = /Warning: weekly USD equivalent for claude-opus-5\.5: neither/
for (const command of [
  ['start', ...task, '--claude', '1%'],
  ['status', '--session', 'claude:test'],
  ['budget', '--claude', '1%', '--claude-weekly-usd', '1000', '--estimate', opus5 + '=8'],
])
  test(`${command[0]} warns about a weekly equivalent for a model that nothing lists`, (t) => {
    const { home, env, text } = fixture(t)
    claudeSession(home, env, opus5, 1000)
    const r = text(...command, '--weekly', misspelled + '=500')
    assert.equal(r.status, 0, r.stderr)
    assert.match(r.stderr, unlisted)
  })

test('extend warns about a weekly equivalent for a model that nothing lists', (t) => {
  const { invoke, text } = fixture(t)
  invoke(0, 'start', ...task, '--claude', '1%', '--weekly', 'sonnet=100')
  assert.match(text('extend', ...task, '--weekly', misspelled + '=500').stderr, unlisted)
})

test('weekly.json is checked for models that nothing lists', (t) => {
  const { home, env, text } = fixture(t)
  claudeSession(home, env, opus5, 1000)
  writeFileSync(join(home, 'weekly.json'), JSON.stringify({ claude: 1000, opus: 500, [misspelled]: 500 }))
  const r = text('status')
  assert.equal(r.status, 0, r.stderr)
  assert.match(r.stderr, unlisted)
})

for (const [source, model, ...options] of [
  ['the bundled prices', opus5],
  ['the plan data alone', 'gemini-4-neon'],
  ['the aliases', 'fable'],
  ['the session alone', 'claude-in-session'],
  ['a --price of the same command', opus6, '--price', opus6Price + ',threshold:1000000'],
  ['an estimate of the same command', opus6, '--estimate', opus6 + '=1'],
])
  test(`a weekly equivalent for a model from ${source} gives no warning`, (t) => {
    const { home, env, text } = fixture(t)
    claudeSession(home, env, 'claude-in-session', 1000)
    const session = ['--price', 'claude-in-session=input:1,cache_read:1,output:1,threshold:1000000']
    const command = options[0] === '--estimate' ? ['budget', '--claude', '10%'] : ['status', ...session]
    const r = text(...command, '--weekly', model + '=100', ...options)
    assert.deepEqual([r.status, r.stderr], [0, ''])
  })

test('a weekly equivalent for a model that only the catalog lists gives no warning', (t) => {
  const { home, env, text } = fixture(t)
  serveCatalog(home, env, listed, { input: 1, output: 1 })
  const r = text('budget', '--claude', '10%', '--weekly', listed + '=100', '--estimate', opus5 + '=1', '--claude-weekly-usd', '100')
  assert.deepEqual([r.status, r.stderr], [0, ''])
})

test('extend gives no warning about a model that --default-estimate named at start', (t) => {
  const { invoke, text } = fixture(t)
  invoke(0, 'start', ...task, '--claude', '10%', '--weekly', opus5 + '=100', '--default-estimate', opus6 + '=1')
  const r = text('extend', ...task, '--weekly', opus6 + '=100')
  assert.deepEqual([r.status, r.stderr], [0, ''])
})

for (const [other, name] of [
  ['another version', misspelled],
  ['its alias', 'opus'],
  ['another provider', sol],
])
  test(`a run is not settled under ${other} of the reserved model`, (t) => {
    const { home, invoke, text } = fixture(t)
    invoke(0, 'start', ...task, '--claude', '1%', '--weekly', opus5 + '=500')
    const { attempt } = invoke(0, ...reserve(home, opus5, 1), ...task)
    const r = text('settle', ...task, '--attempt', attempt, '--actual', name + '=4')
    assert.equal(r.status, 2)
    assert.match(r.stderr, new RegExp(`reserved ${opus5}, not ${name}`))
    assert.deepEqual(invoke(0, 'status', ...task).pending.map((p) => p.id), [attempt])
  })

test('an alias keeps its weekly equivalent when extend --weekly adds a newer version', (t) => {
  const { invoke } = fixture(t)
  invoke(0, 'start', ...task, '--claude', '10%', '--weekly', opus5 + '=100')
  invoke(0, 'extend', ...task, '--weekly', opus6 + '=50')
  assert.equal(invoke(0, 'budget', ...task, '--estimate', 'opus=5').limits.claude.planned, 5)
})

test('an alias keeps the version it took from the first extend --weekly when a second adds a newer one', (t) => {
  const { invoke } = fixture(t)
  invoke(0, 'start', ...task, '--claude', '10%', '--weekly', 'sonnet=100')
  invoke(0, 'extend', ...task, '--weekly', opus5 + '=100')
  invoke(0, 'extend', ...task, '--weekly', opus6 + '=50')
  assert.equal(invoke(0, 'budget', ...task, '--estimate', 'opus=5').limits.claude.planned, 5)
})

test('extend --weekly refuses two equivalents for one model in a command', (t) => {
  const { invoke } = fixture(t)
  invoke(0, 'start', ...task, '--claude', '10%', '--weekly', 'sonnet=100')
  invoke(2, 'extend', ...task, '--weekly', opus5 + '=100', '--weekly', opus5 + '=50')
  assert.equal(invoke(0, 'status', ...task).alternatives.claude[opus5], undefined)
})

for (const order of [[opus5 + '=100', opus6 + '=50'], [opus6 + '=50', opus5 + '=100']])
  test(`an alias without an equivalent takes the newest version that extend adds in the order ${order.join(', ')}`, (t) => {
    const { invoke } = fixture(t)
    invoke(0, 'start', ...task, '--claude', '20%', '--weekly', 'sonnet=100')
    invoke(0, 'extend', ...task, ...order.flatMap((pair) => ['--weekly', pair]))
    assert.equal(invoke(0, 'budget', ...task, '--estimate', 'opus=5').limits.claude.planned, 10)
  })

for (const [versions, weekly] of [
  ['two numbered versions', { 'claude-opus-5-5': 50, 'claude-opus-5-10': 100 }],
  ['a dated ID and a later version', { 'claude-opus-4-20250514': 50, 'claude-opus-4-1': 100 }],
])
  test(`an alias takes the weekly equivalent of the newest of ${versions}`, (t) => {
    const { invoke } = fixture(t)
    const given = Object.entries(weekly).flatMap(([model, usd]) => ['--weekly', model + '=' + usd])
    assert.equal(invoke(0, 'budget', '--claude', '10%', ...given, '--estimate', 'opus=5').limits.claude.planned, 5)
  })

test('extend refuses a limit the budget does not have and leaves the budget unchanged', (t) => {
  const { invoke, text } = fixture(t)
  invoke(0, 'start', ...task, '--usd', '5')
  const r = text('extend', ...task, '--usd', '1', '--gemini', '2%')
  assert.equal(r.status, 2)
  assert.match(r.stderr, /no --gemini limit to extend\. Its limits: \$/)
  assert.equal(invoke(0, 'status', ...task).remaining_usd, 5)
})

test('extend needs a limit, a price or a weekly equivalent', (t) => {
  const { invoke, text } = fixture(t)
  invoke(0, 'start', ...task, '--usd', '5')
  const r = text('extend', ...task)
  assert.equal(r.status, 2)
  assert.match(r.stderr, /Supply a budget/)
})

test('an alias without runs of its own takes the estimate from the newest version recorded', (t) => {
  const { home, invoke } = fixture(t)
  invoke(0, 'start', ...task, '--usd', '10')
  for (const [name, usd] of [['claude-opus-5-5', 5], ['claude-opus-5-10', 2], ['claude-sonnet-5-6', 7]])
    writeFileSync(join(home, name + '.run.txt'), `model: ${name}\ncost_usd: ${usd}\n`)
  assert.equal(invoke(0, 'reserve', ...task, '--case-dir', home, '--model', 'opus').usd, 2)
})

test('a price is accepted for a model of another vendor', (t) => {
  const { invoke } = fixture(t)
  assert.equal(invoke(0, 'budget', '--usd', '10', '--price', 'grok-5=input:3,cache_read:0.3,output:15').fits, true)
})

test('an invalid saved calibration is reported with its file', (t) => {
  const { home, text } = fixture(t)
  writeFileSync(join(home, 'weekly.json'), JSON.stringify({ opus: 'many' }))
  const r = text('budget', '--claude', '1%')
  assert.equal(r.status, 2)
  assert.match(r.stderr, /weekly\.json: Expected a positive amount, got many/)
})

// Runs a stand-in for the CLI `name` that prints `output`, through `allowance run`, and returns the budget afterwards.
function launched({ home, env, invoke }, name, output, model, ...args) {
  const command = join(home, name)
  writeFileSync(command, `#!/bin/sh\necho '${JSON.stringify(output)}'\n`, { mode: 0o700 })
  invoke(0, 'start', ...task, '--usd', '8')
  const launch = ['run', ...task, '--estimate', model + '=2', '--', command, ...args, '--model', model]
  const r = spawnSync(process.execPath, [cliPath, ...launch], { env, encoding: 'utf8' })
  assert.equal(r.status, 0, r.stderr)
  return invoke(0, 'status', ...task)
}

test('a direct Claude run records its tokens', (t) => {
  const usage = { input_tokens: 1, output_tokens: 20, cache_read_input_tokens: 300, cache_creation_input_tokens: 4000 }
  const output = { total_cost_usd: 1, usage }
  const status = launched(fixture(t), 'claude', output, 'opus', '-p', '--output-format', 'json')
  assert.equal(status.models[0].tokens, 4321)
})

test('a direct Codex run is reported as a lower bound', (t) => {
  const output = { type: 'turn.completed', usage: { input_tokens: 100000, cached_input_tokens: 0, output_tokens: 0 } }
  const status = launched(fixture(t), 'codex', output, 'gpt-6.2-sol', 'exec', '--json')
  assert.deepEqual([status.known_usd, status.models[0].lower_bound], [0.2, true])
})

test('the tokens of a settled run stay whole when the transcript that held the baseline cannot be read', (t) => {
  const { home, env, invoke } = fixture(t)
  const { file } = claudeSession(home, env, opus5, 100000)
  invoke(0, 'start', '--usd', '10')
  const { attempt } = invoke(0, ...reserve(home, opus5, 1))
  const input = JSON.stringify({ provider: 'claude', model: opus5, usd: 0.5, tokens: 4321 })
  const settle = [cliPath, 'settle', '--attempt', attempt, '--receipt']
  assert.equal(spawnSync(process.execPath, settle, { env, input, encoding: 'utf8' }).status, 0)
  writeFileSync(file, 'not json\n{}\n')
  assert.equal(invoke(1, 'stop').models[0].tokens, 4321)
})

for (const [age, calls] of [
  [86399999, 0],
  [86400000, 1],
])
  test(`a price catalog ${age} ms old is fetched ${calls} times`, async (t) => {
    const { home } = fixture(t)
    const time = 1700000000000
    writeFileSync(join(home, 'prices.json'), JSON.stringify({ time, rates: { [opus5]: { input: 4, cache_read: 0.2, output: 20, threshold: null } } }))
    t.mock.method(Date, 'now', () => time + age)
    const request = t.mock.fn(async () => ({ ok: false, status: 500 }))
    await catalog(home, false, [opus5], request)
    assert.equal(request.mock.callCount(), calls)
  })

const observation = (variantId, plan = 'Claude Pro') => ({
  benchmarkId: 'subscription-token-price',
  variantId,
  note: 'Four weeks a month.',
  details: { dataDate: '2026-12-20', confidence: 'high', plans: [{ plan, feeUsd: 20, ratio: 0.1 }] },
})

test('a Priors snapshot supplies every Claude model of a plan, known to the bundled table or not', () => {
  const observations = ['claude-opus-5.6@max', 'claude-sonnet-5.6@max', 'claude-story-1@max'].map((id) => observation(id))
  const { plans } = extract({ snapshot: { date: '2026-12-20', observations } })
  assert.deepEqual(
    Object.entries(plans['claude-pro']).map(([model, { usd }]) => [model, usd]),
    [['claude-opus-5-6', 50], ['claude-sonnet-5-6', 50], ['claude-story-1', 50]],
  )
})

test('a model a later Priors snapshot leaves out keeps the value and date of the snapshot that had it', async (t) => {
  const { home } = fixture(t)
  const bundled = ['claude-opus-5.5', 'claude-sonnet-5.5', 'claude-haiku-5.5', 'claude-fable-5.2']
  const claude = ['Claude Pro', 'Claude Max 5x', 'Claude Ultra'].flatMap((p) => bundled.map((m) => observation(m, p)))
  const codex = ['ChatGPT Plus', 'ChatGPT Pro 10x', 'ChatGPT Pro 20x', 'ChatGPT Pro 500'].flatMap((p) =>
    ['gpt-6-luna', 'gpt-6.2-sol', 'gpt-6.3-astra'].map((m) => observation(m, p)),
  )
  const refresh = (date, ...extra) =>
    planRates(home, false, { claude: 'claude-pro' }, {}, async () => ({
      ok: true,
      json: async () => ({ snapshot: { date, observations: [...claude, ...codex, ...extra] } }),
    }))
  const time = Date.now()
  t.mock.method(Date, 'now', () => time)
  assert.equal((await refresh('2026-12-20', observation('claude-story-1'))).sources['claude-story-1'].snapshot, '2026-12-20')
  Date.now.mock.mockImplementation(() => time + 86400000)
  const { weekly, sources } = await refresh('2026-12-21')
  assert.deepEqual(
    [weekly['claude-story-1'], sources['claude-story-1'].snapshot, sources['claude-opus-5-5'].snapshot],
    [50, '2026-12-20', '2026-12-21'],
  )
})

// A request with 200000 tokens of one kind, at a price of $5 per million for that kind and $1 for every other. A request
// is above the 100000-token threshold by its input and cache tokens, so the one with long output also reads the cache.
const kinds = {
  input: { input_tokens: 200000 },
  cache_read: { cache_read_input_tokens: 200000 },
  output: { output_tokens: 200000 },
  cache_write: { cache_creation_input_tokens: 200000 },
  cache_write_long: { cache_creation_input_tokens: 200000, cache_creation: { ephemeral_1h_input_tokens: 200000 } },
}
const ordinary = { input: 1, cache_read: 1, output: 1, cache_write: 1, cache_write_long: 1, threshold: null }
const above = { above_input: 1, above_cache_read: 1, above_output: 1, above_cache_write: 1, above_cache_write_long: 1 }
const everyPrice = [
  ...Object.entries(kinds).map(([kind, usage]) => [kind, ordinary, usage, 1]),
  ...Object.entries(kinds).map(([kind, usage]) =>
    kind === 'output'
      ? ['above_output', { ...ordinary, threshold: 100000, ...above }, { ...usage, cache_read_input_tokens: 200000 }, 1.2]
      : ['above_' + kind, { ...ordinary, threshold: 100000, ...above }, usage, 1],
  ),
]
function catalogWith(home, card) {
  writeFileSync(join(home, 'prices.json'), JSON.stringify({ time: Date.now(), rates: { [opus5]: card } }))
}
function request(file, usage) {
  const message = { id: 'a', model: opus5, usage: { input_tokens: 0, output_tokens: 0, ...usage } }
  writeFileSync(file, JSON.stringify({ type: 'assistant', message }))
}

for (const [field, card, usage, usd] of everyPrice)
  test(`a given ${field} price replaces the one of the catalog`, (t) => {
    const { home, env, invoke } = fixture(t)
    catalogWith(home, card)
    request(claudeSession(home, env, null).file, usage)
    assert.equal(invoke(0, 'status', '--price', `${opus5}=${field}:5`).known_usd, usd)
  })

for (const [field, card, usage, usd] of everyPrice.filter(([field]) => field.includes('cache_write')))
  test(`extend --price adds a missing ${field} price`, (t) => {
    const { home, env, invoke } = fixture(t)
    const { [field]: _, ...lacking } = card
    catalogWith(home, lacking)
    const { file } = claudeSession(home, env, null)
    invoke(0, 'start', '--usd', '10')
    request(file, usage)
    assert.deepEqual(invoke(1, 'status').warnings, [`Unknown cost for ${opus5}: no price for ${field}`])
    invoke(0, 'extend', '--price', `${opus5}=${field}:5`)
    assert.equal(invoke(0, 'status').known_usd, usd)
  })

for (const [content, card] of [
  ['prices without names', [1, 1, 1, 1, 1]],
  ['a price under an unknown name', { ...ordinary, speed: 1 }],
  ['prices that do not say whether there is a threshold', { input: 1, cache_read: 1, output: 1 }],
])
  test(`a cached catalog with ${content} is not used`, (t) => {
    const { home, env, invoke } = fixture(t)
    catalogWith(home, card)
    request(claudeSession(home, env, null).file, kinds.input)
    assert.equal(invoke(0, 'status').known_usd, 0.8, 'the bundled price is $4 per million')
  })

// Lets the CLI fetch a catalog that lists `model` at `cost`, in place of a cached one that is two minutes old and empty.
function serveCatalog(home, env, model, cost) {
  const complete = { cost: { input: 1, cache_read: 0.1, output: 5 } }
  const document = {
    anthropic: { models: { 'claude-sonnet-5-5': complete, [model]: { cost } } },
    openai: { models: { 'gpt-6.3-astra': complete } },
  }
  writeFileSync(join(home, 'fetch.mjs'), `globalThis.fetch = async () => Response.json(${JSON.stringify(document)})`)
  writeFileSync(join(home, 'prices.json'), JSON.stringify({ time: Date.now() - 120000, rates: {} }))
  delete env.ALLOWANCE_OFFLINE
  env.NODE_OPTIONS = '--import=' + join(home, 'fetch.mjs')
}
const listed = 'claude-new-9'

test('a partial --price refreshes a recent catalog that does not list its model', (t) => {
  const { home, env, invoke } = fixture(t)
  claudeSession(home, env, opus5, 1000)
  serveCatalog(home, env, listed, { input: 1, cache_read: 0.1, output: 5 })
  invoke(0, 'status', '--price', listed + '=cache_write:1.25')
})

// What models.dev lists for gpt-5.5-pro: a long-context tier, and no price for reading the cache.
const uncached = {
  input: 30,
  output: 180,
  tiers: [{ input: 60, output: 270, tier: { type: 'context', size: 272000 } }],
}
const threePrices = 'input:30,cache_read:30,output:180'
for (const [name, cost, given, tokens, usd] of [
  ['the threshold and the price above it come from the catalog', uncached, threePrices, 1000000, 60],
  ['a request of the size of the catalog threshold is an ordinary one', uncached, threePrices, 272000, 8.16],
  ['a given threshold replaces the one of the catalog', uncached, threePrices + ',threshold:1000000', 1000000, 30],
  ['a given price above the threshold replaces the one of the catalog', uncached, threePrices + ',above_input:50', 1000000, 50],
  ['a listed model without a tier has one price for any size', { input: 30, output: 180 }, threePrices, 1000000, 30],
  ['a missing price is enough for a listed model', uncached, 'cache_read:30', 1000000, 60],
])
  test(`--price for a listed model: ${name}`, (t) => {
    const { home, env, invoke } = fixture(t)
    claudeSession(home, env, listed, tokens)
    serveCatalog(home, env, listed, cost)
    assert.equal(invoke(0, 'status', '--price', `${listed}=${given}`).known_usd, usd)
  })

test('a listed model without a price for reading the cache is unknown only for a request that reads it', (t) => {
  const { home, env, invoke } = fixture(t)
  const { file } = claudeSession(home, env, listed, 1000000)
  serveCatalog(home, env, listed, uncached)
  assert.equal(invoke(0, 'status').known_usd, 60)
  const usage = { input_tokens: 1000, cache_read_input_tokens: 1000, output_tokens: 0 }
  writeFileSync(file, JSON.stringify({ type: 'assistant', message: { id: 'a', model: listed, usage } }))
  assert.deepEqual(invoke(1, 'status').warnings, [`Unknown cost for ${listed}: no price for cache_read`])
})

test('a catalog that lacks a price of a bundled model does not replace its bundled prices', (t) => {
  const { home, env, invoke } = fixture(t)
  const { file } = claudeSession(home, env, null)
  serveCatalog(home, env, opus5, { input: 1, output: 1 })
  request(file, kinds.cache_read)
  assert.equal(invoke(0, 'status', '--price', listed + '=' + threePrices).known_usd, 0.04)
})

test('extend --price takes the threshold of a model the budget lacks from the catalog', (t) => {
  const { home, env, invoke } = fixture(t)
  const { write } = claudeSession(home, env, null)
  invoke(0, 'start', '--usd', '100')
  serveCatalog(home, env, listed, uncached)
  invoke(0, 'extend', '--price', `${listed}=${threePrices}`)
  write(listed, 1000000)
  assert.equal(invoke(0, 'status').known_usd, 60)
})

for (const [name, given, tokens, usd] of [
  ['above the given threshold', ',threshold:272000,above_input:60', 272001, 16.32006],
  ['at the given threshold', ',threshold:272000,above_input:60', 272000, 8.16],
  ['without a threshold', '', 1000000, 30],
])
  test(`--price for a model the catalog does not list: a request ${name}`, (t) => {
    const { home, env, invoke } = fixture(t)
    claudeSession(home, env, listed, tokens)
    assert.equal(invoke(0, 'status', '--price', `${listed}=${threePrices}${given}`).known_usd, usd)
  })

test('a long request over a given threshold is unknown until its own price is given', (t) => {
  const { home, env, invoke } = fixture(t)
  claudeSession(home, env, listed, 1000000)
  const { warnings } = invoke(1, 'status', '--price', `${listed}=${threePrices},threshold:272000`)
  assert.deepEqual(warnings, [`Unknown cost for ${listed}: no price for above_input`])
})

test('only prices given for an unlisted model without a threshold are reported to cover any size', (t) => {
  const { home, env, text } = fixture(t)
  claudeSession(home, env, listed, 1000)
  const note = /claude-new-9 and no threshold was given, so its prices are applied to requests of any size/
  assert.match(text('status', '--price', `${listed}=${threePrices}`).stderr, note)
  assert.equal(text('status', '--price', `${listed}=${threePrices},threshold:272000`).stderr, '')
  assert.equal(text('status', '--price', `${opus5}=input:4`, '--price', `${listed}=${threePrices},threshold:1`).stderr.includes(opus5), false)
})

// Writes the run.txt of one past run into a folder of its own under `batch`, and returns `batch`.
function pastRun(home, name, ...lines) {
  mkdirSync(join(home, 'batch', name), { recursive: true })
  writeFileSync(join(home, 'batch', name, 'run.txt'), lines.join('\n') + '\n')
  return join(home, 'batch')
}
const split = ['input_tokens: 1000000', 'cached_input_tokens: 0', 'output_tokens: 0']

// Both formats are of earlier versions. The second one saved a model priced by hand without the threshold of the catalog.
for (const [format, saved] of [
  ['without names', (rates) => ({ ...rates, [sol]: Object.values(rates[sol]) })],
  [
    'that do not say whether a model has a threshold',
    (rates) => ({ ...rates, [listed]: { input: 30, cache_read: 30, output: 180 } }),
  ],
])
  test(`a budget with prices ${format} launches nothing, but can be settled and stopped`, (t) => {
    const { home, invoke, text } = fixture(t)
    invoke(0, 'start', ...task, '--usd', '1', '--default-estimate', sol + '=0.25')
    const { attempt } = invoke(0, 'reserve', ...task, '--case-dir', home, '--model', sol)
    const history = pastRun(home, 'a', 'harness: codex', 'model: ' + sol, 'cost_usd: n/a', ...split)
    const launch = ['reserve', ...task, '--case-dir', history, '--model', sol]
    assert.match(text(...launch).stderr, /the \$2\.0000 estimate/)
    const db = new DatabaseSync(join(home, 'tasks.sqlite'))
    const data = JSON.parse(db.prepare('SELECT data FROM tasks').get().data)
    data.rates = saved(data.rates)
    db.prepare('UPDATE tasks SET data=?').run(JSON.stringify(data))
    db.close()
    const extend = ['extend', ...task]
    const prices = 'gpt-new=input:1,cache_read:1,output:1'
    for (const command of [launch, ['status', ...task], [...extend, '--usd', '1'], [...extend, '--price', prices]]) {
      const { status, stdout, stderr } = text(...command)
      assert.deepEqual([status, stdout], [2, ''], command.join(' '))
      assert.match(stderr, /another version of allowance saved\. Stop it/, command.join(' '))
    }
    assert.deepEqual(invoke(0, 'history', ...task), [])
    invoke(1, 'settle', ...task, '--attempt', attempt, '--actual', sol + '=0.5')
    const stopped = invoke(1, 'stop', ...task)
    assert.equal(stopped.known_usd, 0.5)
    assert.match(stopped.incomplete.join(), /may have priced long requests too low/)
  })

const unrecorded = 'neither a cost nor a split of its tokens was recorded'
for (const [run, lines, reason] of [
  ['a Codex run of an unlisted model', ['harness: codex', 'model: gpt-new', 'cost_usd: n/a', ...split], 'gpt-new: no price for input, cache_read, output'],
  ['a run of a listed model without a cost', ['model: ' + opus5, 'cost_usd: n/a'], `${opus5}: ${unrecorded}`],
  ['a Codex run with only a token total', ['harness: codex', 'model: ' + sol, 'cost_usd: n/a', 'tokens: 500'], `${sol}: ${unrecorded}`],
  ['a Codex run without a model', ['harness: codex', 'cost_usd: n/a', ...split], 'unknown: its model was not recorded'],
])
  test(`the warning on an unknown cost says what is missing: ${run}`, (t) => {
    const { home, invoke } = fixture(t)
    const batch = pastRun(home, 'a', ...lines)
    assert.deepEqual(invoke(1, 'budget', '--usd', '10', '--batch', batch).warnings, ['Unknown cost for ' + reason])
  })

test('the warning on an unknown cost names the prices and the other reason where a batch has both', (t) => {
  const { home, invoke } = fixture(t)
  pastRun(home, 'a', 'harness: codex', 'model: gpt-new', 'cost_usd: n/a', ...split)
  const batch = pastRun(home, 'b', 'harness: codex', 'model: gpt-new', 'cost_usd: n/a')
  assert.deepEqual(invoke(1, 'budget', '--usd', '10', '--batch', batch).warnings, [
    'Unknown cost for gpt-new: no price for input, cache_read, output; ' + unrecorded,
  ])
})

test('the prices named for an unlisted model are enough to count it', (t) => {
  const { home, env, invoke } = fixture(t)
  env.CLAUDE_CODE_SESSION_ID = 'test'
  const file = claudeSession(home, env, null).file
  const usage = { input_tokens: 1000, output_tokens: 0, cache_creation: hourWrites, cache_creation_input_tokens: 100000 }
  writeFileSync(file, JSON.stringify({ type: 'assistant', message: { id: 'a', model: opus6, usage } }))
  const named = 'input, cache_read, output, cache_write_long'
  assert.deepEqual(invoke(1, 'status').warnings, [`Unknown cost for ${opus6}: no price for ${named}`])
  // $0.001 for the input and $0.10 for the writes.
  const price = opus6 + '=' + named.split(', ').map((field) => field + ':1').join(',')
  assert.equal(invoke(0, 'status', '--price', price).known_usd, 0.101)
})
