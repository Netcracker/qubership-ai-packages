import { test } from 'node:test'
import assert from 'node:assert/strict'
import { mkdirSync, rmSync, writeFileSync } from 'node:fs'
import { DatabaseSync } from 'node:sqlite'
import { join } from 'node:path'
import { catalog, price } from '../../agent-packages/allowance/.apm/skills/allowance/scripts/prices.mjs'
import { current } from '../../agent-packages/allowance/.apm/skills/allowance/scripts/usage.mjs'
import { fixture } from './fixture.mjs'

const neon = 'gemini-4-neon'
const neonPrice = ['--price', neon + '=input:1,cache_read:0.1,output:10']

// SHA-256 of the T3 provider instance IDs `antigravity` and `work`, which name the profile folders.
const defaultProfile = 'ac0a3dfd6dddb20962cecff6ee5fe65e19d3923be20e52c5ab52ff877f7e4c32'
const workProfile = '00e13ed7af55b27622f1d6eab5bec0147e68efe28dc2b12461117afa1a5ed40e'

function varint(n) {
  const bytes = []
  for (; n > 127; n = Math.floor(n / 128)) bytes.push((n % 128) | 128)
  return Buffer.from([...bytes, n])
}
const int = (field, n) => Buffer.concat([varint(field * 8), varint(n)])
const blob = (field, ...content) => {
  const value = Buffer.concat(content.map((c) => Buffer.from(c)))
  return Buffer.concat([varint(field * 8 + 2), varint(value.length), value])
}

// At `neonPrice`, 100000 fresh, 1000000 cached and 10000 output tokens cost $0.10 each, $0.30 in total.
function tokens(id, { input = 100000, cached = 1000000, output = [int(3, 10000)], modelId = 7 } = {}) {
  return [int(1, modelId), int(2, input), int(5, cached), ...output, ...(id ? [blob(11, id)] : [])]
}
const generation = (model, usage, ...retries) =>
  blob(1, blob(4, ...usage), ...retries.map((r) => blob(17, blob(2, ...r))), blob(19, model))

const t3Folder = (profile) =>
  join('.t3/userdata/providers/antigravity', profile, 'antigravity-acp/conversations')

function conversation(home, id, { generations = [], steps = [], launches = [], folder = t3Folder(defaultProfile) }) {
  mkdirSync(join(home, folder), { recursive: true })
  const path = join(home, folder, id + '.db')
  rmSync(path, { force: true })
  const db = new DatabaseSync(path)
  db.exec(`CREATE TABLE gen_metadata(idx INTEGER PRIMARY KEY, data BLOB);
    CREATE TABLE steps(idx INTEGER PRIMARY KEY, step_type INTEGER, metadata BLOB, step_payload BLOB);`)
  for (const data of generations) db.prepare('INSERT INTO gen_metadata(data) VALUES(?)').run(data)
  for (const usage of steps)
    db.prepare('INSERT INTO steps(step_type, metadata) VALUES(15, ?)').run(blob(9, ...usage))
  for (const payload of launches)
    db.prepare('INSERT INTO steps(step_type, step_payload) VALUES(127, ?)').run(payload)
  db.close()
  return path
}
const launch = (title, child) =>
  blob(143, blob(9, blob(2, title)), ...(child ? [blob(10, blob(1, child))] : []))

// Each thread is [id, parent, driver, native ID, provider instance]. A thread without a native ID is a subagent that
// its provider launched itself.
function threads(home, env, ...rows) {
  env.T3CODE_THREAD_ID = rows[0][0]
  const folder = join(home, '.t3/userdata')
  mkdirSync(folder, { recursive: true })
  const db = new DatabaseSync(join(folder, 'statev2.sqlite'))
  db.exec(`CREATE TABLE orchestration_v2_projection_subagents(thread_id,child_thread_id,payload_json);
    CREATE TABLE orchestration_v2_projection_provider_threads(thread_id,driver,payload_json);`)
  for (const [id, parent, driver, nativeId, providerInstanceId] of rows) {
    if (parent)
      db.prepare('INSERT INTO orchestration_v2_projection_subagents VALUES(?,?,?)').run(
        parent,
        id,
        JSON.stringify({ driver, nativeTaskRef: nativeId ? null : { nativeId: 'call:' + id } }),
      )
    if (nativeId)
      db.prepare('INSERT INTO orchestration_v2_projection_provider_threads VALUES(?,?,?)').run(
        id,
        driver,
        JSON.stringify({ nativeThreadRef: { nativeId }, providerInstanceId }),
      )
  }
  db.close()
}

