#!/usr/bin/env node
import { parseArgs } from 'node:util'
import { homedir } from 'node:os'
import { join, basename, dirname } from 'node:path'
import { readFileSync } from 'node:fs'
import { randomUUID } from 'node:crypto'
import { budgetOwner, current, detectPlan, runs, transcripts } from './usage.mjs'
import { planModels, planRates } from './plans.mjs'
import { bundledModels, catalog, inCurrentFormat, parsePrices, reprice } from './prices.mjs'
import { aliases, amount, newestOf, providerOf } from './models.mjs'
import { aliasVersions, estimates, evaluate, summarize, weeklyFor } from './budget.mjs'
import { breakdown, displayTree, sourceBaseline } from './breakdown.mjs'
import { ledger } from './ledger.mjs'
import { execute, receipt } from './run.mjs'

const help = `allowance status [--tree] [--total] [--session provider:id | --runs DIR] [--usd N] [--price MODEL=...]
allowance budget [P% | --claude P% --codex P% --gemini P%] [--usd N] [--batch DIR] [--estimate MODEL=USD ...] [--price MODEL=...]
allowance start P% (each detected or calibrated Claude or Codex provider)
allowance start [--default-estimate MODEL=USD ...] [--price MODEL=...] --claude P% | --codex P% | --gemini P% | --usd N (combine limits as needed)
allowance extend --claude P% | --codex P% | --gemini P% | --usd N | --price MODEL=FIELD:N[,FIELD:N...] | --weekly MODEL=USD
allowance run --estimate MODEL=USD -- python3 scripts/run_skill_case.py ...
allowance settle --attempt ID --actual MODEL=USD
allowance stop | history
--price gives USD per million tokens. FIELD is input, cache_read, output, cache_write or cache_write_long, or one of
         these with the prefix above_ for requests over the long-context threshold. threshold:N gives that threshold
         in tokens. Each takes precedence over the catalog, and what you leave out comes from the catalog. A model the
         catalog does not list needs input, cache_read and output, and threshold if long requests cost more.
extend raises a limit the budget has, and adds a price or a weekly USD equivalent the budget lacks.
Options: --claude-plan NAME, --codex-plan NAME, --gemini-plan NAME, --weekly MODEL=USD (repeatable),
         --claude-weekly-usd N, --codex-weekly-usd N, --gemini-weekly-usd N,
         --session t3:ID|claude:ID|codex:ID|antigravity:ID|task:NAME, --offline, --json
A Google AI plan is not detected: give --gemini-plan or --gemini-weekly-usd with --gemini.`

const folder = process.env.ALLOWANCE_HOME || join(homedir(), '.local/state/allowance')
const money = (n) => (n == null ? 'unknown' : '$' + n.toFixed(4))
const percentage = (n) => (n == null ? 'unknown' : n.toFixed(4) + '%')
// Whether the amounts of a limit, `usd` or a provider, contain the estimate of a pending run.
const reservedIn = (key, pending = []) => pending.some((r) => key === 'usd' || r.provider === key)

