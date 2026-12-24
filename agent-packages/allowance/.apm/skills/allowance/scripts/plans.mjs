import { readFileSync, mkdirSync, writeFileSync, renameSync } from 'node:fs'
import { join } from 'node:path'
import { randomUUID } from 'node:crypto'

const prefixes = { claude: 'claude-', codex: 'chatgpt-', gemini: 'google-ai-' }
const names = {
  'Google AI Pro': 'google-ai-pro',
  'Google AI Ultra 5x': 'google-ai-ultra-5x',
  'Google AI Ultra 20x': 'google-ai-ultra-20x',
  'Claude Pro': 'claude-pro',
  'Claude Max 5x': 'claude-max-5x',
  'Claude Ultra': 'claude-ultra',
  'ChatGPT Plus': 'chatgpt-plus',
  'ChatGPT Pro 10x': 'chatgpt-pro-10x',
  'ChatGPT Pro 20x': 'chatgpt-pro-20x',
  'ChatGPT Pro 500': 'chatgpt-pro-500',
}
const positive = (n) => Number.isFinite(n) && n > 0

function multiple(details, plan) {
  const { mix, listPrice } = details
  if (plan.ratio != null) return 1 / plan.ratio
  if (!listPrice || !mix || !positive(plan.usdPerMtok)) return NaN
  const input = mix.input + (mix.cacheWrite ?? 0) * 1.25
  return (
    (mix.cache * listPrice.cached + input * listPrice.input + mix.output * listPrice.output) / plan.usdPerMtok
  )
}

export function extract({ snapshot }) {
  const plans = {}
  for (const row of snapshot.observations) {
    if (row.benchmarkId !== 'subscription-token-price') continue
    const d = row.details
    const model = row.variantId.split('@')[0].replace(/^(claude-.*-\d+)\.(\d+)$/, '$1-$2')
    const vendor = /^(claude|gpt|gemini)-/.exec(model)?.[1]
    if (!vendor || model === 'gpt-6.2-astra') continue
    const prefix = prefixes[vendor === 'gpt' ? 'codex' : vendor]
    const weeks = /four weeks a month|4-week monthly pool/i.test(row.note) ? 4 : 52 / 12
    for (const p of d.plans?.length ? d.plans : [d]) {
      const id = names[p.plan]
      if (!id || !positive(p.feeUsd)) continue
      if (!id.startsWith(prefix)) continue
      const usd = (p.feeUsd * multiple(d, p)) / weeks
      if (!positive(usd)) continue
      plans[id] ??= {}
      plans[id][model] = {
        usd: Math.round(usd * 100) / 100,
        date: d.dataDate,
        confidence: p.preliminary || d.preliminary ? 'preliminary' : (p.confidence ?? d.confidence),
        weeks,
      }
    }
  }
  return { date: snapshot.date, plans }
}

// Completes `data` with the entries of `baseline` it lacks, each dated by the snapshot it came from. A Claude or Codex
// model of the bundled table has to be present: a snapshot without one is broken. Other models come and go.
function validate(data, baseline, bundled) {
  if (!/^\d{4}-\d\d-\d\d$/.test(data.date) || data.date < baseline.date) throw Error('Stale Priors snapshot')
  for (const [id, entries] of Object.entries(baseline.plans)) {
    for (const model of Object.keys(entries)) {
      if (positive(data.plans[id]?.[model]?.usd)) continue
      if (!id.startsWith(prefixes.gemini) && bundled.plans[id]?.[model]) throw Error('Incomplete Priors snapshot')
      data.plans[id] ??= {}
      data.plans[id][model] = { snapshot: baseline.date, ...entries[model] }
    }
  }
  return data
}

const bundledPlans = () => JSON.parse(readFileSync(new URL('./plans.json', import.meta.url)))

// The plan data of the last refresh, or the bundled data without one.
function savedPlans(path, bundled) {
  try {
    return validate(JSON.parse(readFileSync(path)), bundled, bundled)
  } catch (e) {
    if (e.code !== 'ENOENT') console.error('Ignoring plan cache:', e.message)
    return bundled
  }
}

/** Returns the names of the models that the local plan data has a weekly equivalent for, on any plan. */
export function planModels(folder) {
  return Object.values(savedPlans(join(folder, 'plans.json'), bundledPlans()).plans).flatMap(Object.keys)
}

export async function planRates(folder, offline, selected, manual, request = fetch) {
  const bundled = bundledPlans()
  for (const [provider, id] of Object.entries(selected)) {
    const prefix = prefixes[provider]
    if (!Object.hasOwn(bundled.plans, id) || !id.startsWith(prefix)) {
      throw Error(
        'Choose a plan from ' +
          Object.keys(bundled.plans)
            .filter((k) => k.startsWith(prefix))
            .join(', '),
      )
    }
  }
  const path = join(folder, 'plans.json')
  let data = savedPlans(path, bundled)
  if (!offline && Date.now() - (data.time ?? 0) >= 86400000) {
    try {
      const response = await request('https://mypriors.com/api/snapshot', {
        signal: AbortSignal.timeout(15000),
      })
      if (!response.ok) throw Error('HTTP ' + response.status)
      data = { ...validate(extract(await response.json()), data, bundled), time: Date.now() }
      mkdirSync(folder, { recursive: true, mode: 0o700 })
      const tmp = path + '.' + randomUUID()
      writeFileSync(tmp, JSON.stringify(data), { mode: 0o600 })
      renameSync(tmp, path)
    } catch (e) {
      console.error('Using local estimates. Priors refresh failed:', e.message)
    }
  }
  const weekly = { ...manual },
    sources = {}
  for (const [provider, id] of Object.entries(selected)) {
    for (const [model, entry] of Object.entries(data.plans[id])) {
      if (manual[model] || manual[provider]) continue
      weekly[model] = entry.usd
      sources[model] = { ...entry, plan: id, snapshot: entry.snapshot ?? data.date }
    }
  }
  return { weekly, sources }
}
