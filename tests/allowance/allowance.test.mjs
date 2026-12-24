import { test } from 'node:test'
import assert from 'node:assert/strict'
import { closeSync, constants, mkdirSync, openSync, readFileSync, rmSync, writeFileSync } from 'node:fs'
import { spawn, spawnSync } from 'node:child_process'
import { DatabaseSync } from 'node:sqlite'
import { join } from 'node:path'
import { catalog, price } from '../../agent-packages/allowance/.apm/skills/allowance/scripts/prices.mjs'
import { current } from '../../agent-packages/allowance/.apm/skills/allowance/scripts/usage.mjs'
import { claudeSession, cli, cliPath, fixture } from './fixture.mjs'

const task = ['--session', 'task:demo']
const calibration = [
  '--claude',
  '1%',
  '--weekly',
  'sonnet=4000',
  '--weekly',
  'opus=2000',
  '--weekly',
  'fable=1000',
]

test('selects the app thread before a native session and prefers the current Codex thread', () => {
  assert.equal(current({ T3CODE_THREAD_ID: 'app', CLAUDE_CODE_SESSION_ID: 'session' }), 't3:app')
  assert.equal(current({ CODEX_SESSION_ID: 'root', CODEX_THREAD_ID: 'child' }), 'codex:child')
  assert.equal(current({ CODEX_SESSION_ID: 'root' }), 'codex:root')
  assert.equal(current({ CLAUDE_CODE_SESSION_ID: 's' }), 'claude:s')
})

test('checks the sum of fractions against one shared limit', (t) => {
  const { invoke } = fixture(t)
  const exact = invoke(0, 'budget', ...calibration, '--estimate', 'sonnet=20', '--estimate', 'opus=10')
  assert.deepEqual(exact.alternatives.claude, { sonnet: 40, opus: 20, fable: 10 })
  assert.equal(exact.limits.claude.after, 0)
  assert.equal(exact.full_repeats, 1)
  const over = invoke(3, 'budget', ...calibration, '--estimate', 'sonnet=5000')
  assert.equal(over.limits.claude.after, -124)
  assert.equal(over.fits, false)
  assert.equal(over.full_repeats, 0)
  assert.equal(invoke(1, 'budget', ...calibration, '--estimate', 'haiku=2').fits, null)
})

test('checks the global cap independently of provider limits', (t) => {
  const { invoke } = fixture(t)
  const r = invoke(
    3,
    'budget',
    ...calibration,
    '--usd',
    '12',
    '--codex',
    '1%',
    '--codex-weekly-usd',
    '1000',
    '--estimate',
    'sonnet=10',
    '--estimate',
    'gpt-6-luna=3',
  )
  assert.equal(r.limits.usd.after, -1)
  assert.equal(r.alternatives.claude.sonnet, 12)
  assert.equal(r.limits.codex.after, 0.7)
})

test('historical round uses recorded dollars and recovers unpriced Codex usage from token counts', (t) => {
  const { home, invoke } = fixture(t)
  writeFileSync(join(home, 'test.run.txt'), 'model: opus\ncost_usd: 1.20\ntokens: 20\n')
  writeFileSync(
    join(home, 'run.txt'),
    'harness: codex\nmodel: gpt-6.3-astra\ncost_usd: n/a\ninput_tokens: 1000000\ncached_input_tokens: 0\noutput_tokens: 0\n',
  )
  assert.equal(invoke(3, 'budget', '--usd', '9', '--batch', home).batch.known_usd, 9.2)
  writeFileSync(join(home, 'b.run.txt'), 'usage_scope: main session\ncost_usd: n/a\n')
  const r = invoke(1, 'status', '--runs', home, '--usd', '12')
  assert.equal(r.warnings.length, 2)
  assert.equal(r.remaining_usd, null)
})

test('reserves before launch and replaces the reservation with the receipt', (t) => {
  const { home, invoke } = fixture(t)
  const script = join(home, 'run_skill_case.py')
  writeFileSync(
    script,
    `import os, json, subprocess
p=subprocess.run([${JSON.stringify(process.execPath)},${JSON.stringify(cliPath)},'budget','--session','task:demo','--estimate','opus=5.01'],capture_output=True)
assert p.returncode == 3, p
with open(os.environ['ALLOWANCE_RECEIPT'],'x') as out:
    json.dump(dict(provider='claude',model='opus',usd=9),out)
`,
  )
  invoke(0, 'start', ...task, ...calibration)
  invoke(2, 'start', ...task, ...calibration)
  invoke(3, 'run', ...task, '--estimate', 'opus=21', '--', 'python3', script)
  invoke(0, 'run', ...task, '--estimate', 'opus=15', '--', 'python3', script)
  const r = invoke(0, 'extend', ...task, '--claude', '1%')
  assert.equal(r.alternatives.claude.opus, 31)
  assert.deepEqual(r.pending, [])
  invoke(0, 'stop', ...task)
  assert.equal(invoke(0, 'history', ...task)[0].known_usd, 9)
  invoke(2, 'budget', ...task)
})

test('keeps unverified work reserved until settled', (t) => {
  const { home, invoke } = fixture(t)
  invoke(0, 'start', ...task, '--usd', '20')
  const file = join(home, 'run_skill_case.py')
  writeFileSync(file, 'raise SystemExit(1)')
  invoke(2, 'run', ...task, '--estimate', 'opus=15', '--', 'python3', file)
  const pending = invoke(0, 'status', ...task)
  assert.equal(pending.remaining_usd, 5)
  invoke(2, 'stop', ...task)
  const settled = invoke(0, 'settle', ...task, '--attempt', pending.pending[0].id, '--actual', 'opus=0')
  assert.equal(settled.remaining_usd, 20)
})

test('charges only new messages after start in the current session', (t) => {
  const { home, env, invoke } = fixture(t)
  env.CLAUDE_CODE_SESSION_ID = 'abc'
  const base = join(home, '.claude/projects/foo')
  mkdirSync(base, { recursive: true })
  const message = (id) =>
    JSON.stringify({
      type: 'assistant',
      message: { id, model: 'claude-sonnet-5-5', usage: { input_tokens: 50000, output_tokens: 0 } },
    })
  writeFileSync(join(base, 'abc.jsonl'), message('before'))
  invoke(0, 'start', '--usd', '1')
  writeFileSync(join(base, 'abc.jsonl'), [message('before'), message('after'), message('after')].join('\n'))
  assert.equal(invoke(0, 'status').remaining_usd, 0.9)
  const run = invoke(0, 'reserve', '--case-dir', home, '--model', 'opus', '--estimate', 'opus=0.5')
  invoke(0, 'settle', '--attempt', run.attempt, '--actual', 'opus=0.4')
  assert.equal(invoke(0, 'status').known_usd, 0.5)
  assert.equal(invoke(0, 'status', '--total').known_usd, 0.2)
  assert.equal(invoke(0, 'status', '--total', '--tree').tree.subtree_usd, 0.2)
})