// One Sonnet message with 100000 input tokens, $0.20 at the bundled price of $2 per million.
function claudeSession(home, id) {
  const folder = join(home, '.claude/projects/work')
  mkdirSync(folder, { recursive: true })
  const usage = { input_tokens: 100000, output_tokens: 0 }
  const message = { id: 'message-' + id, model: 'claude-sonnet-5-5', usage }
  writeFileSync(join(folder, id + '.jsonl'), JSON.stringify({ type: 'assistant', message }))
}

const summary = (r) => r.models.map((m) => [m.provider, m.model, m.usd, m.tokens])

test('a T3 child on Antigravity is charged for its own tokens under its parent thread', (t) => {
  const { home, env, invoke } = fixture(t)
  threads(home, env, ['root', null, 'claudeAgent', 'main'], ['child', 'root', 'antigravity', 'talk', 'antigravity'])
  claudeSession(home, 'main')
  conversation(home, 'talk', { generations: [generation(neon, tokens('r1'))] })
  const r = invoke(0, 'status', '--tree', ...neonPrice)
  assert.deepEqual(summary(r), [
    ['claude', 'claude-sonnet-5-5', 0.2, 100000],
    ['gemini', neon, 0.3, 1110000],
  ])
  assert.equal(r.tree.known_usd, 0.2)
  assert.deepEqual(
    r.tree.children.map((c) => [c.id, c.known_usd]),
    [['t3:child', 0.3]],
  )
})

test('Claude, Codex and Antigravity threads of one tree keep separate provider totals', (t) => {
  const { home, env, invoke } = fixture(t)
  const codex = '12345678-0000-0000-0000-123456789abc'
  threads(
    home,
    env,
    ['root', null, 'claudeAgent', 'main'],
    ['review', 'root', 'codex', codex],
    ['design', 'root', 'antigravity', 'talk', 'antigravity'],
  )
  claudeSession(home, 'main')
  mkdirSync(join(home, '.codex/sessions'), { recursive: true })
  const usage = { input_tokens: 100000, cached_input_tokens: 0, output_tokens: 0 }
  writeFileSync(
    join(home, '.codex/sessions', `rollout-test-${codex}.jsonl`),
    JSON.stringify({ type: 'token_usage_record', payload: { model: 'gpt-6.1-terra', response_id: 'r', usage } }),
  )
  conversation(home, 'talk', { generations: [generation(neon, tokens('r1'))] })
  const weekly = ['--claude-weekly-usd', '20', '--codex-weekly-usd', '20', '--gemini-weekly-usd', '20']
  const r = invoke(0, 'status', '--tree', ...neonPrice, ...weekly)
  assert.deepEqual(summary(r), [
    ['claude', 'claude-sonnet-5-5', 0.2, 100000],
    ['gemini', neon, 0.3, 1110000],
    ['codex', 'gpt-6.1-terra', 0.1, 100000],
  ])
  assert.deepEqual(r.weekly_percent, { claude: 1, codex: 0.5, gemini: 1.5 })
})

test('a response repeated in its retry list and in its step is charged once', (t) => {
  const { home, invoke } = fixture(t)
  conversation(home, 'talk', {
    generations: [generation(neon, tokens('r1'), tokens('r1'))],
    steps: [tokens('r1', { output: [] })],
  })
  const r = invoke(0, 'status', '--session', 'antigravity:talk', ...neonPrice)
  assert.deepEqual(summary(r), [['gemini', neon, 0.3, 1110000]])
})

test('a retry with a response ID of its own is charged as another request', (t) => {
  const { home, invoke } = fixture(t)
  conversation(home, 'talk', { generations: [generation(neon, tokens('r2'), tokens('r1'), tokens('r2'))] })
  const r = invoke(0, 'status', '--session', 'antigravity:talk', ...neonPrice)
  assert.deepEqual(summary(r), [['gemini', neon, 0.6, 2220000]])
})

test('a request recorded only in a step takes its model from the generations', (t) => {
  const { home, invoke } = fixture(t)
  conversation(home, 'talk', { generations: [generation(neon, tokens('r1'))], steps: [tokens('r2')] })
  const r = invoke(0, 'status', '--session', 'antigravity:talk', ...neonPrice)
  assert.deepEqual(summary(r), [['gemini', neon, 0.6, 2220000]])
})