function display(result, json) {
  if (json) return console.log(JSON.stringify(result))
  if (Object.hasOwn(result, 'tree')) return displayTree(result, money, percentage)
  if (result.scope) console.log(result.scope, result.started ? 'since ' + result.started : 'full session')
  for (const provider of result.skipped_providers ?? [])
    console.log(provider, 'excluded: no plan or calibration')
  for (const [provider, id] of Object.entries(result.detected_plans ?? {}))
    console.log(provider, 'detected plan:', id)
  for (const r of result.models)
    console.log(
      r.provider,
      r.model,
      money(r.usd),
      r.tokens ?? 'unknown',
      'tokens',
      ...(r.reserved_usd ? ['including ' + money(r.reserved_usd) + ' reserved'] : []),
      ...(r.attempts ? [r.attempts, 'runs'] : []),
    )
  console.log('Known API equivalent:', money(result.known_usd))
  if (result.pending?.length) console.log('Including reservations:', money(result.committed_usd))
  for (const r of result.models)
    if (r.lower_bound) console.log(r.model, 'lower bound: usage of its subagents is not included')
  for (const n of result.not_counted ?? []) console.log('Not counted:', n)
  for (const w of result.incomplete ?? []) console.log('Incomplete spend:', w)
  for (const r of [...result.models, ...result.batch.models]) if (r.basis) console.log(r.model, r.basis)
  let batchCost = money(result.batch.known_usd)
  if (result.batch.models.some((m) => m.usd == null))
    batchCost = result.batch.known_usd ? 'incomplete, known cost ' + batchCost : 'unknown'
  for (const [key, l] of Object.entries(result.limits)) {
    const fmt = key === 'usd' ? money : percentage
    console.log(
      key,
      fmt(l.spent),
      'used',
      ...(l.cap == null ? [] : ['of', fmt(l.cap), 'remaining', fmt(l.remaining)]),
      ...(reservedIn(key, result.pending) ? ['(including reservations)'] : []),
    )
    if (l.planned != null && result.batch.models.length && l.cap != null)
      console.log('  planned', key === 'usd' ? batchCost : fmt(l.planned), 'after batch', fmt(l.after))
  }
  if (Object.keys(result.priors ?? {}).length) {
    console.log(
      'Priors estimates, shared quota only:',
      [...new Set(Object.values(result.priors).map((s) => s.plan))].join(', '),
    )
    for (const [model, source] of Object.entries(result.priors))
      if (source.confidence === 'preliminary' || source.confidence === 'low')
        console.log(
          model + ':',
          source.confidence === 'low' ? 'low-confidence estimate' : 'preliminary estimate',
          ...(source.date ? ['from data of ' + source.date] : []),
        )
  }
  for (const [p, choices] of Object.entries(result.alternatives)) {
    // A dollar limit bounds the remainder of every provider.
    const reserved = reservedIn(p, result.pending) || (result.limits.usd && reservedIn('usd', result.pending))
    console.log(
      p,
      reserved ? 'shared remainder after reservations:' : 'shared remainder:',
      Object.entries(choices)
        .map(([m, n]) => m + ' ' + money(n))
        .join(' OR '),
    )
  }
  for (const model of result.missing_weekly ?? [])
    console.log(
      `No weekly USD equivalent for ${model}. More of its usage makes the percentage unknown until you run extend --weekly ${model}=USD.`,
    )
  for (const a of result.pending ?? []) console.log('Reserved', a.id, a.model, money(a.usd))
  if (result.batch.models.length) console.log('Batch', batchCost)
  if (result.full_repeats != null) console.log('Complete batches affordable:', result.full_repeats)
  if (result.fits != null) console.log(result.fits ? 'Within budget' : 'OVER BUDGET')
  for (const w of result.warnings) console.error('Warning:', w)
}

function limits(args) {
  const caps = {}
  if (args.usd != null) caps.usd = amount(args.usd)
  for (const p of ['claude', 'codex', 'gemini']) {
    if (args[p] == null) continue
    if (!args[p].endsWith('%')) throw Error('Expected ' + p + ' percentage, e.g. 1%')
    caps[p] = amount(args[p].slice(0, -1))
  }
  return caps
}

function calibration(args) {
  const path = join(folder, 'weekly.json')
  let weekly = {}
  try {
    weekly = calibrated(JSON.parse(readFileSync(path)))
  } catch (e) {
    if (e.code !== 'ENOENT') throw Error(path + ': ' + e.message)
  }
  for (const p of ['claude', 'codex', 'gemini']) {
    if (args[p + '-weekly-usd'] != null) weekly[p] = args[p + '-weekly-usd']
  }
  for (const { model, usd } of estimates(args.weekly)) weekly[model] = usd
  return calibrated(weekly)
}

function calibrated(weekly) {
  return Object.fromEntries(
    Object.entries(weekly).map(([key, usd]) => {
      providerOf(key)
      return [key, amount(usd)]
    }),
  )
}