test('T3 counts each native thread once, including grandchildren and excluding inherited usage', (t) => {
  const { home, env, invoke } = fixture(t)
  env.T3CODE_THREAD_ID = 'root'
  const key = '12345678-0000-0000-0000-123456789abc'
  const folder = join(home, '.t3/userdata')
  mkdirSync(folder, { recursive: true })
  const db = new DatabaseSync(join(folder, 'statev2.sqlite'))
  db.exec(`CREATE TABLE orchestration_v2_projection_subagents(thread_id,child_thread_id);
    INSERT INTO orchestration_v2_projection_subagents VALUES ('root','child'),('child','nested'),('root','child');
    CREATE TABLE orchestration_v2_projection_provider_threads(thread_id,driver,payload_json);`)
  for (const [thread, driver, nativeId] of [
    ['root', 'codex', key],
    ['child', 'claudeAgent', 'abc'],
    ['nested', 'codex', key],
  ]) {
    db.prepare('INSERT INTO orchestration_v2_projection_provider_threads VALUES(?,?,?)').run(
      thread,
      driver,
      JSON.stringify({ nativeThreadRef: { nativeId } }),
    )
  }
  db.close()
  const base = join(home, '.claude/projects/foo')
  mkdirSync(join(base, 'abc/subagents'), { recursive: true })
  const message = (id) =>
    JSON.stringify({
      type: 'assistant',
      message: {
        id,
        model: 'claude-opus-5-5',
        usage: {
          input_tokens: 10,
          output_tokens: 1,
          cache_creation_input_tokens: 10,
          cache_creation: { ephemeral_1h_input_tokens: 10 },
        },
      },
    })
  writeFileSync(join(base, 'abc.jsonl'), message('a'))
  writeFileSync(join(base, 'abc/subagents/agent-x.jsonl'), message('b'))
  const dir = join(home, '.codex/sessions')
  mkdirSync(dir, { recursive: true })
  const path = join(dir, 'rollout-test-' + key + '.jsonl')
  const record = {
    type: 'token_usage_record',
    payload: {
      model: 'gpt-6.3-astra',
      response_id: 'r',
      usage: { input_tokens: 100, cached_input_tokens: 50, output_tokens: 10 },
    },
  }
  const counter = {
    type: 'event_msg',
    payload: { type: 'token_count', info: { total_token_usage: { input_tokens: 100, output_tokens: 20 } } },
  }
  writeFileSync(
    path,
    [{ type: 'session_meta', payload: { subagent_history_start_ordinal: 2 } }, counter, record, record]
      .map((x) => JSON.stringify(x))
      .join('\n'),
  )
  const r = invoke(0, 'status', '--usd', '1', '--claude-weekly-usd', '200')
  assert.deepEqual(
    r.models.map((m) => m.tokens),
    [42, 110],
  )
  assert.equal(r.weekly_percent.claude, 0.00014)
  assert.equal(r.remaining_usd, 0.9989)
  rollout(home, key, 'prolite')
  const preview = invoke(0, 'budget', '1%')
  assert.deepEqual(preview.detected_plans, { codex: 'chatgpt-pro-10x' })
  assert.equal(preview.known_usd, 0)
  const other = '44444444-4444-4444-4444-444444444444'
  const updated = new DatabaseSync(join(folder, 'statev2.sqlite'))
  updated
    .prepare('INSERT INTO orchestration_v2_projection_provider_threads VALUES(?,?,?)')
    .run('nested', 'codex', JSON.stringify({ nativeThreadRef: { nativeId: other } }))
  updated.close()
  rollout(home, other, 'plus')
  env.CODEX_THREAD_ID = key
  invoke(2, 'budget', '1%')
  invoke(2, 'start', '1%')
  writeFileSync(
    path,
    [{ type: 'turn_context', payload: { model: 'gpt-6.3-astra' } }, counter, counter]
      .map((x) => JSON.stringify(x))
      .join('\n') + '\n{"type":',
  )
  assert.equal(invoke(0, 'status', '--session', 'codex:' + key).models[0].tokens, 120)
})

test('refreshes stale prices, suppresses fresh lookups and preserves the last good catalog', async (t) => {
  const { home } = fixture(t)
  const data = { cost: { input: 6, output: 20, cache_read: 1, cache_write: 7 } }
  const request = async () => ({
    ok: true,
    json: async () => ({
      anthropic: { models: { 'claude-sonnet-5-5': data } },
      openai: { models: { 'gpt-6.3-astra': data } },
    }),
  })
  const model = 'claude-sonnet-5-5'
  const fresh = await catalog(home, false, [model], request)
  assert.equal(price(fresh, model, [1000000, 0, 0, 0, 0]), 6)
  let calls = 0
  const bad = async () => {
    calls++
    return { ok: true, json: async () => ({}) }
  }
  await catalog(home, false, [model], bad)
  assert.equal(calls, 0)
  const path = join(home, 'prices.json')
  const expired = { ...JSON.parse(readFileSync(path)), time: 1 }
  writeFileSync(path, JSON.stringify(expired))
  await catalog(home, true, [model], bad)
  assert.equal(calls, 0)
  const fallback = await catalog(home, false, [model], bad)
  assert.equal(calls, 1)
  assert.deepEqual(fallback, fresh)
  assert.deepEqual(JSON.parse(readFileSync(path)), expired)
})

test('a refreshed catalog prices requests above the context size of its tier', async (t) => {
  const { home } = fixture(t)
  const tier = { tier: { type: 'context', size: 200000 }, input: 12, output: 30, cache_read: 2, cache_write: 15 }
  const cost = { input: 6, output: 20, cache_read: 1, cache_write: 7, tiers: [tier] }
  const document = {
    anthropic: { models: { 'claude-sonnet-5-5': { cost } } },
    openai: { models: { 'gpt-6.3-astra': { cost } } },
  }
  const model = 'claude-sonnet-5-5'
  const rates = await catalog(home, false, [model], async () => ({ ok: true, json: async () => document }))
  assert.equal(price(rates, model, [200000, 0, 0, 0, 0]), 1.2)
  assert.equal(price(rates, model, [100000, 100000, 100000, 100000, 0]), 5.9)
})

test('batch totals distinguish unknown costs from a known subtotal and a free run', (t) => {
  const { home, env } = fixture(t)
  const report = (exit) => {
    const args = [cliPath, 'budget', '--usd', '10', '--batch', home]
    const result = spawnSync(process.execPath, args, { env, encoding: 'utf8' })
    assert.equal(result.status, exit, result.stderr)
    return result.stdout
  }
  const file = join(home, 'run.txt')
  writeFileSync(file, 'model: opus\ncost_usd: 0\n')
  assert.match(report(0), /^Batch \$0\.0000$/m)
  writeFileSync(file, 'model: opus\ncost_usd: n/a\n')
  const unknown = report(1)
  assert.match(unknown, /planned unknown after batch unknown/)
  assert.match(unknown, /^Batch unknown$/m)
  writeFileSync(join(home, 'other.run.txt'), 'model: sonnet\ncost_usd: 3\n')
  const mixed = report(1)
  assert.match(mixed, /planned incomplete, known cost \$3\.0000 after batch unknown/)
  assert.match(mixed, /^Batch incomplete, known cost \$3\.0000$/m)
})

test('a dollar-only plan does not require calibration of unrelated models', (t) => {
  const { invoke } = fixture(t)
  const r = invoke(0, 'budget', '--usd', '20', '--weekly', 'opus=2000', '--estimate', 'sonnet=1')
  assert.equal(r.fits, true)
  assert.equal(r.limits.usd.after, 19)
})

for (const [input, usd] of [[300000, 0.6], [400000, 0.8]]) {
  test(`Codex receipts and past runs use the same estimate for ${input} aggregate input tokens`, (t) => {
    const { home, env, invoke } = fixture(t)
    const model = 'gpt-6.2-sol'
    const rates = JSON.parse(readFileSync(new URL('./prices.json', cli)))
    assert.equal(price(rates, model, [input, 0, 0, 0, 0]), usd * 2)
    writeFileSync(
      join(home, 'run.txt'),
      `harness: codex\nmodel: ${model}\ninput_tokens: ${input}\ncached_input_tokens: 0\noutput_tokens: 0\n`,
    )
    const past = invoke(0, 'status', '--runs', home)
    assert.equal(past.known_usd, usd)
    invoke(0, 'start', ...task, '--usd', '1')
    const run = invoke(0, 'reserve', ...task, '--model', model, '--case-dir', home)
    const turns = [{ input_tokens: input, cached_input_tokens: 0, output_tokens: 0 }]
    const args = [cliPath, 'settle', ...task, '--attempt', run.attempt, '--receipt']
    const result = spawnSync(process.execPath, args, {
      env,
      input: JSON.stringify({ provider: 'codex', model, turns }),
      encoding: 'utf8',
    })
    assert.equal(result.status, 0, result.stderr)
    const live = invoke(0, 'status', ...task)
    assert.deepEqual(live.models, past.models)
    assert.equal(live.models[0].basis, 'standard short-context estimate from aggregate tokens')
  })
}