test('requests recorded only in steps take the model of their own numeric ID', (t) => {
  const { home, invoke } = fixture(t)
  const other = 'gemini-other'
  conversation(home, 'talk', {
    generations: [generation(neon, tokens('r1')), generation(other, tokens('r2', { modelId: 8 }))],
    steps: [tokens('r3', { modelId: 8 })],
  })
  const r = invoke(0, 'status', '--session', 'antigravity:talk', ...neonPrice, '--price', other + '=input:2,cache_read:0.2,output:20')
  assert.deepEqual(summary(r), [
    ['gemini', neon, 0.3, 1110000],
    ['gemini', other, 1.2, 2220000],
  ])
})

for (const [condition, output] of [
  ['a total that includes thinking', [int(3, 10000), int(9, 6000), int(10, 4000)]],
  ['thinking and visible tokens without a total', [int(9, 6000), int(10, 4000)]],
])
  test(`thinking counts once in the output of a response with ${condition}`, (t) => {
    const { home, invoke } = fixture(t)
    conversation(home, 'talk', { generations: [generation(neon, tokens('r1', { output }))] })
    const r = invoke(0, 'status', '--session', 'antigravity:talk', ...neonPrice)
    assert.deepEqual(summary(r), [['gemini', neon, 0.3, 1110000]])
  })

test('a conversation bound to two T3 threads is charged once', (t) => {
  const { home, env, invoke } = fixture(t)
  threads(
    home,
    env,
    ['root', null, 'antigravity', 'talk', 'antigravity'],
    ['child', 'root', 'antigravity', 'talk', 'antigravity'],
  )
  conversation(home, 'talk', { generations: [generation(neon, tokens('r1'))] })
  assert.deepEqual(summary(invoke(0, 'status', ...neonPrice)), [['gemini', neon, 0.3, 1110000]])
})

test('a Claude session and an Antigravity conversation with the same ID are both charged', (t) => {
  const { home, env, invoke } = fixture(t)
  threads(home, env, ['root', null, 'claudeAgent', 'same'], ['child', 'root', 'antigravity', 'same', 'antigravity'])
  claudeSession(home, 'same')
  conversation(home, 'same', { generations: [generation(neon, tokens('r1'))] })
  assert.deepEqual(summary(invoke(0, 'status', ...neonPrice)), [
    ['claude', 'claude-sonnet-5-5', 0.2, 100000],
    ['gemini', neon, 0.3, 1110000],
  ])
})

test('a Gemini model without a price reports its tokens and an unknown cost', (t) => {
  const { home, invoke } = fixture(t)
  conversation(home, 'talk', { generations: [generation(neon, tokens('r1'))] })
  const r = invoke(1, 'status', '--session', 'antigravity:talk')
  assert.deepEqual(summary(r), [['gemini', neon, null, 1110000]])
  assert.deepEqual(r.warnings, ['Unknown cost for gemini-4-neon: no price for input, cache_read, output'])
})

test('a Gemini model takes its price from the catalog that lists Google', async (t) => {
  const { home } = fixture(t)
  const cost = { input: 6, output: 20, cache_read: 1 }
  const document = {
    anthropic: { models: { 'claude-sonnet-5-5': { cost } } },
    openai: { models: { 'gpt-6.3-astra': { cost } } },
    google: { models: { [neon]: { cost: { input: 1, output: 10, cache_read: 0.1 } }, 'gemini-free': {} } },
  }
  const rates = await catalog(home, false, [neon], async () => ({ ok: true, json: async () => document }))
  assert.equal(price(rates, neon, [100000, 1000000, 10000, 0, 0]), 0.3)
  assert.equal(price(rates, 'gemini-free', [1, 0, 0, 0, 0]), null)
})

test('a missing conversation leaves the total incomplete', (t) => {
  const { home, env, invoke } = fixture(t)
  threads(home, env, ['root', null, 'claudeAgent', 'main'], ['child', 'root', 'antigravity', 'gone', 'antigravity'])
  claudeSession(home, 'main')
  const r = invoke(1, 'status', '--usd', '1')
  assert.deepEqual(r.warnings, ['Missing transcript for antigravity:gone'])
  assert.equal(r.remaining_usd, null)
})

