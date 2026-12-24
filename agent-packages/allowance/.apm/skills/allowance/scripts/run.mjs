import { spawnSync } from 'node:child_process'
import { openSync, closeSync, mkdtempSync, readFileSync, rmSync } from 'node:fs'
import { basename, join } from 'node:path'
import { tmpdir } from 'node:os'
import { usage } from './usage.mjs'

export function receipt(data, model) {
  if (data.unknown) throw Error('Usage unknown. Check status and settle manually.')
  if (data.not_started === true) return []
  if (data.provider === 'claude') {
    if (!Number.isFinite(data.usd) || data.usd < 0) throw Error('Invalid Claude receipt')
    return [{ provider: 'claude', model: data.model || model, usd: data.usd, tokens: data.tokens ?? null }]
  }
  if (!data.turns?.length || !data.turns.some((u) => u.input_tokens || u.output_tokens)) {
    throw Error('No Codex usage')
  }
  // Usage of the main session alone is a lower bound of what the run cost.
  return data.turns.map((u) => ({ ...usage(data.model || model, u), aggregate: true, lower_bound: !!data.main_only }))
}

export function execute(cmd, model, scope, attempt) {
  const dir = mkdtempSync(join(tmpdir(), 'allowance-'))
  const file = join(dir, 'receipt.json')
  const cli = basename(cmd[0])
  const direct = ['claude', 'codex'].includes(cli)
  const env = { ...process.env }
  if (!direct) {
    env.ALLOWANCE_RECEIPT = file
    env.ALLOWANCE_ATTEMPT = attempt
    // The reservation covers one launch. A second one needs its own from the same budget.
    env.ALLOWANCE_SESSION = scope
  }
  try {
    const capture = join(dir, 'stdout')
    const fd = direct ? openSync(capture, 'wx', 0o600) : 'inherit'
    let child
    try {
      child = spawnSync(cmd[0], cmd.slice(1), { stdio: ['inherit', fd, 'inherit'], env })
    } finally {
      if (direct) closeSync(fd)
    }
    if (child.error) {
      // The command did not start, so nothing was spent and the reservation is released.
      console.error(`Cannot start ${cmd[0]}: ${child.error.message}`)
      process.exitCode = 2
      return receipt({ not_started: true }, model)
    }
    const output = direct ? readFileSync(capture) : null
    if (direct) process.stdout.write(output)
    process.exitCode = child.status ?? 1
    let data
    if (cli === 'claude') {
      const { total_cost_usd, usage: u } = JSON.parse(output)
      const counts = [u?.input_tokens, u?.output_tokens, u?.cache_read_input_tokens, u?.cache_creation_input_tokens]
      const tokens = counts.every(Number.isSafeInteger) ? counts.reduce((sum, n) => sum + n) : null
      data = { provider: 'claude', usd: total_cost_usd, tokens }
    } else if (cli === 'codex') {
      const events = output
        .toString()
        .trim()
        .split('\n')
        .map((line) => JSON.parse(line))
      if (
        events.some(
          (e) =>
            e.type === 'item.completed' &&
            e.item?.type === 'error' &&
            e.item.message?.startsWith('model rerouted:'),
        )
      )
        throw Error('Codex changed the requested model')
      data = {
        provider: 'codex',
        // The events cover the main thread and not the subagents it launched.
        main_only: true,
        turns: events.filter((e) => e.type === 'turn.completed').map((e) => e.usage),
      }
    } else {
      // The runner creates the receipt empty before the launch, and fills it after the session.
      const text = readFileSync(file, 'utf8')
      if (!text) throw Error('The runner ended without recording what the launch cost')
      data = JSON.parse(text)
    }
    return receipt(data, model)
  } finally {
    rmSync(dir, { recursive: true, force: true })
  }
}