// The estimate for a launch without --estimate, and where it comes from. A run recorded under an alias keeps the alias
// or the ID it resolved to, so an alias without runs of its own takes the runs of the newest version recorded.
function caseEstimate(dir, model, task) {
  const provider = providerOf(model)
  const cases = dirname(dir)
  const roots = basename(cases) === 'cases' ? [dir, cases] : [dir]
  for (const root of roots) {
    const costs = []
    const rows = runs(root, new Set(), { completeOnly: true }).filter((r) => r.provider === provider)
    const recorded = rows.some((r) => r.model === model) ? model : newestOf(model, rows.map((r) => r.model))
    for (const row of rows) {
      if (row.model !== recorded) continue
      const cost = summarize([row], task.rates, new Set()).known_usd
      if (cost > 0) costs.push(cost)
    }
    if (costs.length)
      return {
        usd: costs.sort((a, b) => a - b)[Math.ceil(costs.length * 0.75) - 1],
        origin: `the 75th percentile of the ${recorded} costs under ${root}`,
      }
  }
  const fallback = task.defaults?.[model]
  if (!fallback)
    throw Error(
      `No cost history for ${model} under ${roots.at(-1)}, and the budget has no --default-estimate for it. Pass --allowance-usd N to run_skill_case.py, with N from a comparable run.`,
    )
  return { usd: fallback, origin: '--default-estimate of the budget' }
}

const settleCommand = (scope, id, model) =>
  `node ${process.argv[1]} settle --session ${scope} --attempt ${id} --actual ${model}=USD`

// The weekly equivalents in `names` whose model neither `known`, the bundled data nor the catalog has.
// `readCatalog` is called only when the other names leave a model unknown.
async function unknownModels(names, known, readCatalog) {
  if (!names.length) return []
  const listed = new Set([...aliases, 'claude', 'codex', 'gemini', ...bundledModels(), ...planModels(folder), ...known])
  const left = names.filter((name) => !listed.has(name))
  if (!left.length) return []
  const rates = await readCatalog(left)
  return left.filter((name) => !Object.hasOwn(rates, name))
}

// Adds the weekly equivalents an active budget lacks. The baseline was priced at start, so a value the budget already
// uses cannot change.
function addWeekly(task, given) {
  const versions = task.versions ?? aliasVersions(task.weekly)
  const added = {}
  for (const { model, provider, usd } of given) {
    const pinned = weeklyFor(model, provider, task.weekly, versions) ?? added[model]
    if (pinned && pinned !== usd)
      throw Error(
        `Weekly USD equivalents are pinned at start, and ${model} has ${pinned}. extend --weekly adds one only for a model that has none.`,
      )
    added[model] = usd
  }
  Object.assign(task.weekly, added)
  task.versions = aliasVersions(task.weekly, versions)
}

function raise(caps, by) {
  const named = (key, n) => (key === 'usd' ? '$' + n : key + ' ' + n + '%')
  for (const [key, n] of Object.entries(by)) {
    if (caps[key] == null)
      throw Error(
        `This budget has no --${key} limit to extend. Its limits: ${Object.entries(caps)
          .map(([k, cap]) => named(k, cap))
          .join(', ')}`,
      )
    caps[key] += n
  }
}

function overrun(limits, { model, usd }, origin, pending) {
  const over = Object.entries(limits)
    .filter(([, l]) => l.after < -1e-10)
    .map(([key, l]) => {
      const fmt = key === 'usd' ? money : percentage
      return `${key} has ${fmt(l.remaining)} left of ${fmt(l.cap)}${reservedIn(key, pending) ? ' after reservations' : ''} and the estimate takes ${fmt(l.planned)}`
    })
  return `Not launched: the ${money(usd)} estimate for ${model} (${origin}) does not fit the budget: ${over.join('; ')}. Report this to the user, and raise a limit with extend only at their request.`
}

function reconcile(store, scope, id, read) {
  store.edit(scope, (task) => {
    const reservation = task?.pending.find((r) => r.id === id)
    if (!reservation) throw Error('Reservation changed')
    const rows = read(reservation.model)
    const gaps = new Set()
    const actual = summarize(rows, task.rates, gaps)
    if (gaps.size || rows.some((r) => r.provider !== reservation.provider || r.model !== reservation.model))
      throw Error([...gaps].join(', ') || 'Receipt does not match reservation')
    task.pending = task.pending.filter((r) => r.id !== id)
    if (rows.length) task.receipts.push({ ...actual.models[0], attempts: 1 })
    return task
  })
}