for (const [condition, broken] of [
  ['a truncated generation', { generations: [generation(neon, tokens('r2')).subarray(0, 20)] }],
  ['a generation without usage', { generations: [blob(1, blob(19, neon))] }],
  ['usage without a response ID', { generations: [generation(neon, tokens(null))] }],
  ['a subagent launch that names no conversation', { launches: [launch('Reviewer')] }],
  [
    'a launch of two subagents that names one conversation',
    { launches: [blob(143, blob(9, blob(2, 'Reviewer')), blob(9, blob(2, 'Checker')), blob(10, blob(1, 'sub')))] },
  ],
  ['a message that ends inside a number', { generations: [Buffer.concat([generation(neon, tokens('r2')), Buffer.from([128])])] }],
  ['a token count beyond the safe integers', { generations: [generation(neon, tokens('r2', { input: 2 ** 60 }))] }],
])
  test(`${condition} is unknown usage beside the known requests`, (t) => {
    const { home, invoke } = fixture(t)
    const path = conversation(home, 'talk', {
      ...broken,
      generations: [generation(neon, tokens('r1')), ...(broken.generations ?? [])],
    })
    const r = invoke(1, 'status', '--session', 'antigravity:talk', ...neonPrice)
    assert.deepEqual(summary(r), [
      ['gemini', neon, 0.3, 1110000],
      ['gemini', 'unknown', null, null],
    ])
    assert.deepEqual(r.warnings, ['Unreadable Antigravity usage in ' + path, 'Unknown cost for unknown: neither a cost nor a split of its tokens was recorded'])
  })

test('a conversation file that is not a database is unknown usage', (t) => {
  const { home, invoke } = fixture(t)
  const path = conversation(home, 'talk', {})
  writeFileSync(path, 'private words '.repeat(100))
  const r = invoke(1, 'status', '--session', 'antigravity:talk')
  assert.deepEqual(summary(r), [['gemini', 'unknown', null, null]])
  assert.deepEqual(r.warnings, [
    'Unreadable Antigravity usage in ' + path + ': file is not a database',
    'Unknown cost for unknown: neither a cost nor a split of its tokens was recorded',
  ])
})

for (const [instance, own, foreign] of [
  ['work', workProfile, defaultProfile],
  ['antigravity', defaultProfile, workProfile],
])
  test(`a conversation is read from the profile of the provider instance ${instance} that its thread names`, (t) => {
    const { home, env, invoke } = fixture(t)
    threads(home, env, ['root', null, 'antigravity', 'talk', instance])
    conversation(home, 'talk', { generations: [generation('gemini-other', tokens('r1'))], folder: t3Folder(foreign) })
    conversation(home, 'talk', { generations: [generation(neon, tokens('r2'))], folder: t3Folder(own) })
    assert.deepEqual(summary(invoke(0, 'status', ...neonPrice)), [['gemini', neon, 0.3, 1110000]])
  })

test('a conversation of the Antigravity CLI is read from its own folder', (t) => {
  const { home, env, invoke } = fixture(t)
  env.ANTIGRAVITY_CONVERSATION_ID = 'talk'
  const folder = '.gemini/antigravity-cli/conversations'
  conversation(home, 'talk', { generations: [generation(neon, tokens('r1'))], folder })
  assert.deepEqual(summary(invoke(0, 'status', ...neonPrice)), [['gemini', neon, 0.3, 1110000]])
})

test('an Antigravity conversation is the current session only when no other agent names one', () => {
  const env = { ANTIGRAVITY_CONVERSATION_ID: 'talk' }
  assert.equal(current(env), 'antigravity:talk')
  assert.equal(current({ ...env, CLAUDE_CODE_SESSION_ID: 'main' }), 'claude:main')
})

test('a dollar budget counts only the Antigravity usage since start and refuses a launch beyond it', (t) => {
  const { home, env, invoke } = fixture(t)
  threads(home, env, ['root', null, 'antigravity', 'talk', 'antigravity'])
  const first = generation(neon, tokens('r1'))
  conversation(home, 'talk', { generations: [first] })
  assert.match(invoke(1, 'start', '--usd', '1').warnings[0], /Unknown cost for gemini-4-neon/)
  invoke(0, 'start', '--usd', '1', ...neonPrice)
  conversation(home, 'talk', { generations: [first, generation(neon, tokens('r2'))] })
  const r = invoke(0, 'status')
  assert.equal(r.known_usd, 0.3)
  assert.equal(r.remaining_usd, 0.7)
  const reserve = ['reserve', '--model', neon, '--case-dir', home, '--estimate']
  invoke(3, ...reserve, neon + '=0.75')
  const { attempt } = invoke(0, ...reserve, neon + '=0.5')
  invoke(0, 'settle', '--attempt', attempt, '--actual', neon + '=0.25')
  assert.equal(invoke(0, 'status').known_usd, 0.55)
})

