import { price } from './prices.mjs'

const aliases = ['opus', 'sonnet', 'haiku', 'fable']

// The newest of the versioned IDs that a Claude alias such as `opus` can stand for, or undefined. The release date that
// ends some IDs is not a version number: claude-opus-4-20250514 is older than claude-opus-4-1.
export function newestOf(alias, ids) {
  if (!aliases.includes(alias)) return undefined
  const version = (id) => id.replace(/-\d{8}$/, '')
  return ids
    .filter((id) => id.startsWith('claude-' + alias + '-'))
    .sort((a, b) => version(a).localeCompare(version(b), 'en', { numeric: true }))
    .at(-1)
}

export function amount(value) {
  const n = Number(value)
  if (!(n > 0 && Number.isFinite(n))) throw Error('Expected a positive amount, got ' + value)
  return n
}

export function providerOf(model) {
  if (model === 'claude' || model === 'codex') return model
  if (/^(claude-|opus$|sonnet$|haiku$|fable$)/.test(model)) return 'claude'
  if (/^gemini(?:-|$)/.test(model)) return 'gemini'
  if (/^gpt-/.test(model)) return 'codex'
  throw Error('Cannot determine provider for ' + model)
}

export function estimates(values = []) {
  return values.map((pair) => {
    const [model, usd] = pair.split('=')
    if (pair.split('=').length !== 2) throw Error('Expected MODEL=USD')
    return { model, provider: providerOf(model), usd: amount(usd), tokens: null }
  })
}

const priceFields = ['input', 'cache_read', 'output', 'cache_write', 'cache_write_long']
const priceForm =
  'Expected MODEL=input:N,cache_read:N,output:N[,cache_write:N[,cache_write_long:N]] in USD per million tokens'

// User-supplied prices, in the order `price` reads: fresh input, cache read, output, five-minute cache write, one-hour
// cache write. A field left out is null; `withPrice` takes it from the price the model already has.
export function prices(values = []) {
  const rates = {}
  for (const pair of values) {
    const at = pair.indexOf('=')
    const model = pair.slice(0, at)
    if (at < 1) throw Error(priceForm)
    if (aliases.includes(model))
      throw Error(`Cannot price ${model}: --price needs the full model ID, as the transcript records it`)
    if (Object.hasOwn(rates, model)) throw Error('Price for ' + model + ' given twice')
    const given = {}
    for (const field of pair.slice(at + 1).split(',')) {
      const [key, value, ...extra] = field.split(':')
      if (!priceFields.includes(key) || extra.length || value === undefined || Object.hasOwn(given, key))
        throw Error(priceForm)
      given[key] = amount(value)
    }
    for (const key of ['input', 'cache_read', 'output']) if (!given[key]) throw Error(priceForm)
    rates[model] = priceFields.map((key) => given[key] ?? null)
  }
  return rates
}

// Puts the supplied fields over a known price. The fields left out and the long-context prices stay as they were, and
// a supplied cache-write price also fills a long-context one that is missing. A field neither side has is null, and
// usage that needs it is reported as unknown.
export function withPrice(known, given) {
  const short = given.map((n, i) => n ?? known?.[i] ?? null)
  if (known?.[5] == null) return short
  return [...short, known[5], ...given.map((n, i) => known[6 + i] ?? (i < 3 ? null : n))]
}

export function pricedAs(rate) {
  return priceFields.flatMap((key, i) => (rate[i] == null ? [] : [key + ':' + rate[i]])).join(',')
}