test('unpriced Codex receipts keep a reservation that can be settled manually', (t) => {
  const { home, invoke } = fixture(t)
  const script = join(home, 'run_skill_case.py')
  writeFileSync(
    script,
    `import json, os
with open(os.environ['ALLOWANCE_RECEIPT'],'x') as f:
    json.dump(dict(provider='codex',model='gpt-unknown',turns=[dict(input_tokens=10,output_tokens=5)]),f)
`,
  )
  invoke(0, 'start', ...task, '--usd', '10')
  invoke(2, 'run', ...task, '--estimate', 'gpt-unknown=4', '--', 'python3', script)
  const r = invoke(0, 'status', ...task)
  assert.equal(r.remaining_usd, 6)
  invoke(0, 'settle', ...task, '--attempt', r.pending[0].id, '--actual', 'gpt-unknown=2')
  assert.equal(invoke(0, 'stop', ...task).known_usd, 2)
})

for (const [condition, args, reason] of [
  ['of another model', ['claude', '-p', '--model', 'sonnet', '--output-format', 'json'], /Specify --model matching the estimate/],
  ['that reports no usage', ['claude', '-p', '--model', 'opus'], /Use codex exec --json, claude -p/],
  ['of an unsupported program', ['other-tool', '--model', 'opus'], /Use codex exec --json, claude -p/],
])
  test(`run refuses a command ${condition} without starting it`, (t) => {
    const { home, invoke, text } = fixture(t)
    const command = join(home, args[0])
    writeFileSync(command, '#!/bin/sh\necho started\n', { mode: 0o700 })
    invoke(0, 'start', ...task, '--usd', '10')
    const r = text('run', ...task, '--estimate', 'opus=2', '--', command, ...args.slice(1))
    assert.deepEqual([r.status, r.stdout], [2, ''])
    assert.match(r.stderr, reason)
    assert.deepEqual(invoke(0, 'status', ...task).pending, [])
  })

for (const [condition, turns] of [['no turns', []], ['a turn of zero tokens', [{ input_tokens: 0, output_tokens: 0 }]]])
  test(`a Codex receipt with ${condition} keeps its reservation pending`, (t) => {
    const { home, invoke, text } = fixture(t)
    const script = join(home, 'run_skill_case.py')
    const data = JSON.stringify({ provider: 'codex', model: 'gpt-6.2-sol', turns })
    writeFileSync(script, `import os\nopen(os.environ['ALLOWANCE_RECEIPT'], 'x').write('${data}')\n`)
    invoke(0, 'start', ...task, '--usd', '10')
    const r = text('run', ...task, '--estimate', 'gpt-6.2-sol=4', '--', 'python3', script)
    assert.equal(r.status, 2)
    assert.match(r.stderr, /No Codex usage/)
    assert.deepEqual(invoke(0, 'status', ...task).pending.map((p) => p.usd), [4])
  })

test('a legacy Claude breakdown supplies model and tokens without charging the total twice', (t) => {
  const { home, invoke } = fixture(t)
  writeFileSync(
    join(home, 'run.txt'),
    'cost_usd: 2.00\nclaude-opus-5-5: cost_usd 2.00, input 2, output 8, cache_read 20, cache_write 5\n',
  )
  const result = invoke(0, 'budget', '--claude', '1%', '--weekly', 'claude-opus-5-5=200', '--batch', home)
  assert.equal(result.limits.claude.after, 0)
  assert.equal(result.batch.models[0].tokens, 35)
  assert.equal(result.batch.models[0].attempts, 1)
})

test('a direct Claude command preserves output and exit status and charges reported dollars', (t) => {
  const { home, env, invoke } = fixture(t)
  const command = join(home, 'claude')
  writeFileSync(
    command,
    `#!/bin/sh
echo '{"total_cost_usd":1.25}'
exit 3
`,
    { mode: 0o700 },
  )
  invoke(0, 'start', ...task, '--usd', '8')
  const r = spawnSync(
    process.execPath,
    [
      cliPath,
      'run',
      ...task,
      '--estimate',
      'opus=2',
      '--',
      command,
      '-p',
      '--model',
      'opus',
      '--output-format',
      'json',
    ],
    { env, encoding: 'utf8' },
  )
  assert.equal(r.status, 3, r.stderr)
  assert.equal(r.stdout, '{"total_cost_usd":1.25}\n')
  assert.equal(invoke(0, 'status', ...task).remaining_usd, 6.75)
})

test('a direct Codex run charges actual tokens and keeps a rerouted attempt pending', (t) => {
  const { home, env, invoke } = fixture(t)
  const command = join(home, 'codex')
  writeFileSync(
    command,
    `#!/bin/sh
if [ "$5" = "reroute" ]; then
 echo '{"type":"item.completed","item":{"type":"error","message":"model rerouted: another model"}}'
fi
echo '{"type":"turn.completed","usage":{"input_tokens":100000,"cached_input_tokens":0,"output_tokens":5000}}'
`,
    { mode: 0o700 },
  )
  invoke(0, 'start', ...task, '--usd', '8')
  const run = (kind) =>
    spawnSync(
      process.execPath,
      [
        cliPath,
        'run',
        ...task,
        '--estimate',
        'gpt-6.3-astra=2',
        '--',
        command,
        'exec',
        '--model',
        'gpt-6.3-astra',
        '--json',
        kind,
      ],
      { env, encoding: 'utf8' },
    )
  const first = run('normal')
  assert.equal(first.status, 0, first.stderr)
  assert.equal(invoke(0, 'status', ...task).remaining_usd, 7)
  const next = run('reroute')
  assert.equal(next.status, 2, next.stderr)
  assert.match(next.stderr, /changed the requested model/)
  assert.equal(invoke(0, 'status', ...task).pending.length, 1)
})

test('a missing transcript can be archived with a warning', (t) => {
  const { home, env, invoke } = fixture(t)
  env.CLAUDE_CODE_SESSION_ID = 'test'
  const folder = join(home, '.claude/projects/work')
  mkdirSync(folder, { recursive: true })
  writeFileSync(join(folder, 'test.jsonl'), '')
  invoke(0, 'start', '--usd', '10')
  rmSync(join(folder, 'test.jsonl'))
  const r = invoke(1, 'stop')
  assert.deepEqual(r.incomplete, ['Missing transcript for claude:test'])
  assert.equal(r.warnings.length, 0)
  assert.deepEqual(invoke(0, 'history')[0].incomplete, ['Missing transcript for claude:test'])
})

test('Priors plans map aliases, flag provisional models and respect explicit rates', (t) => {
  const { invoke } = fixture(t)
  const r = invoke(
    0,
    'budget',
    '--claude',
    '1%',
    '--claude-plan',
    'claude-ultra',
    '--codex',
    '1%',
    '--codex-plan',
    'chatgpt-pro-10x',
    '--estimate',
    'sonnet=10',
    '--weekly',
    'claude-opus-5-5=2000',
  )
  assert.equal(r.alternatives.claude['claude-opus-5-5'], 20)
  assert.equal(r.alternatives.claude['claude-sonnet-5-5'], 30.4948)
  assert.equal(r.full_repeats, 3)
  assert.equal(r.priors['gpt-6.3-astra'].confidence, 'preliminary')
  assert.equal(r.priors['gpt-6.2-sol'].weeks, 4)
  assert.equal(r.alternatives.codex['gpt-6.2-sol'], 4.856)
  assert.equal(
    invoke(1, 'budget', '--codex', '1%', '--codex-plan', 'chatgpt-plus', '--estimate', 'gpt-6.1-terra=5')
      .fits,
    null,
  )
})

