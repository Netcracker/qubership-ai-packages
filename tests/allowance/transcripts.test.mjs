import { test } from 'node:test'
import assert from 'node:assert/strict'
import { mkdirSync, rmSync, writeFileSync } from 'node:fs'
import { DatabaseSync } from 'node:sqlite'
import { join } from 'node:path'
import { zstdCompressSync } from 'node:zlib'
import { price } from '../../agent-packages/allowance/.apm/skills/allowance/scripts/prices.mjs'
import { claudeSession, codexIndex, fixture } from './fixture.mjs'

// The bundled price of this model is $2 per million input tokens.
const sol = 'gpt-6.2-sol'
const main = '11111111-1234-1234-1234-123456789012'
const child = '22222222-1234-1234-1234-123456789012'

const record = (tokens, response_id) => ({
  type: 'token_usage_record',
  payload: { model: sol, response_id, usage: { input_tokens: tokens, output_tokens: 0 } },
})
const counter = (tokens) => ({
  type: 'event_msg',
  payload: { type: 'token_count', info: { total_token_usage: { input_tokens: tokens, output_tokens: 0 } } },
})
const turn = { type: 'turn_context', payload: { model: sol } }

function rollout(folder, id, events, { compressed = false } = {}) {
  mkdirSync(folder, { recursive: true })
  const text = events.map((e) => JSON.stringify(e)).join('\n')
  const file = join(folder, `rollout-test-${id}.jsonl`)
  if (compressed) writeFileSync(file + '.zst', zstdCompressSync(text))
  else writeFileSync(file, text)
}

test('usage of an idle Codex session is read from its compressed rollout', (t) => {
  const { home, env, invoke } = fixture(t)
  env.CODEX_THREAD_ID = main
  rollout(join(home, '.codex/sessions'), main, [record(100000)], { compressed: true })
  assert.equal(invoke(0, 'status').known_usd, 0.2)
})

for (const [plain, compressed] of [
  ['sessions', 'archived_sessions'],
  ['archived_sessions', 'sessions'],
])
  test(`a plain rollout in ${plain} is read instead of a compressed one in ${compressed}`, (t) => {
    const { home, env, invoke } = fixture(t)
    env.CODEX_THREAD_ID = main
    rollout(join(home, '.codex', plain), main, [record(100000)])
    rollout(join(home, '.codex', compressed), main, [record(50000)], { compressed: true })
    assert.equal(invoke(0, 'status').known_usd, 0.2)
  })

test('subagents are found through the Codex index in CODEX_SQLITE_HOME', (t) => {
  const { home, env, invoke } = fixture(t)
  env.CODEX_THREAD_ID = main
  env.CODEX_SQLITE_HOME = join(home, 'index')
  codexIndex(env.CODEX_SQLITE_HOME, [main, child])
  rollout(join(home, '.codex/sessions'), main, [record(100000)])
  rollout(join(home, '.codex/sessions'), child, [record(100000)])
  assert.equal(invoke(0, 'status').known_usd, 0.4)
})

for (const [condition, damage] of [
  ['missing', (file) => rmSync(file)],
  ['not a database', (file) => writeFileSync(file, 'private words '.repeat(100))],
])
  test(`a Codex index that is ${condition} leaves the total incomplete`, (t) => {
    const { home, env, invoke } = fixture(t)
    env.CODEX_THREAD_ID = main
    rollout(join(home, '.codex/sessions'), main, [record(100000)])
    const index = join(home, '.codex/state_5.sqlite')
    damage(index)
    const r = invoke(1, 'status')
    assert.equal(r.known_usd, 0.2)
    assert.deepEqual(r.warnings, ['Codex subagents not counted: cannot read ' + index])
  })

test('a Codex counter counts only its growth after the history a subagent inherited', (t) => {
  const { home, env, invoke } = fixture(t)
  env.CODEX_THREAD_ID = main
  const meta = { type: 'session_meta', payload: { subagent_history_start_ordinal: 3 } }
  rollout(join(home, '.codex/sessions'), main, [meta, turn, counter(100000), counter(150000)])
  assert.equal(invoke(0, 'status').known_usd, 0.1)
})

test('a Codex counter that goes down is an error', (t) => {
  const { home, env, text } = fixture(t)
  env.CODEX_THREAD_ID = main
  rollout(join(home, '.codex/sessions'), main, [turn, counter(100000), counter(50000)])
  const r = text('status')
  assert.equal(r.status, 2)
  assert.match(r.stderr, /Counter reset in .*rollout-test-1/)
})