export function summarize(rows, rates, warnings, baseline = []) {
  const totals = new Map()
  for (const row of rows) {
    const { provider, model, parts } = row
    const key = provider + ':' + model
    const total = totals.get(key) ?? { provider, model, tokens: 0, usd: 0, read_usd: 0, read_tokens: 0 }
    if (row.attempts) total.attempts = (total.attempts ?? 0) + row.attempts
    if (row.basis) total.basis = row.basis
    if (row.lower_bound) total.lower_bound = true
    if (row.reserved) total.reserved_usd = (total.reserved_usd ?? 0) + row.usd
    if (row.aggregate) total.basis = 'standard short-context estimate from aggregate tokens'
    const usd = parts ? price(rates, model, parts, row.aggregate) : row.usd
    const tokens = parts ? parts.reduce((a, b) => a + b) : row.tokens
    if (usd === null) total.unknown = true
    else if (!Number.isFinite(usd) || usd < 0) throw Error('Invalid cost for ' + model)
    else {
      total.usd += usd
      if (!row.receipt) total.read_usd += usd
    }
    if (tokens == null || total.tokens == null) total.tokens = null
    else if (!Number.isSafeInteger(tokens) || tokens < 0) throw Error('Invalid tokens for ' + model)
    else total.tokens += tokens
    if (!row.receipt) {
      if (tokens == null || total.read_tokens == null) total.read_tokens = null
      else total.read_tokens += tokens
    }
    totals.set(key, total)
  }
  for (const { model, unknown } of totals.values()) if (unknown) warnings.add('Unknown cost for ' + model)
  // The baseline is what the transcripts held at start, so only the rows read from them are compared with it. A
  // receipt or a reservation is new spend and stays whole. Where less is left than the baseline, how much of it is new
  // is unknown, so none of it counts and the total is a lower bound.
  for (const prev of baseline) {
    const total = totals.get(prev.provider + ':' + prev.model)
    if (
      !total ||
      total.read_usd + 1e-9 < prev.usd ||
      (prev.tokens != null && total.read_tokens != null && total.read_tokens < prev.tokens)
    )
      warnings.add('History changed for ' + prev.model)
    if (!total) continue
    total.usd -= Math.min(prev.usd, total.read_usd)
    if (total.tokens != null && prev.tokens != null) total.tokens -= Math.min(prev.tokens, total.read_tokens)
  }
  for (const total of totals.values()) {
    total.usd = Math.max(0, total.usd)
    delete total.read_usd
    delete total.read_tokens
  }
  const models = [...totals.values()].sort((a, b) => a.model.localeCompare(b.model))
  const known_usd = models.reduce((sum, m) => sum + m.usd, 0)
  for (const m of models) {
    if (m.unknown) m.usd = null
    delete m.unknown
  }
  return { models, known_usd }
}

// The weekly USD equivalent that applies to a model: its own, that of the newest version for an alias, or the provider's.
export function weeklyFor(model, provider, weekly) {
  return weekly[model] ?? weekly[newestOf(model, Object.keys(weekly))] ?? weekly[provider]
}

function percent(report, provider, weekly, warnings) {
  let sum = 0
  for (const row of report.models) {
    if (row.provider !== provider || row.usd === 0) continue
    const rate = weeklyFor(row.model, provider, weekly)
    if (!rate) warnings.add('Missing weekly USD equivalent for ' + row.model)
    else sum += (row.usd * 100) / rate
  }
  return sum
}

export function evaluate(spent, planned, caps, weekly, warnings) {
  const limits = {}
  for (const m of planned.models) {
    if (!caps.usd && !caps[m.provider] && Object.keys(caps).length) {
      warnings.add('No budget for ' + m.provider)
    }
  }
  if (caps.usd) limits.usd = { cap: caps.usd, spent: spent.known_usd, planned: planned.known_usd }
  for (const p of ['claude', 'codex', 'gemini']) {
    if (!caps[p] && !weekly[p] && !Object.keys(weekly).some((m) => providerOf(m) === p)) continue
    const gaps = caps[p] ? warnings : new Set()
    limits[p] = {
      cap: caps[p] ?? null,
      spent: percent(spent, p, weekly, gaps),
      planned: percent(planned, p, weekly, gaps),
    }
    if (!caps[p] && gaps.size) delete limits[p]
  }
  const alternatives = {}
  let fits = true
  let repeats = Infinity
  for (const [key, l] of Object.entries(limits)) {
    if (l.cap == null) continue
    l.remaining = l.cap - l.spent
    l.after = l.remaining - l.planned
    if (l.planned > 0) repeats = Math.min(repeats, Math.max(0, Math.floor((l.remaining + 1e-10) / l.planned)))
    if (l.after < -1e-10) fits = false
    if (key === 'usd') continue
    const choices = {}
    for (const [model, rate] of Object.entries(weekly)) {
      if (model === key || providerOf(model) === key) {
        choices[model] = Math.max(0, Math.min((l.remaining * rate) / 100, limits.usd?.remaining ?? Infinity))
      }
    }
    if (!Object.keys(choices).length)
      warnings.add(
        'Missing weekly USD equivalent for ' +
          key +
          '. Supply --' +
          key +
          '-plan or --' +
          key +
          '-weekly-usd.',
      )
    alternatives[key] = choices
  }
  if (warnings.size) {
    for (const [key, l] of Object.entries(limits)) {
      l.remaining = l.after = null
      if (key !== 'usd') l.spent = l.planned = null
    }
  }
  return {
    ...spent,
    batch: planned,
    full_repeats: warnings.size || !Number.isSafeInteger(repeats) ? null : fits ? repeats : 0,
    limits,
    alternatives: warnings.size ? {} : alternatives,
    fits: warnings.size || !Object.keys(caps).length ? null : fits,
    remaining_usd: limits.usd?.remaining ?? null,
    weekly_percent: Object.fromEntries(
      Object.entries(limits)
        .filter(([k]) => k !== 'usd')
        .map(([k, l]) => [k, l.spent]),
    ),
    warnings: [...warnings],
  }
}