test('the report marks plan estimates of low confidence and preliminary ones', (t) => {
  const { text } = fixture(t)
  const plans = ['--claude', '1%', '--claude-plan', 'claude-ultra', '--codex', '1%', '--codex-plan', 'chatgpt-pro-10x']
  const r = text('budget', ...plans, '--estimate', 'sonnet=10')
  assert.equal(r.status, 0, r.stderr)
  const marked = [...r.stdout.matchAll(/^(\S+: \S+ estimate) from data of \d{4}-\d\d-\d\d/gm)].map((m) => m[1])
  assert.deepEqual(marked.sort(), [
    'claude-haiku-5-5: low-confidence estimate',
    'claude-sonnet-5-5: low-confidence estimate',
    'gpt-6.3-astra: preliminary estimate',
  ])
})

test('Priors refresh uses published mix and retains a complete offline snapshot on failure', async (t) => {
  const { home } = fixture(t)
  const { planRates, extract } =
    await import('../../agent-packages/allowance/.apm/skills/allowance/scripts/plans.mjs')
  const row = {
    benchmarkId: 'subscription-token-price',
    variantId: 'claude-sonnet-5.5@max',
    details: {
      mix: { cache: 0.5, input: 0.1, cacheWrite: 0.2, output: 0.2 },
      listPrice: { input: 2, cached: 1, output: 4 },
      plans: [{ plan: 'Claude Pro', feeUsd: 20, usdPerMtok: 0.1 }],
    },
  }
  const fourWeeks = { ...row, variantId: 'claude-opus-5.5@max', note: 'Four weeks a month.' }
  const snapshot = { date: '2026-12-12', observations: [row, fourWeeks] }
  assert.equal(extract({ snapshot }).plans['claude-pro']['claude-opus-5-5'].usd, 100)
  assert.equal(extract({ snapshot }).plans['claude-pro']['claude-sonnet-5-5'].usd, 92.31)
  const selected = { claude: 'claude-pro' }
  const before = await planRates(home, true, selected, {})
  const partial = await planRates(home, false, selected, {}, async () => ({
    ok: true,
    json: async () => ({ snapshot }),
  }))
  assert.deepEqual(partial, before)
})

test('a refreshed shared-limit ratio stays cached offline and the active task pins its original rate', async (t) => {
  const { home, invoke } = fixture(t)
  const { planRates } = await import('../../agent-packages/allowance/.apm/skills/allowance/scripts/plans.mjs')
  const bundled = JSON.parse(readFileSync(new URL('./plans.json', cli)))
  const names = {
    'claude-pro': 'Claude Pro',
    'claude-max-5x': 'Claude Max 5x',
    'claude-ultra': 'Claude Ultra',
    'chatgpt-plus': 'ChatGPT Plus',
    'chatgpt-pro-10x': 'ChatGPT Pro 10x',
    'chatgpt-pro-20x': 'ChatGPT Pro 20x',
    'chatgpt-pro-500': 'ChatGPT Pro 500',
    'google-ai-pro': 'Google AI Pro',
    'google-ai-ultra-5x': 'Google AI Ultra 5x',
    'google-ai-ultra-20x': 'Google AI Ultra 20x',
  }
  const observations = Object.entries(bundled.plans).flatMap(([id, models]) =>
    Object.keys(models).map((model) => ({
      benchmarkId: 'subscription-token-price',
      variantId: model + '@max',
      details: { plan: names[id], feeUsd: 100, ratio: 0.02, plans: [] },
    })),
  )
  const before = invoke(0, 'start', ...task, '--claude', '1%', '--claude-plan', 'claude-ultra')
  const fetchPlans = async () => ({
    ok: true,
    json: async () => ({ snapshot: { date: bundled.date, observations } }),
  })
  let now = Date.now()
  t.mock.method(Date, 'now', () => now)
  const request = t.mock.fn(fetchPlans)
  const online = () => planRates(home, false, { claude: 'claude-ultra' }, {}, request)
  const fresh = await online()
  now += 86400000 - 1
  await online()
  assert.equal(request.mock.callCount(), 1)
  now++
  await online()
  assert.equal(request.mock.callCount(), 2)
  assert.equal(fresh.weekly['claude-fable-5-2'], 1153.85)
  const offline = invoke(0, 'budget', '--claude', '1%', '--claude-plan', 'claude-ultra')
  assert.equal(offline.priors['claude-fable-5-2'].usd, 1153.85)
  assert.deepEqual(invoke(0, 'status', ...task).alternatives, before.alternatives)
})

function rollout(home, id, ...labels) {
  const dir = join(home, '.codex', 'sessions')
  mkdirSync(dir, { recursive: true })
  writeFileSync(
    join(dir, 'rollout-test-' + id + '.jsonl'),
    labels
      .map((plan_type) =>
        JSON.stringify({ type: 'event_msg', payload: { type: 'token_count', rate_limits: { plan_type } } }),
      )
      .join('\n'),
  )
}

test('one percentage gives each detected subscription its own pinned cap', (t) => {
  const { home, env, invoke } = fixture(t)
  env.CODEX_THREAD_ID = '11111111-1111-1111-1111-111111111111'
  rollout(home, env.CODEX_THREAD_ID, 'plus', 'prolite', null)
  writeFileSync(join(home, '.claude.json'), JSON.stringify({ oauthAccount: { planDisplayName: 'Ultra' } }))
  const r = invoke(0, 'start', '1%')
  assert.deepEqual(r.detected_plans, { claude: 'claude-ultra', codex: 'chatgpt-pro-10x' })
  assert.equal(r.limits.claude.cap, 1)
  assert.equal(r.limits.codex.cap, 1)
  assert.deepEqual(r.skipped_providers, [])
  rollout(home, env.CODEX_THREAD_ID, 'pro')
  writeFileSync(join(home, '.claude.json'), '{}')
  const status = invoke(0, 'status')
  assert.deepEqual(status.detected_plans, r.detected_plans)
  assert.deepEqual(status.alternatives, r.alternatives)
})

test('shorthand reports exclusions and refuses to guess from unrelated sessions', (t) => {
  const { home, env, invoke } = fixture(t)
  rollout(home, '22222222-2222-2222-2222-222222222222', 'pro')
  invoke(2, 'start', '1%', ...task)
  env.CLAUDE_CONFIG_DIR = join(home, 'custom')
  mkdirSync(env.CLAUDE_CONFIG_DIR)
  writeFileSync(
    join(env.CLAUDE_CONFIG_DIR, '.claude.json'),
    JSON.stringify({ oauthAccount: { planDisplayName: 'Claude Pro' } }),
  )
  const r = invoke(0, 'budget', '0.5%')
  assert.deepEqual(r.detected_plans, { claude: 'claude-pro' })
  assert.deepEqual(r.skipped_providers, ['codex'])
  assert.equal(r.limits.claude.cap, 0.5)
  assert.equal(invoke(1, 'budget', '1%', '--estimate', 'gpt-6-luna=1').fits, null)
  assert.equal(invoke(1, 'start', ...task, '--codex', '1%').fits, null)
  invoke(0, 'start', ...task, '1%')
  invoke(2, 'budget', '1%', '--claude', '2%')
  invoke(2, 'budget', '1%', '2%')
  invoke(2, 'budget', '1')
})

test('explicit plans and manual values take precedence over detected plans', (t) => {
  const { home, invoke } = fixture(t)
  writeFileSync(join(home, '.claude.json'), JSON.stringify({ oauthAccount: { planDisplayName: 'Ultra' } }))
  const r = invoke(
    0,
    'budget',
    '1%',
    '--claude-plan',
    'claude-pro',
    '--codex-weekly-usd',
    '500',
    '--weekly',
    'claude-sonnet-5-5=1000',
  )
  assert.deepEqual(r.detected_plans, {})
  assert.equal(r.alternatives.codex.codex, 5)
  assert.equal(r.alternatives.claude['claude-sonnet-5-5'], 10)
  assert.equal(Object.values(r.priors)[0].plan, 'claude-pro')
  assert.deepEqual(invoke(0, 'budget', '--usd', '5').detected_plans, {})
  assert.deepEqual(invoke(0, 'budget', '1%', '--claude-weekly-usd', '250').alternatives.claude, {
    claude: 2.5,
  })
})