test('a Codex session bound to two T3 threads is charged once', (t) => {
  const { home, env, invoke } = fixture(t)
  env.T3CODE_THREAD_ID = 'root'
  mkdirSync(join(home, '.t3/userdata'), { recursive: true })
  const db = new DatabaseSync(join(home, '.t3/userdata/statev2.sqlite'))
  const native = JSON.stringify({ nativeThreadRef: { nativeId: main } })
  db.exec(`CREATE TABLE orchestration_v2_projection_subagents(thread_id,child_thread_id);
    INSERT INTO orchestration_v2_projection_subagents VALUES ('root','child');
    CREATE TABLE orchestration_v2_projection_provider_threads(thread_id,driver,payload_json);
    INSERT INTO orchestration_v2_projection_provider_threads VALUES ('root','codex','${native}'),('child','codex','${native}');`)
  db.close()
  rollout(join(home, '.codex/sessions'), main, [record(100000)])
  assert.equal(invoke(0, 'status').known_usd, 0.2)
})

test('a request pays the long-context price only above the threshold', () => {
  const rates = { [sol]: { input: 2, cache_read: 0.1, output: 10, threshold: 272000, above_input: 4, above_cache_read: 0.2, above_output: 15 } }
  assert.equal(price(rates, sol, [272000, 0, 0, 0, 0]), 0.544)
  assert.equal(price(rates, sol, [272001, 0, 0, 0, 0]), 1.088004)
})

test('a price given on the command line keeps the long-context price of the catalog', (t) => {
  const { home, env, invoke } = fixture(t)
  env.CODEX_THREAD_ID = main
  rollout(join(home, '.codex/sessions'), main, [record(100000), record(300000)])
  // $0.30 at the given $3, and $1.20 at the catalog's long-context $4.
  assert.equal(invoke(0, 'status', '--price', sol + '=input:3,cache_read:0.1,output:10').known_usd, 1.5)
})

for (const view of [[], ['--tree']])
  test(`the report of a Codex session names what it does not count: ${['status', ...view].join(' ')}`, (t) => {
    const { home, env, text } = fixture(t)
    env.CODEX_THREAD_ID = main
    rollout(join(home, '.codex/sessions'), main, [record(100000)])
    assert.match(text('status', ...view).stdout, /^Not counted: Codex approval reviews and \/review sessions$/m)
  })

test('the report of a Codex session without usage names what it does not count', (t) => {
  const { home, env, invoke } = fixture(t)
  env.CODEX_THREAD_ID = main
  rollout(join(home, '.codex/sessions'), main, [turn])
  invoke(0, 'start', '--usd', '10')
  assert.deepEqual(invoke(0, 'status').not_counted, ['Codex approval reviews and /review sessions'])
})

test('stop names the uncounted Codex reviews of a T3 thread whose rollout cannot be read', (t) => {
  const { home, env, invoke } = fixture(t)
  env.T3CODE_THREAD_ID = 'root'
  mkdirSync(join(home, '.t3/userdata'), { recursive: true })
  const db = new DatabaseSync(join(home, '.t3/userdata/statev2.sqlite'))
  const native = JSON.stringify({ nativeThreadRef: { nativeId: main } })
  db.exec(`CREATE TABLE orchestration_v2_projection_subagents(thread_id,child_thread_id);
    CREATE TABLE orchestration_v2_projection_provider_threads(thread_id,driver,payload_json);
    INSERT INTO orchestration_v2_projection_provider_threads VALUES ('root','codex','${native}');`)
  db.close()
  rollout(join(home, '.codex/sessions'), main, [turn])
  invoke(0, 'start', '--usd', '10')
  writeFileSync(join(home, '.codex/sessions', `rollout-test-${main}.jsonl`), 'not json\n{}\n')
  const stopped = invoke(1, 'stop')
  assert.match(stopped.incomplete[0], /^Transcripts unreadable/)
  assert.deepEqual(stopped.not_counted, ['Codex approval reviews and /review sessions'])
})

test('the report of a Claude session says nothing about Codex reviews', (t) => {
  const { home, env, invoke } = fixture(t)
  claudeSession(home, env, 'claude-opus-5-5', 1000)
  assert.equal(invoke(0, 'status').not_counted, undefined)
})

for (const scope of ['claude:gone', 'codex:' + main, 'antigravity:gone'])
  test(`status names the missing transcript when ${scope} is the only session`, (t) => {
    const { invoke } = fixture(t)
    assert.deepEqual(invoke(1, 'status', '--session', scope).warnings, ['Missing transcript for ' + scope])
  })