test('a Gemini percentage budget is charged from recorded usage at the pinned weekly equivalent', (t) => {
  const { home, env, invoke } = fixture(t)
  threads(home, env, ['root', null, 'antigravity', 'talk', 'antigravity'])
  conversation(home, 'talk', {})
  assert.match(invoke(1, 'start', '--gemini', '2%').warnings[0], /--gemini-plan or --gemini-weekly-usd/)
  invoke(0, 'start', '--gemini', '2%', '--gemini-weekly-usd', '30', ...neonPrice)
  conversation(home, 'talk', { generations: [generation(neon, tokens('r1'))] })
  assert.deepEqual([invoke(0, 'status').limits.gemini.spent, invoke(0, 'status').limits.gemini.cap], [1, 2])
  invoke(2, 'status', '--gemini-weekly-usd', '60')
  assert.equal(invoke(0, 'extend', '--gemini', '1%').limits.gemini.remaining, 2)
})

test('a Google AI plan supplies the weekly equivalent of a Gemini budget', (t) => {
  const { invoke } = fixture(t)
  const session = ['--session', 'task:demo']
  const r = invoke(0, 'start', ...session, '--gemini', '1%', '--gemini-plan', 'google-ai-pro')
  assert.equal(r.alternatives.gemini[neon], 1.0383)
})

test('a Claude model served by Antigravity uses neither the Claude nor the Gemini quota', (t) => {
  const { home, invoke } = fixture(t)
  conversation(home, 'talk', {
    generations: [generation('claude-sonnet-5-5', tokens('r1', { cached: 0, output: [] }))],
  })
  const weekly = ['--claude-weekly-usd', '20', '--gemini-weekly-usd', '20']
  const r = invoke(0, 'status', '--session', 'antigravity:talk', ...weekly)
  assert.deepEqual(summary(r), [['antigravity', 'claude-sonnet-5-5', 0.2, 100000]])
  assert.deepEqual(r.weekly_percent, { claude: 0, gemini: 0 })
})

test('subagents an Antigravity conversation launched are charged under the conversation that launched them', (t) => {
  const { home, env, invoke } = fixture(t)
  threads(home, env, ['root', null, 'antigravity', 'talk', 'antigravity'], ['native', 'root', 'antigravity', null])
  conversation(home, 'talk', { generations: [generation(neon, tokens('r1'))], launches: [launch('Reviewer', 'sub')] })
  conversation(home, 'sub', { generations: [generation(neon, tokens('r2'))], launches: [launch('Checker', 'leaf')] })
  conversation(home, 'leaf', { generations: [generation(neon, tokens('r3'))] })
  const { tree } = invoke(0, 'status', '--tree', ...neonPrice)
  const [reviewer] = tree.children
  const [checker] = reviewer.children
  assert.deepEqual(
    [tree, reviewer, checker].map((n) => [n.title, n.known_usd]),
    [
      ['Main session', 0.3],
      ['Reviewer', 0.3],
      ['Checker', 0.3],
    ],
  )
})

test('an Antigravity subagent without a readable conversation leaves the total incomplete', (t) => {
  const { home, invoke } = fixture(t)
  conversation(home, 'talk', { generations: [generation(neon, tokens('r1'))], launches: [launch('Reviewer', 'sub')] })
  const r = invoke(1, 'status', '--session', 'antigravity:talk', ...neonPrice)
  assert.deepEqual(r.warnings, ['Missing transcript for antigravity:sub'])
})

test('a subagent T3 saw and the Antigravity conversation does not name leaves the total incomplete', (t) => {
  const { home, env, invoke } = fixture(t)
  threads(home, env, ['root', null, 'antigravity', 'talk', 'antigravity'], ['native', 'root', 'antigravity', null])
  conversation(home, 'talk', { generations: [generation(neon, tokens('r1'))] })
  assert.deepEqual(invoke(1, 'status', ...neonPrice).warnings, ['Missing transcript for t3:native'])
})