test('unknown current plans require calibration even if an older label is known', (t) => {
  const { home, env, invoke } = fixture(t)
  env.CODEX_THREAD_ID = '33333333-3333-3333-3333-333333333333'
  rollout(home, env.CODEX_THREAD_ID, 'pro', 'unknown')
  writeFileSync(join(home, '.claude.json'), '{')
  invoke(2, 'budget', '1%')
  const r = invoke(1, 'budget', '--codex', '1%')
  assert.equal(r.fits, null)
  assert.match(r.warnings[0], /--codex-plan/)
})

test('Antigravity estimates use one preliminary Neon pool per Google AI plan', (t) => {
  const { invoke } = fixture(t)
  for (const [id, usd] of [
    ['google-ai-pro', 103.83],
    ['google-ai-ultra-5x', 600.43],
    ['google-ai-ultra-20x', 2401.73],
  ]) {
    const args = ['--gemini', '1%', '--gemini-plan', id]
    const r = invoke(0, 'budget', ...args, '--estimate', 'gemini-4-neon=1')
    assert.equal(r.priors['gemini-4-neon'].confidence, 'preliminary')
    assert.equal(r.alternatives.gemini['gemini-4-neon'], usd / 100)
    assert.equal(r.limits.gemini.planned, 100 / usd)
    invoke(3, 'budget', ...args, '--estimate', 'gemini-4-neon=25')
  }
  invoke(2, 'budget', '--gemini', '1%', '--gemini-plan', 'claude-pro')
  invoke(1, 'budget', '--gemini', '1%', '--gemini-plan', 'google-ai-pro', '--estimate', 'gemini-4-carbon=1')
})

test('a historical Antigravity round charges the Gemini pool using recorded dollars', (t) => {
  const { home, invoke } = fixture(t)
  writeFileSync(join(home, 'run.txt'), 'harness: agy\nmodel: gemini-4-neon\ncost_usd: 2\n')
  const r = invoke(3, 'budget', '--gemini', '1%', '--gemini-plan', 'google-ai-pro', '--batch', home)
  assert.equal(r.limits.gemini.planned, 200 / 103.83)
})

test('Priors four-week Antigravity pool excludes unrelated subscriptions', async () => {
  const { extract } = await import('../../agent-packages/allowance/.apm/skills/allowance/scripts/plans.mjs')
  const row = {
    benchmarkId: 'subscription-token-price',
    variantId: 'gemini-4-neon@max',
    note: '4-week monthly pool.',
    details: {
      mix: { cache: 0.5, input: 0.25, output: 0.25 },
      listPrice: { cached: 1, input: 2, output: 4 },
      plans: ['Google AI Pro', 'Claude Pro', 'ChatGPT Plus'].map((plan) => ({
        plan,
        feeUsd: 20,
        usdPerMtok: 0.1,
        preliminary: {},
      })),
    },
  }
  const { plans } = extract({ snapshot: { observations: [row] } })
  assert.deepEqual(Object.keys(plans), ['google-ai-pro'])
  assert.equal(plans['google-ai-pro']['gemini-4-neon'].usd, 100)
})

test('a pre-Gemini cache retains newer rates and labels the bundled Google fallback', (t) => {
  const { home, invoke } = fixture(t)
  const old = JSON.parse(readFileSync(new URL('./plans.json', cli)))
  const original = old.date
  old.date = '2099-01-01'
  for (const id of Object.keys(old.plans)) if (id.startsWith('google-ai-')) delete old.plans[id]
  old.plans['claude-pro']['claude-sonnet-5-5'].usd = 789
  writeFileSync(join(home, 'plans.json'), JSON.stringify(old))
  const r = invoke(
    0,
    'budget',
    '--claude',
    '1%',
    '--claude-plan',
    'claude-pro',
    '--gemini',
    '1%',
    '--gemini-plan',
    'google-ai-pro',
  )
  assert.equal(r.priors['claude-sonnet-5-5'].usd, 789)
  assert.equal(r.priors['gemini-4-neon'].snapshot, original)
})

test('a T3 grandchild shares the parent reservation while siblings outside that tree stay independent', (t) => {
  const { home, env, invoke } = fixture(t)
  const base = join(home, '.t3/userdata')
  mkdirSync(base, { recursive: true })
  const db = new DatabaseSync(join(base, 'statev2.sqlite'))
  db.exec(`CREATE TABLE orchestration_v2_projection_subagents(thread_id,child_thread_id);
 INSERT INTO orchestration_v2_projection_subagents VALUES ('root','child'),('child','leaf'),('root','other');
 CREATE TABLE orchestration_v2_projection_provider_threads(thread_id,driver,payload_json);`)
  const project = join(home, '.claude/projects/sample')
  mkdirSync(project, { recursive: true })
  for (const id of ['root', 'child', 'leaf', 'other']) {
    db.prepare('INSERT INTO orchestration_v2_projection_provider_threads VALUES(?,?,?)').run(
      id,
      'claude',
      JSON.stringify({ nativeThreadRef: { nativeId: id } }),
    )
    writeFileSync(join(project, id + '.jsonl'), '')
  }
  db.close()
  env.T3CODE_THREAD_ID = 'child'
  invoke(0, 'start', '--usd', '2', '--default-estimate', 'opus=1.5')
  const reserve = ['reserve', '--case-dir', home, '--model', 'opus']
  env.T3CODE_THREAD_ID = 'leaf'
  invoke(2, 'start', '--usd', '3')
  const r = invoke(0, ...reserve)
  assert.equal(r.scope, 't3:child')
  assert.equal(invoke(0, 'status').remaining_usd, 0.5)
  invoke(3, ...reserve)
  env.T3CODE_THREAD_ID = 'other'
  assert.equal(invoke(0, ...reserve), null)
  env.T3CODE_THREAD_ID = 'root'
  invoke(2, 'start', '--usd', '3')
  env.T3CODE_THREAD_ID = 'child'
  assert.equal(invoke(0, 'settle', '--attempt', r.attempt, '--actual', 'opus=0.6').remaining_usd, 1.4)
})

test('runner estimates prefer case P75, then other cases of that skill, then model defaults', (t) => {
  const { home, invoke } = fixture(t)
  const cases = join(home, 'cases')
  const dir = join(cases, 'one')
  const other = join(cases, 'two')
  mkdirSync(dir, { recursive: true })
  mkdirSync(other)
  for (const value of [1, 2, 3, 9])
    writeFileSync(join(dir, value + '.run.txt'), 'model: opus\ncost_usd: ' + value + '\n')
  writeFileSync(join(other, 'run.txt'), 'model: opus\ncost_usd: 12\n')
  invoke(0, 'start', ...task, '--usd', '100', '--default-estimate', 'sonnet=0.5')
  const reserve = (where, model, ...args) =>
    invoke(0, 'reserve', ...task, '--case-dir', where, '--model', model, ...args).usd
  assert.equal(reserve(dir, 'opus'), 3)
  assert.equal(reserve(join(cases, 'new'), 'opus'), 9)
  assert.equal(reserve(dir, 'sonnet'), 0.5)
  assert.equal(reserve(dir, 'opus', '--estimate', 'opus=4'), 4)
})

test('a partial Codex receipt cannot supply the automatic estimate for a whole case', (t) => {
  const { home, invoke } = fixture(t)
  writeFileSync(
    join(home, 'run.txt'),
    'harness: codex\nmodel: gpt-6.2-sol\nusage_scope: main session\ncost_usd: 1\n',
  )
  invoke(0, 'start', ...task, '--usd', '2', '--default-estimate', 'gpt-6.2-sol=3')
  invoke(3, 'reserve', ...task, '--case-dir', home, '--model', 'gpt-6.2-sol')
  assert.deepEqual(invoke(0, 'status', ...task).pending, [])
})

