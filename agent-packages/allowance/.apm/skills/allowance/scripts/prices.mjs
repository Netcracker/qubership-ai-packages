import { readFileSync, writeFileSync, renameSync, mkdirSync } from 'node:fs'
import { join } from 'node:path'
import { randomUUID } from 'node:crypto'

const bundled = JSON.parse(readFileSync(new URL('./prices.json', import.meta.url)))
const valid = (n) => Number.isFinite(n) && n > 0
const fields = (c) => [c.input, c.cache_read, c.output, c.cache_write ?? null]

// USD per million: fresh input, cache read, output, short write, long write,
// then optional context threshold and the prices above it, where a missing long write is unknown.
export function normalize(document) {
  const rates = {}
  for (const { models } of [document.anthropic, document.openai, document.google ?? { models: {} }]) {
    for (const [name, { cost }] of Object.entries(models)) {
      if (!/^(claude-|gpt-|gemini-)/.test(name) || !cost || !fields(cost).slice(0, 3).every(valid)) continue
      const prices = [...fields(cost), bundled[name]?.[4] ?? null]
      const tier = cost.tiers?.find((t) => t.tier.type === 'context')
      if (tier) prices.push(tier.tier.size, ...fields(tier))
      if (prices.every((v) => v === null || valid(v))) rates[name] = prices
    }
  }
  if (!rates['gpt-6.3-astra'] || !rates['claude-sonnet-5-5']) throw Error('incomplete catalog')
  return rates
}

export async function catalog(folder, offline, models, request = fetch) {
  const path = join(folder, 'prices.json')
  let cache
  try {
    const data = JSON.parse(readFileSync(path))
    if (
      valid(data.time) &&
      Object.values(data.rates).every(
        (r) => Array.isArray(r) && [5, 10].includes(r.length) && r.every((n) => n === null || valid(n)),
      )
    )
      cache = data
  } catch (e) {
    if (e.code !== 'ENOENT') console.error('Ignoring unreadable price cache:', e.message)
  }
  const age = Date.now() - (cache?.time ?? 0)
  const missing = models.some((m) => !cache?.rates[m] && !bundled[m])
  if (!offline && (age >= 86400000 || (missing && age >= 60000))) {
    try {
      const response = await request('https://models.dev/api.json', { signal: AbortSignal.timeout(5000) })
      if (!response.ok) throw Error('HTTP ' + response.status)
      const rates = normalize(await response.json())
      cache = { time: Date.now(), rates: { ...cache?.rates, ...rates } }
      mkdirSync(folder, { recursive: true, mode: 0o700 })
      const tmp = path + '.' + randomUUID()
      writeFileSync(tmp, JSON.stringify(cache), { mode: 0o600 })
      renameSync(tmp, path)
    } catch (e) {
      console.error('Using local prices. Refresh failed:', e.message)
    }
  }
  return { ...bundled, ...cache?.rates }
}

export function price(rates, model, tokens, aggregate = false) {
  if (!Object.hasOwn(rates, model)) return null
  const r = rates[model]
  const long = !aggregate && tokens[0] + tokens[1] + tokens[3] + tokens[4] > r[5]
  const prices = long ? [...r.slice(6, 10), r[10] ?? null] : r
  if (tokens.some((n, i) => n && !valid(prices[i]))) return null
  return tokens.reduce((s, n, i) => s + n * prices[i], 0) / 1e6
}