test('two subagents T3 saw and a conversation that names one leave the other as missing', (t) => {
  const { home, env, invoke } = fixture(t)
  threads(
    home,
    env,
    ['root', null, 'antigravity', 'talk', 'antigravity'],
    ['first', 'root', 'antigravity', null],
    ['second', 'root', 'antigravity', null],
  )
  conversation(home, 'talk', { generations: [generation(neon, tokens('r1'))], launches: [launch('Reviewer', 'sub')] })
  conversation(home, 'sub', { generations: [generation(neon, tokens('r2'))] })
  assert.deepEqual(invoke(1, 'status', ...neonPrice).warnings, ['Missing transcript for t3:second'])
})

test('one launch of two subagents stands for one of the two launches T3 saw', (t) => {
  const { home, env, invoke } = fixture(t)
  threads(
    home,
    env,
    ['root', null, 'antigravity', 'talk', 'antigravity'],
    ['first', 'root', 'antigravity', null],
    ['second', 'root', 'antigravity', null],
  )
  const both = blob(
    143,
    blob(9, blob(2, 'Reviewer')),
    blob(9, blob(2, 'Checker')),
    blob(10, blob(1, 'sub')),
    blob(10, blob(1, 'other')),
  )
  conversation(home, 'talk', { generations: [generation(neon, tokens('r1'))], launches: [both] })
  conversation(home, 'sub', { generations: [generation(neon, tokens('r2'))] })
  conversation(home, 'other', { generations: [generation(neon, tokens('r3'))] })
  const r = invoke(1, 'status', ...neonPrice)
  assert.deepEqual(r.warnings, ['Missing transcript for t3:second'])
  assert.equal(r.models[0].tokens, 3330000)
})

test('a subagent that a subagent launched does not stand in for a missing one T3 saw', (t) => {
  const { home, env, invoke } = fixture(t)
  threads(
    home,
    env,
    ['root', null, 'antigravity', 'talk', 'antigravity'],
    ['first', 'root', 'antigravity', null],
    ['second', 'root', 'antigravity', null],
  )
  conversation(home, 'talk', { generations: [generation(neon, tokens('r1'))], launches: [launch('Reviewer', 'sub')] })
  conversation(home, 'sub', { generations: [generation(neon, tokens('r2'))], launches: [launch('Checker', 'leaf')] })
  conversation(home, 'leaf', { generations: [generation(neon, tokens('r3'))] })
  assert.deepEqual(invoke(1, 'status', ...neonPrice).warnings, ['Missing transcript for t3:second'])
})

test('two models without a numeric ID keep the names their generations give', (t) => {
  const { home, invoke } = fixture(t)
  const unnumbered = (id) => tokens(id).slice(1)
  conversation(home, 'talk', {
    generations: [generation(neon, unnumbered('r1')), generation('gemini-other', unnumbered('r2'))],
  })
  const other = ['--price', 'gemini-other=input:2,cache_read:0.2,output:20']
  const r = invoke(0, 'status', '--session', 'antigravity:talk', ...neonPrice, ...other)
  assert.deepEqual(summary(r), [
    ['gemini', neon, 0.3, 1110000],
    ['gemini', 'gemini-other', 0.6, 1110000],
  ])
})

test('cache writes are charged at the cache-write price', (t) => {
  const { home, invoke } = fixture(t)
  conversation(home, 'talk', { generations: [generation(neon, [...tokens('r1'), int(4, 50000)])] })
  const r = invoke(0, 'status', '--session', 'antigravity:talk', '--price', neonPrice[1] + ',cache_write:2')
  assert.deepEqual(summary(r), [['gemini', neon, 0.4, 1160000]])
})

test('a step without a numeric model ID does not take the name of an unrelated generation', (t) => {
  const { home, invoke } = fixture(t)
  const unnumbered = (id) => tokens(id).slice(1)
  conversation(home, 'talk', { generations: [generation(neon, unnumbered('r1'))], steps: [unnumbered('r2')] })
  const r = invoke(1, 'status', '--session', 'antigravity:talk', ...neonPrice)
  assert.deepEqual(summary(r), [
    ['gemini', neon, 0.3, 1110000],
    ['gemini', 'unknown', null, 1110000],
  ])
})