test('the cost tree separates a T3 delegation from a named Claude agent and totals each model once', (t) => {
  const { home, env, invoke } = fixture(t)
  env.T3CODE_THREAD_ID = 'main'
  const base = join(home, '.t3/userdata')
  mkdirSync(base, { recursive: true })
  const key = '12121212-1111-1111-1111-111111111111'
  const db = new DatabaseSync(join(base, 'statev2.sqlite'))
  db.exec(`CREATE TABLE orchestration_v2_projection_threads(thread_id,title);
 INSERT INTO orchestration_v2_projection_threads VALUES ('main','Release'),('docs','Docs'),('review','Review examples');
 CREATE TABLE orchestration_v2_projection_subagents(thread_id,child_thread_id,payload_json);
 INSERT INTO orchestration_v2_projection_subagents VALUES ('main','docs','{}'),('docs','review','{"nativeTaskRef":{"nativeId":"abc"}}');
 CREATE TABLE orchestration_v2_projection_provider_threads(thread_id,driver,payload_json);
 INSERT INTO orchestration_v2_projection_provider_threads VALUES ('main','codex','{"nativeThreadRef":{"nativeId":"${key}"}}'),('docs','claudeAgent','{"nativeThreadRef":{"nativeId":"local"}}');`)
  db.close()
  const project = join(home, '.claude/projects/test')
  mkdirSync(join(project, 'local/subagents'), { recursive: true })
  const message = (id, n) =>
    JSON.stringify({
      type: 'assistant',
      message: { id, model: 'claude-opus-5-5', usage: { input_tokens: n, output_tokens: 0 } },
    })
  writeFileSync(join(home, '.claude.json'), JSON.stringify({ oauthAccount: { planDisplayName: 'Ultra' } }))
  writeFileSync(join(project, 'local.jsonl'), message('a', 50000))
  writeFileSync(
    join(project, 'local/subagents/agent-abc.jsonl'),
    [message('a', 50000), message('b', 100000)].join('\n'),
  )
  rollout(home, key, 'prolite')
  const file = join(home, '.codex/sessions', 'rollout-test-' + key + '.jsonl')
  const record = {
    type: 'token_usage_record',
    payload: { model: 'gpt-6.3-astra', response_id: 'r', usage: { input_tokens: 50000, output_tokens: 0 } },
  }
  writeFileSync(file, readFileSync(file, 'utf8') + '\n' + JSON.stringify(record))
  const r = invoke(0, 'status', '--total', '--tree')
  assert.equal(r.known_usd, 1)
  assert.equal(r.tree.title, 'Release')
  assert.equal(r.tree.known_usd, 0.4)
  assert.equal(r.tree.subtree_usd, 1)
  const [docs] = r.tree.children
  assert.equal(docs.title, 'Docs')
  assert.equal(docs.share_percent, 20)
  assert.equal(docs.subtree_share_percent.toFixed(1), '60.0')
  const text = spawnSync(process.execPath, [cliPath, 'status', '--tree'], { env, encoding: 'utf8' })
  assert.equal(text.status, 0, text.stderr)
  assert.match(text.stdout, /Estimated weekly usage: .*codex .*%/)
  assert.match(text.stdout, /Docs  [$]0[.]2000  20[.]0% [(]branch [$]0[.]6000, 60[.]0%[)]/)
  assert.equal(docs.children[0].title, 'Review examples')
  assert.equal(docs.children[0].known_usd, 0.4)
  assert.deepEqual(r.detected_plans, { claude: 'claude-ultra', codex: 'chatgpt-pro-10x' })
  assert.equal(r.weekly_percent.claude.toFixed(6), (60 / 3049.48).toFixed(6))
  assert.equal(r.weekly_percent.codex.toFixed(6), (40 / 1148.4).toFixed(6))
  const plain = invoke(0, 'status')
  assert.equal(plain.known_usd, r.known_usd)
  assert.equal(plain.tree, undefined)
})

test('a budget tree subtracts the baseline per agent and preserves the full transcript view', (t) => {
  const { home, env, invoke } = fixture(t)
  env.CLAUDE_CODE_SESSION_ID = 'main'
  const dir = join(home, '.claude/projects/demo')
  mkdirSync(join(dir, 'main/subagents'), { recursive: true })
  const msg = (id) =>
    JSON.stringify({
      type: 'assistant',
      message: { id, model: 'claude-sonnet-5-5', usage: { input_tokens: 50000, output_tokens: 0 } },
    })
  writeFileSync(join(dir, 'main.jsonl'), msg('old'))
  writeFileSync(join(dir, 'main/subagents/agent-abc.jsonl'), msg('child'))
  writeFileSync(
    join(dir, 'main/subagents/agent-abc.meta.json'),
    JSON.stringify({ description: 'Review\nAPI', prompt: 'private' }),
  )
  invoke(0, 'start', '--usd', '5')
  writeFileSync(join(dir, 'main/subagents/agent-abc.jsonl'), [msg('child'), msg('more')].join('\n'))
  const r = invoke(0, 'status', '--tree')
  assert.equal(r.tree.known_usd, 0)
  assert.equal(r.tree.children[0].title, 'Review API')
  assert.equal(r.tree.children[0].known_usd, 0.1)
  assert.equal(r.tree.children[0].share_percent.toFixed(4), '100.0000')
  assert.equal(JSON.stringify(r).includes('private'), false)
  const all = invoke(0, 'status', '--tree', '--total')
  assert.equal(all.tree.children[0].known_usd, 0.2)
  assert.equal(all.tree.known_usd, 0.1)
})

test('native Codex child costs follow spawn edges and exclude inherited turns and unrelated sessions', (t) => {
  const { home, env, invoke } = fixture(t)
  const ids = ['1', '2', '3'].map((n) => n.repeat(8) + '-1234-1234-1234-123456789012')
  env.CODEX_THREAD_ID = ids[0]
  for (const [index, key] of ids.entries()) {
    rollout(home, key, 'plus')
    const record = {
      type: 'token_usage_record',
      payload: { model: 'gpt-6.2-sol', usage: { input_tokens: 100000, output_tokens: 0 } },
    }
    const meta = { type: 'session_meta', payload: { subagent_history_start_ordinal: index === 1 ? 2 : 0 } }
    writeFileSync(
      join(home, '.codex/sessions', 'rollout-test-' + key + '.jsonl'),
      [meta, record, record].map((r) => JSON.stringify(r)).join('\n'),
    )
  }
  const db = new DatabaseSync(join(home, '.codex/state_5.sqlite'))
  db.exec(`INSERT INTO threads VALUES ('${ids[0]}',NULL,'Migration',NULL),('${ids[1]}','/root/tests',NULL,NULL);
 INSERT INTO thread_spawn_edges VALUES ('${ids[0]}','${ids[1]}');`)
  db.close()
  const r = invoke(0, 'status', '--tree')
  assert.equal(r.tree.title, 'Migration')
  assert.equal(r.tree.known_usd, 0.4)
  assert.equal(r.tree.children.length, 1)
  assert.equal(r.tree.children[0].title, '/root/tests')
  assert.equal(r.tree.children[0].known_usd, 0.2)
  assert.equal(r.weekly_percent.codex, undefined)
})

test('a named task separates recorded costs from pending estimates and sorts by branch cost', (t) => {
  const { home, invoke } = fixture(t)
  invoke(0, 'start', ...task, '--usd', '10', '--default-estimate', 'opus=2')
  const reserve = ['reserve', ...task, '--case-dir', home, '--model', 'opus']
  writeFileSync(join(home, '.claude.json'), JSON.stringify({ oauthAccount: { planDisplayName: 'Ultra' } }))
  const first = invoke(0, ...reserve)
  assert.equal(invoke(0, 'status', ...task, '--tree').detected_plans.claude, 'claude-ultra')
  invoke(0, 'settle', ...task, '--attempt', first.attempt, '--actual', 'opus=1')
  invoke(0, ...reserve)
  const r = invoke(0, 'status', ...task, '--tree')
  assert.equal(r.known_usd, 1)
  assert.equal(r.committed_usd, 3)
  assert.deepEqual(
    r.tree.children.map((c) => [c.title, c.known_usd]),
    [
      ['Pending reservations', 2],
      ['Isolated runs', 1],
    ],
  )
})