async function main() {
  const [command, ...rest] = process.argv.slice(2)
  if (!command || ['--help', 'help', '-h'].includes(command)) return console.log(help)
  if (
    ![
      'status',
      'budget',
      'start',
      'extend',
      'stop',
      'history',
      'run',
      'reserve',
      'settle',
    ].includes(command)
  )
    throw Error(help)
  const split = rest.indexOf('--')
  const cmd = split < 0 ? [] : rest.splice(split).slice(1)
  const string = { type: 'string' },
    flag = { type: 'boolean' },
    list = { ...string, multiple: true }
  const { values: a, positionals } = parseArgs({
    allowPositionals: true,
    args: rest,
    options: {
      session: string,
      runs: string,
      batch: string,
      price: list,
      estimate: list,
      weekly: list,
      usd: string,
      claude: string,
      codex: string,
      gemini: string,
      'gemini-plan': string,
      'gemini-weekly-usd': string,
      'claude-plan': string,
      'codex-plan': string,
      'claude-weekly-usd': string,
      'codex-weekly-usd': string,
      json: flag,
      total: flag,
      tree: flag,
      offline: flag,
      attempt: string,
      receipt: flag,
      model: string,
      'case-dir': string,
      'default-estimate': list,
      actual: string,
    },
  })
  const shared = positionals[0]
  if (positionals.length) {
    if (
      positionals.length !== 1 ||
      !['start', 'budget'].includes(command) ||
      a.claude != null ||
      a.codex != null ||
      !shared.endsWith('%')
    )
      throw Error('Use one percentage with start or budget, or specify provider limits separately')
    a.claude = a.codex = shared
  }
  const selected = {}
  for (const provider of ['claude', 'codex', 'gemini'])
    if (a[provider + '-plan'] != null) selected[provider] = a[provider + '-plan']
  const usePlans = Object.keys(selected).length > 0
  const caps = limits(a)
  const hasCaps = Object.keys(caps).length > 0
  if (['start', 'extend'].includes(command) && !hasCaps && !(command === 'extend' && (a.price || a.weekly)))
    throw Error('Supply a budget')
  if (a.price && !['start', 'extend', 'status', 'budget'].includes(command))
    throw Error('Use --price with start, extend, status or budget')
  if (a.runs && (a.session || command !== 'status')) throw Error('Use --runs alone with status')
  if (command !== 'run' && cmd.length) throw Error('Only run accepts a command')
  if (command === 'run') {
    if (!cmd.length || a.estimate?.length !== 1 || a.batch || hasCaps)
      throw Error('run requires one --estimate and a command')
    const cli = basename(cmd[0])
    const [estimate] = estimates(a.estimate)
    const index = cmd.findIndex((c) => c === '--model' || c === '-m')
    if (
      ['claude', 'codex'].includes(cli) &&
      (cli !== estimate.provider || index < 0 || cmd[index + 1] !== estimate.model)
    ) {
      throw Error('Specify --model matching the estimate')
    }
    if (
      (cli === 'codex' && (cmd[1] !== 'exec' || !cmd.includes('--json'))) ||
      (cli === 'claude' &&
        (!cmd.includes('-p') ||
          cmd.indexOf('--output-format') < 0 ||
          cmd[cmd.indexOf('--output-format') + 1] !== 'json')) ||
      (!['claude', 'codex'].includes(cli) && !cmd.some((c) => basename(c) === 'run_skill_case.py'))
    ) {
      throw Error('Use codex exec --json, claude -p --output-format json or run_skill_case.py')
    }
  }
  if (a.receipt && command !== 'settle') throw Error('Use --receipt with settle')
  if (a.session && command === 'budget' && hasCaps)
    throw Error('Use an active session or standalone limits, not both')
  if (a['default-estimate'] && command !== 'start') throw Error('Use --default-estimate with start')
  if (command === 'reserve' && (!a.model || !a['case-dir'] || hasCaps || a.batch))
    throw Error('Expected --model and --case-dir')
  if ((a.batch || a.estimate) && !['budget', 'run', 'reserve'].includes(command))
    throw Error('Use budget for estimates')
  if (a.tree && (command !== 'status' || a.runs || hasCaps))
    throw Error('Use status --tree for session costs')
  if (a.total && (command !== 'status' || a.runs || hasCaps || a.session?.startsWith('task:')))
    throw Error('Use status --total with a transcript session')
  const standalone = a.runs || (command === 'budget' && hasCaps)
  let scope = standalone ? null : (a.session ?? current())
  if (scope?.startsWith('task:') && !scope.slice(5)) throw Error('Name the task')
  const store = a.total || !scope ? null : ledger(folder, command === 'start')
  if (store && ['status', 'budget', 'run', 'reserve'].includes(command))
    scope = budgetOwner(scope, store.activeScopes())
  // The attempt ID names its budget, so a settlement works while the T3 database cannot be read.
  if (command === 'settle' && store && !store.get(scope)) scope = store.scopeOf(a.attempt) ?? scope
  const active = store?.get(scope)
  if (a.price && active && command !== 'extend')
    throw Error('Active budget uses pinned rates. Use extend --price.')
  if (command === 'reserve' && !active) {
    if (scope.startsWith('t3:')) return console.log('null')
    throw Error('No active budget')
  }
  if (command === 'settle' && a.receipt) {
    const data = JSON.parse(readFileSync(0, 'utf8'))
    return reconcile(store, scope, a.attempt, (model) => receipt(data, model))
  }
  if (command === 'history') {
    const history = store?.history(scope) ?? []
    if (a.json) console.log(JSON.stringify(history))
    else for (const result of history) display(result, false)
    return
  }
  if (!active && !standalone && !['start', 'status'].includes(command))
    throw Error('No active budget')
  if (command === 'start' && active) throw Error('Budget already active')
  if (
    active &&
    ((hasCaps && command !== 'extend') ||
      usePlans ||
      (a.weekly && command !== 'extend') ||
      a['claude-weekly-usd'] ||
      a['codex-weekly-usd'] ||
      a['gemini-weekly-usd'])
  ) {
    throw Error('Active budget uses pinned rates and caps. Use extend to increase limits.')
  }
  const warnings = new Set()
  const plans = new Map()
  const labels = a.tree ? new Map() : undefined
  const admitting = command === 'reserve' || command === 'run'
  // A budget is stopped, or a run settled by hand, even when the session's transcripts cannot be read. The report then
  // lists what is missing and gives neither a verdict nor a remainder.
  const finishing = command === 'stop' || command === 'settle'
  const incomplete = []
  if (active && !inCurrentFormat(active.rates)) {
    const saved = 'The budget holds prices that another version of allowance saved'
    if (!finishing) throw Error(saved + '. Stop it and start a new one.')
    incomplete.push(saved + ', which may have priced long requests too low')
  }
  const notCounted = new Set()
  const readTranscript = () => {
    if (!scope || scope.startsWith('task:')) return []
    try {
      return transcripts(scope, warnings, notCounted, plans, labels)
    } catch (e) {
      if (!finishing) throw e
      incomplete.push('Transcripts unreadable: ' + e.message)
      return []
    }
  }
  // The transcripts are read before the ledger's write lock is taken: the read grows with the session tree, and a
  // parallel launch waits for the lock for only five seconds. The runs that other launches reserve and settle meanwhile
  // are outside the tracked transcripts, so the reservations and receipts read under the lock complete these rows.
  const rows = a.runs ? runs(a.runs, warnings) : readTranscript()
  if (!rows.length && !warnings.size && (a.runs || (!active && command !== 'start' && !standalone)))
    throw Error('No usage recorded')
  const plan = estimates(a.estimate)
  let origin = 'the amount given'
  if (command === 'reserve') {
    if (!plan.length) {
      const estimate = caseEstimate(a['case-dir'], a.model, active)
      origin = estimate.origin
      plan.push({ model: a.model, provider: providerOf(a.model), usd: estimate.usd, tokens: null })
    }
    if (plan.length !== 1 || plan[0].model !== a.model) throw Error('Estimate must match the requested model')
  }
  if (a.batch) {
    const past = runs(a.batch, warnings)
    if (!past.length) throw Error('No run metrics in ' + a.batch)
    plan.push(...past)
  }
  const manual = active?.weekly ?? calibration(a)
  const detected = { ...active?.detected }
  const skipped = active?.skipped ?? []
  if (!active || a.tree) {
    for (const provider of ['claude', 'codex']) {
      if (active?.caps[provider] || detected[provider]) continue
      const reportUsage =
        a.tree &&
        rows.concat(active?.receipts ?? [], active?.pending ?? []).some((r) => r.provider === provider)
      if ((!caps[provider] && !reportUsage) || selected[provider] != null || manual[provider]) continue
      const id = detectPlan(provider, scope, plans)
      if (id) detected[provider] = selected[provider] = id
      else if (shared && !Object.keys(manual).some((model) => providerOf(model) === provider)) {
        delete caps[provider]
        skipped.push(provider)
      }
    }
    if (skipped.length === 2)
      throw Error('No subscription detected. Supply --claude-plan, --codex-plan or a weekly USD calibration.')
  }
  const supplied = parsePrices(a.price)
  const readCatalog = (models) => catalog(folder, a.offline || process.env.ALLOWANCE_OFFLINE === '1', models)
  const listed = active
    ? // An active budget reads the catalog only for a model it has no prices for.
      Object.keys(supplied).some((model) => !Object.hasOwn(active.rates, model))
      ? await readCatalog(Object.keys(supplied))
      : {}
    : rows.concat(plan).some((r) => r.parts) || a.price || command === 'start'
      ? await readCatalog(rows.concat(plan).map((r) => r.model).concat(Object.keys(supplied)))
      : {}
  const rates = active?.rates ?? reprice(listed, supplied)
  const givenWeekly = estimates(a.weekly)
  const givenNames = active ? givenWeekly.map((r) => r.model) : Object.keys(manual)
  const unknown = await unknownModels(
    givenNames,
    [
      ...Object.keys(rates),
      ...Object.keys(supplied),
      ...Object.keys(active?.defaults ?? {}),
      ...rows.concat(plan, estimates(a['default-estimate']), active?.receipts ?? [], active?.pending ?? []).map((r) => r.model),
    ],
    readCatalog,
  )
  if (unknown.length)
    console.error(
      `Warning: weekly USD equivalent for ${unknown.join(', ')}: neither the prices, the plan data nor the session has this model. Check the ID: a misspelled one does not apply to the model you meant, and an alias such as opus can take it as the newest version.`,
    )
  const { weekly, sources: extraSources } = Object.keys(selected).length
    ? await planRates(folder, a.offline || process.env.ALLOWANCE_OFFLINE === '1', selected, manual)
    : { weekly: manual, sources: {} }
  const sources = { ...active?.sources, ...extraSources }
  const pending = randomUUID()
  const processTask = (task) => {
    if (active?.id !== task?.id) throw Error('Budget changed. Retry.')
    if (command === 'start') {
      budgetOwner(scope, store.activeScopes(), true)
      const defaults = Object.fromEntries(estimates(a['default-estimate']).map((r) => [r.model, r.usd]))
      const baseline = summarize(rows, rates, warnings).models
      task = {
        caps,
        weekly,
        versions: aliasVersions(weekly),
        sources,
        detected,
        skipped,
        rates,
        baseline,
        bySource: sourceBaseline(rows, rates, new Set()),
        defaults,
        receipts: [],
        pending: [],
        started: new Date().toISOString(),
      }
    }
    if (command === 'extend') {
      raise(task.caps, caps)
      task.rates = reprice(task.rates, supplied, { pinned: true, listed })
      addWeekly(task, givenWeekly)
    }
    if (command === 'settle') {
      if (!task.pending.some((r) => r.id === a.attempt) || !a.actual)
        throw Error('Supply a pending ID and --actual MODEL=USD')
      const [model, value] = a.actual.split('=')
      if (a.actual.split('=').length !== 2) throw Error('Expected MODEL=USD')
      const attempt = task.pending.find((r) => r.id === a.attempt)
      if (model !== attempt.model)
        throw Error(
          `Attempt ${a.attempt} reserved ${attempt.model}, not ${model}. Settle it under the reserved name: ${settleCommand(scope, a.attempt, attempt.model)}`,
        )
      const usd = value.trim() && Number(value) === 0 ? 0 : amount(value)
      task.pending = task.pending.filter((r) => r.id !== a.attempt)
      task.receipts.push({ model, provider: attempt.provider, usd, tokens: usd === 0 ? 0 : null })
    }
    if (command === 'stop' && task.pending.length)
      throw Error(
        ['Budget not stopped: check what each pending run cost, and settle it with its command:']
          .concat(task.pending.map((r) => `${settleCommand(scope, r.id, r.model)}  # reserved ${money(r.usd)}`))
          .join('\n'),
      )
    const usedRates = task?.rates ?? rates
    const usedWeekly = task?.weekly ?? weekly
    const versions = task?.versions ?? aliasVersions(usedWeekly)
    const reserved = task?.pending ?? []
    const spent = summarize(
      rows.concat((task?.receipts ?? []).map((r) => ({ ...r, receipt: true })), reserved.map((r) => ({ ...r, receipt: true, reserved: true }))),
      usedRates,
      warnings,
      task?.baseline,
    )
    for (const reason of incomplete) warnings.add(reason)
    const planned = summarize(plan, usedRates, warnings)
    const result = evaluate(spent, planned, task?.caps ?? caps, usedWeekly, versions, warnings)
    if (finishing && warnings.size) {
      result.incomplete = result.warnings
      result.warnings = []
      console.error(
        command === 'stop'
          ? 'Budget stopped. Its total is incomplete.'
          : `Attempt ${a.attempt} settled. The total of the budget is incomplete.`,
      )
    }
    if (scope) result.scope = scope
    result.detected_plans = detected
    result.skipped_providers = skipped
    if (a.tree) {
      result.tree =
        breakdown(
          scope,
          rows.concat(
            task?.receipts ?? [],
            reserved.map((r) => ({ ...r, source: 'pending' })),
          ),
          labels,
          usedRates,
          task?.bySource,
          spent.known_usd,
        )
    }
    result.priors = sources
    result.pending = [...reserved]
    if (notCounted.size) result.not_counted = [...notCounted]
    // known_usd is recorded spend only; the estimates of pending reservations are counted in committed_usd.
    result.committed_usd = result.known_usd
    result.known_usd = Math.max(0, result.known_usd - reserved.reduce((sum, r) => sum + r.usd, 0))
    if (task) result.started = task.started
    if (command === 'start') {
      // The baseline counts as zero, so `evaluate` accepts a model whose later usage it could not turn into a percentage.
      const missing = task.baseline
        .filter((m) => caps[m.provider] && m.usd !== 0 && !weeklyFor(m.model, m.provider, weekly, versions))
        .map((m) => m.model)
      if (missing.length) result.missing_weekly = missing
    }
    if (admitting && result.fits) {
      task.pending.push({ ...plan[0], id: pending })
      return task
    }
    const refused = warnings.size > 0 && ['start', 'extend'].includes(command)
    if (refused)
      console.error(
        command === 'start'
          ? 'Budget not started: usage of the session or the calibration is incomplete.'
          : 'Budget not extended: usage of the session or the calibration is incomplete.',
      )
    if (admitting)
      console.error(
        warnings.size
          ? `Not launched: the budget cannot be checked for ${plan[0].model}, because usage or calibration is incomplete.`
          : overrun(result.limits, plan[0], origin, reserved),
      )
    const unpriced = [...spent.models, ...planned.models].some((m) => m.usd == null && m.model !== 'unknown')
    if (unpriced && (refused || admitting))
      console.error('A model without a price makes the session total incomplete. Give every price the warning names for a model in one option, in USD per million tokens, with start --price or, on an active budget, extend --price: MODEL=input:N,cache_read:N,output:N, for example. Or start the budget with --session task:NAME, which counts only its own launches; a Claude model it launches needs no price, a Codex model does.')
    if (command === 'stop') task.report = { ...result, stopped: new Date().toISOString() }
    if (command === 'start' && refused && !a.json) for (const w of result.warnings) console.error('Warning:', w)
    else display(result, a.json)
    if (warnings.size) process.exitCode = 1
    else if (result.fits === false) process.exitCode = 3
    if (admitting || refused) return
    return task
  }
  if (['start', 'extend', 'stop', 'run', 'reserve', 'settle'].includes(command))
    store.edit(scope, processTask)
  else processTask(active)
  if (command === 'reserve' && !process.exitCode)
    console.log(JSON.stringify({ scope, attempt: pending, usd: plan[0].usd }))
  if (command === 'run' && !process.exitCode) {
    try {
      const receipts = execute(cmd, plan[0].model, scope, pending)
      reconcile(store, scope, pending, () => receipts)
    } catch (e) {
      throw Error(
        `${e.message}. Reservation ${pending} stays pending. Check what the run cost, then run: ${settleCommand(scope, pending, plan[0].model)}`,
      )
    }
  }
}
main().catch((e) => {
  console.error('allowance:', e.message)
  process.exitCode = 2
})
