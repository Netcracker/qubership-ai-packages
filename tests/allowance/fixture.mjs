import assert from 'node:assert/strict'
import { mkdtempSync, rmSync } from 'node:fs'
import { spawnSync } from 'node:child_process'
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
  const env = { HOME: home, ALLOWANCE_HOME: home, ALLOWANCE_OFFLINE: '1', PATH: process.env.PATH }
  function invoke(exit, ...args) {
    const r = spawnSync(process.execPath, [cliPath, args[0], '--json', ...args.slice(1)], {
      env,
      encoding: 'utf8',
    })
    assert.equal(r.status, exit, r.stderr + r.stdout)
    return r.stdout && JSON.parse(r.stdout)
  }
  return { home, env, invoke }
}