test('missing model pricing leaves the known branches visible with an incomplete total', (t) => {
  const { home, env, invoke } = fixture(t)
  env.CLAUDE_CODE_SESSION_ID = 'test'
  const project = join(home, '.claude/projects/data')
  mkdirSync(join(project, 'test/subagents'), { recursive: true })
  const message = (id, model) =>
    JSON.stringify({
      type: 'assistant',
      message: { id, model, usage: { input_tokens: 100000, output_tokens: 0 } },
    })
  writeFileSync(join(project, 'test.jsonl'), message('a', 'claude-opus-5-5'))
  writeFileSync(join(project, 'test/subagents/agent-y.jsonl'), message('b', 'claude-missing'))
  const r = invoke(1, 'status', '--tree')
  assert.equal(r.tree.known_usd, 0.4)
  assert.equal(r.tree.children[0].models[0].usd, null)
  const text = spawnSync(process.execPath, [cliPath, 'status', '--tree'], { env, encoding: 'utf8' })
  assert.equal(text.status, 1, text.stderr)
  assert.match(text.stderr, /Unknown cost for claude-missing/)
  assert.match(text.stdout, /[+] unknown/)
  assert.match(r.warnings[0], /Unknown cost/)
})

test('an unpriced model refreshes the catalog after a minute and a priced model only after a day', async (t) => {
  const { home } = fixture(t)
  const model = 'claude-sonnet-5-5'
  const data = { cost: { input: 6, output: 20, cache_read: 1, cache_write: 7 } }
  let calls = 0
  const request = async () => {
    calls++
    return {
      ok: true,
      json: async () => ({
        anthropic: { models: { [model]: data } },
        openai: { models: { 'gpt-6.3-astra': data } },
      }),
    }
  }
  await catalog(home, false, [model], request)
  const path = join(home, 'prices.json')
  const age = (ms) => writeFileSync(path, JSON.stringify({ ...JSON.parse(readFileSync(path)), time: Date.now() - ms }))
  calls = 0
  age(61_000)
  await catalog(home, false, [model], request)
  assert.equal(calls, 0, 'a priced model asked for the catalog 61 seconds after the last refresh')
  await catalog(home, false, ['claude-unpriced'], request)
  assert.equal(calls, 1, 'an unpriced model did not ask for the catalog 61 seconds after the last refresh')
  age(30_000)
  await catalog(home, false, ['claude-unpriced'], request)
  assert.equal(calls, 1, 'an unpriced model asked for the catalog 30 seconds after the last refresh')
})

test('a T3 thread that is queued and has no native session holds no usage', (t) => {
  const { home, env, invoke } = fixture(t)
  env.T3CODE_THREAD_ID = 'root'
  const folder = join(home, '.t3/userdata')
  mkdirSync(folder, { recursive: true })
  const db = new DatabaseSync(join(folder, 'statev2.sqlite'))
  db.exec(`CREATE TABLE orchestration_v2_projection_subagents(thread_id,child_thread_id);
    INSERT INTO orchestration_v2_projection_subagents VALUES ('root','child');
    CREATE TABLE orchestration_v2_projection_provider_threads(thread_id,driver,payload_json);`)
  const provider = db.prepare('INSERT INTO orchestration_v2_projection_provider_threads VALUES(?,?,?)')
  provider.run('root', 'claudeAgent', JSON.stringify({ nativeThreadRef: { nativeId: 'abc' } }))
  provider.run('child', 'codex', JSON.stringify({ nativeThreadRef: null, status: 'not_loaded' }))
  const project = join(home, '.claude/projects/foo')
  mkdirSync(project, { recursive: true })
  writeFileSync(join(project, 'abc.jsonl'), '')
  const reserve = ['reserve', '--model', 'opus', '--case-dir', home, '--estimate', 'opus=1']
  invoke(0, 'start', '--usd', '5')
  assert.equal(invoke(0, ...reserve).usd, 1)
  provider.run('child', 'codex', JSON.stringify({ nativeThreadRef: null, status: 'ready' }))
  db.close()
  const started = spawnSync(process.execPath, [cliPath, 'reserve', '--json', ...reserve.slice(1)], {
    env,
    encoding: 'utf8',
  })
  assert.equal(started.status, 1, 'a thread that has started and has no native session is lost usage')
  assert.match(started.stderr + started.stdout, /Unresolved native session/)
})

test('a command that cannot start releases its reservation', (t) => {
  const { invoke } = fixture(t)
  invoke(0, 'start', ...task, '--usd', '20')
  invoke(2, 'run', ...task, '--estimate', 'opus=15', '--', 'allowance-test-no-such-python', 'run_skill_case.py')
  assert.deepEqual(invoke(0, 'status', ...task).pending, [])
})

test('a manual settlement keeps the provider of the attempt it settles', (t) => {
  const { home, invoke } = fixture(t)
  invoke(0, 'start', ...task, '--usd', '20', '--default-estimate', 'opus=2')
  const attempt = invoke(0, 'reserve', ...task, '--case-dir', home, '--model', 'opus').attempt
  invoke(2, 'settle', ...task, '--attempt', attempt, '--actual', 'gpt-6.2-sol=1')
  assert.equal(invoke(0, 'status', ...task).pending.length, 1)
  invoke(0, 'settle', ...task, '--attempt', attempt, '--actual', 'opus=1')
  assert.deepEqual(invoke(0, 'status', ...task).pending, [])
})

// A reader of a named pipe waits until a writer opens it, so the transcript read takes as long as the test wants.
async function reservingReader(t, { home, env }, transcript) {
  rmSync(transcript)
  assert.equal(spawnSync('mkfifo', [transcript]).status, 0)
  const child = spawn(
    process.execPath,
    [cliPath, 'reserve', '--json', '--model', 'opus', '--case-dir', home, '--estimate', 'opus=1'],
    { env, stdio: ['ignore', 'pipe', 'pipe'] },
  )
  let output = ''
  child.stdout.on('data', (data) => (output += data))
  child.stderr.on('data', (data) => (output += data))
  const exit = new Promise((resolve) => child.on('close', (code) => resolve([code, output])))
  t.after(() => child.kill('SIGKILL'))
  for (;;) {
    try {
      // This open fails with ENXIO until the pipe has a reader.
      const fd = openSync(transcript, constants.O_WRONLY | constants.O_NONBLOCK)
      return { exit, release: () => closeSync(fd) }
    } catch (e) {
      if (e.code !== 'ENXIO') throw e
      assert.equal(child.exitCode, null, 'the reservation ended before it read the transcript: ' + output)
      await new Promise((resolve) => setTimeout(resolve, 20))
    }
  }
}

test('a settlement and another reservation finish while a reservation reads the transcripts', { timeout: 60000 }, async (t) => {
  const run = fixture(t)
  const { home, env, invoke } = run
  const { file } = claudeSession(home, env, null)
  invoke(0, 'start', '--usd', '5')
  invoke(0, 'start', ...task, '--usd', '5')
  const earlier = invoke(0, 'reserve', '--case-dir', home, '--model', 'opus', '--estimate', 'opus=3').attempt
  const reader = await reservingReader(t, run, file)
  // Neither command below reads the pipe: the settlement gets its cost on standard input, and the other budget is named.
  const settle = [cliPath, 'settle', '--session', 'claude:test', '--attempt', earlier, '--receipt']
  const input = JSON.stringify({ provider: 'claude', model: 'opus', usd: 4.5 })
  const settled = spawnSync(process.execPath, settle, { env, input, encoding: 'utf8' })
  assert.equal(settled.status, 0, settled.stderr)
  invoke(0, 'reserve', ...task, '--case-dir', home, '--model', 'opus', '--estimate', 'opus=1')
  reader.release()
  const [code, output] = await reader.exit
  assert.equal(code, 3, 'the $4.50 settled during the read leaves $0.50, less than the $1 estimate: ' + output)
})

