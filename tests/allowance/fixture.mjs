import assert from 'node:assert/strict'
import { mkdirSync, mkdtempSync, rmSync, writeFileSync } from 'node:fs'
import { spawnSync } from 'node:child_process'
import { DatabaseSync } from 'node:sqlite'
import { fileURLToPath } from 'node:url'
import { tmpdir } from 'node:os'
import { join } from 'node:path'

export const cli = new URL(
  '../../agent-packages/allowance/.apm/skills/allowance/scripts/allowance.mjs',
  import.meta.url,
)
export const cliPath = fileURLToPath(cli)

export function fixture(t) {
  const home = mkdtempSync(join(tmpdir(), 'allowance-test-'))
  t.after(() => rmSync(home, { recursive: true, force: true }))
  codexIndex(join(home, '.codex'))
  const env = { HOME: home, ALLOWANCE_HOME: home, ALLOWANCE_OFFLINE: '1', PATH: process.env.PATH }
  function invoke(exit, ...args) {
    const r = spawnSync(process.execPath, [cliPath, args[0], '--json', ...args.slice(1)], {
      env,
      encoding: 'utf8',
    })
    assert.equal(r.status, exit, r.stderr + r.stdout)
    return r.stdout && JSON.parse(r.stdout)
  }
  // Runs the CLI without --json, as a user reads it.
  function text(...args) {
    return spawnSync(process.execPath, [cliPath, ...args], { env, encoding: 'utf8' })
  }
  return { home, env, invoke, text }
}

// The index in which Codex records its threads and the subagents each one spawned. Each edge is [parent, child].
export function codexIndex(folder, ...edges) {
  mkdirSync(folder, { recursive: true })
  const db = new DatabaseSync(join(folder, 'state_5.sqlite'))
  db.exec(`CREATE TABLE IF NOT EXISTS threads(id,agent_path,name,agent_nickname);
    CREATE TABLE IF NOT EXISTS thread_spawn_edges(parent_thread_id,child_thread_id);`)
  for (const edge of edges) db.prepare('INSERT INTO thread_spawn_edges VALUES(?,?)').run(...edge)
  db.close()
}

// The current Claude session, with one message of `tokens` input tokens, or none without a model.
export function claudeSession(home, env, model, tokens) {
  env.CLAUDE_CODE_SESSION_ID = 'test'
  const folder = join(home, '.claude/projects/work')
  mkdirSync(folder, { recursive: true })
  const file = join(folder, 'test.jsonl')
  const write = (m, n) =>
    writeFileSync(
      file,
      m ? JSON.stringify({ type: 'assistant', message: { id: 'a', model: m, usage: { input_tokens: n, output_tokens: 0 } } }) : '',
    )
  write(model, tokens)
  return { file, write }
}