const opus6 = 'claude-opus-5-6'
const opus6Price = `${opus6}=input:5,cache_read:0.5,output:25`

test('a price given on the command line lets a budget count a model the catalog does not list', (t) => {
  const { home, env, invoke } = fixture(t)
  claudeSession(home, env, opus6, 100000)
  assert.match(invoke(1, 'start', '--usd', '10').warnings[0], /Unknown cost for claude-opus-5-6/)
  invoke(0, 'start', '--usd', '10', '--default-estimate', opus6 + '=1', '--price', opus6Price)
  assert.equal(invoke(0, 'status').known_usd, 0)
  const run = invoke(0, 'reserve', '--model', opus6, '--case-dir', home)
  assert.equal(run.usd, 1)
  invoke(0, 'settle', '--attempt', run.attempt, '--actual', opus6 + '=0.5')
  assert.equal(invoke(0, 'status').known_usd, 0.5)
})

test('extend --price prices a model that appears after the budget started', (t) => {
  const { home, env, invoke } = fixture(t)
  const session = claudeSession(home, env, null)
  invoke(0, 'start', '--usd', '10')
  session.write(opus6, 100000)
  assert.match(invoke(1, 'status').warnings[0], /Unknown cost for claude-opus-5-6/)
  invoke(2, 'status', '--price', opus6Price)
  invoke(0, 'extend', '--price', opus6Price)
  assert.equal(invoke(0, 'status').known_usd, 0.5)
})

test('a price states every field it sets in USD per million tokens and no other', (t) => {
  const { invoke } = fixture(t)
  for (const bad of [
    opus6 + '=input:5,output:25',
    opus6 + '=input:5,cache_read:0.5,output:25,speed:1',
    opus6 + '=input:5,cache_read:0.5,output:25,output:30',
    opus6 + '=input:5,cache_read:0.5,output:0',
    opus6 + '=5,0.5,25',
    'opus=input:5,cache_read:0.5,output:25',
  ])
    invoke(2, 'budget', '--usd', '10', '--price', bad)
})

test('a price leaves an unset cache write unknown, not free', (t) => {
  const { home, env, invoke } = fixture(t)
  claudeSession(home, env, opus6, 0)
  writeFileSync(
    join(home, '.claude/projects/work/test.jsonl'),
    JSON.stringify({
      type: 'assistant',
      message: { id: 'a', model: opus6, usage: { input_tokens: 10, output_tokens: 10, cache_creation_input_tokens: 1000 } },
    }),
  )
  assert.match(invoke(1, 'start', '--usd', '10', '--price', opus6Price).warnings[0], /Unknown cost for claude-opus-5-6/)
  const priced = opus6Price + ',cache_write:6.25'
  assert.deepEqual(invoke(0, 'start', '--usd', '10', '--price', priced).warnings, [])
})

test('stop and settle --actual finish when a transcript cannot be read and report the total as incomplete', (t) => {
  const { home, env, invoke } = fixture(t)
  const session = claudeSession(home, env, null)
  invoke(0, 'start', '--usd', '10', '--default-estimate', 'opus=1')
  const run = invoke(0, 'reserve', '--model', 'opus', '--case-dir', home)
  writeFileSync(session.file, 'not json\n{}\n')
  const settled = invoke(1, 'settle', '--attempt', run.attempt, '--actual', 'opus=0.5')
  assert.match(settled.incomplete[0], /^Transcripts unreadable: Invalid JSON/)
  assert.equal(settled.known_usd, 0.5)
  const stopped = invoke(1, 'stop')
  assert.match(stopped.incomplete[0], /^Transcripts unreadable/)
  assert.match(invoke(0, 'history')[0].incomplete[0], /^Transcripts unreadable/)
  const text = spawnSync(process.execPath, [cliPath, 'history'], { env, encoding: 'utf8' })
  assert.match(text.stdout, /^Incomplete spend: Transcripts unreadable/m)
})

test('a Codex run that records only its main session settles as a lower bound', (t) => {
  const { env, home, invoke } = fixture(t)
  const model = 'gpt-6.2-sol'
  invoke(0, 'start', ...task, '--usd', '1', '--default-estimate', model + '=0.5')
  const run = invoke(0, 'reserve', ...task, '--model', model, '--case-dir', home)
  const turns = [{ input_tokens: 100000, cached_input_tokens: 0, output_tokens: 0 }]
  const args = [cliPath, 'settle', ...task, '--attempt', run.attempt, '--receipt']
  const result = spawnSync(process.execPath, args, {
    env,
    input: JSON.stringify({ provider: 'codex', model, turns, main_only: true }),
    encoding: 'utf8',
  })
  assert.equal(result.status, 0, result.stderr)
  const status = invoke(0, 'status', ...task)
  assert.deepEqual(status.pending, [])
  assert.equal(status.models[0].lower_bound, true)
  const text = spawnSync(process.execPath, [cliPath, 'status', ...task], { env, encoding: 'utf8' })
  assert.match(text.stdout, /^gpt-6\.2-sol lower bound: usage of its subagents is not included$/m)
})

test('a settlement keeps the whole amount when the transcript that held the baseline cannot be read', (t) => {
  const { home, env, invoke } = fixture(t)
  const session = claudeSession(home, env, 'claude-opus-5-5', 100000)
  invoke(0, 'start', '--usd', '10', '--default-estimate', 'claude-opus-5-5=1')
  const run = invoke(0, 'reserve', '--model', 'claude-opus-5-5', '--case-dir', home)
  writeFileSync(session.file, 'not json\n{}\n')
  const settled = invoke(1, 'settle', '--attempt', run.attempt, '--actual', 'claude-opus-5-5=0.5')
  assert.equal(settled.known_usd, 0.5)
  assert.equal(invoke(1, 'stop').known_usd, 0.5)
})

test('extend --price refuses to change a price the budget started with', (t) => {
  const { home, env, invoke } = fixture(t)
  claudeSession(home, env, opus6, 100000)
  invoke(0, 'start', '--usd', '10', '--price', opus6Price)
  invoke(2, 'extend', '--price', `${opus6}=input:8,cache_read:0.5,output:25`)
  assert.equal(invoke(0, 'status').known_usd, 0)
})

test('the session tree shows recorded spend, spend with reservations and a lower bound as separate lines', (t) => {
  const { home, env, invoke } = fixture(t)
  const model = 'gpt-6.2-sol'
  invoke(0, 'start', ...task, '--usd', '5', '--default-estimate', model + '=1')
  const done = invoke(0, 'reserve', ...task, '--model', model, '--case-dir', home)
  const turns = [{ input_tokens: 100000, cached_input_tokens: 0, output_tokens: 0 }]
  const settle = [cliPath, 'settle', ...task, '--attempt', done.attempt, '--receipt']
  const input = JSON.stringify({ provider: 'codex', model, turns, main_only: true })
  assert.equal(spawnSync(process.execPath, settle, { env, input, encoding: 'utf8' }).status, 0)
  invoke(0, 'reserve', ...task, '--model', model, '--case-dir', home)
  const text = spawnSync(process.execPath, [cliPath, 'status', ...task, '--tree'], { env, encoding: 'utf8' })
  assert.match(text.stdout, /^Known API equivalent: \$0\.2000$/m)
  assert.match(text.stdout, /^Including reservations: \$1\.2000$/m)
  assert.match(text.stdout, /^gpt-6\.2-sol lower bound: usage of its subagents is not included$/m)
})
