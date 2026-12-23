import { readFileSync, writeFileSync, renameSync, mkdirSync } from 'node:fs'
import { join } from 'node:path'
import { randomUUID } from 'node:crypto'
import { aliases, amount } from './models.mjs'

const bundled = JSON.parse(readFileSync(new URL('./prices.json', import.meta.url)))
const valid = (n) => Number.isFinite(n) && n > 0

// The kinds of tokens a request is charged for, in the order in which a usage row counts them.
const kinds = ['input', 'cache_read', 'output', 'cache_write', 'cache_write_long']
const required = ['input', 'cache_read', 'output']
const above = (kind) => 'above_' + kind
const fields = [...kinds, ...kinds.map(above)]
const form = `Expected MODEL=FIELD:N[,FIELD:N...] in USD per million tokens, where FIELD is one of ${fields.join(', ')}`

// A price card holds the USD per million tokens of one model under the names of `fields`. `threshold` is the size in
// input and cache tokens above which a request pays the `above_` prices. A price that is not known is left out.
const isCard = (card) =>
  Object.entries(card).every(([key, n]) => (fields.includes(key) || key === 'threshold') && valid(n)) &&
  required.every((kind) => kind in card && (!('threshold' in card) || above(kind) in card))

export const showCard = (card) =>
  Object.entries(card)
    .map(([key, n]) => key + ':' + n)
    .join(',')

export function normalize(document) {
  const rates = {}
  const listed = (cost, name) =>
    kinds.flatMap((kind) => (cost[kind] == null ? [] : [[name(kind), cost[kind]]]))
  for (const { models } of [document.anthropic, document.openai, document.google ?? { models: {} }]) {
    for (const [name, { cost }] of Object.entries(models)) {
      if (!/^(claude-|gpt-|gemini-)/.test(name) || !cost) continue
      const tier = cost.tiers?.find((t) => t.tier.type === 'context')
      // models.dev has no price for a one-hour cache write.
      const long = bundled[name]?.cache_write_long
      const card = Object.fromEntries([
        ...listed(cost, (kind) => kind),
        ...(long ? [['cache_write_long', long]] : []),
        ...(tier ? [['threshold', tier.tier.size], ...listed(tier, above)] : []),
      ])
      if (isCard(card)) rates[name] = card
    }
  }
  if (!rates['gpt-6.3-astra'] || !rates['claude-sonnet-5-5']) throw Error('incomplete catalog')
  return rates
}

/**
 * Reads the values of `--price` into the prices given for each model.
 *
 * Throws on an unknown field, on a field or model given twice, and on an alias such as `opus`. A model may lack a
 * required price here, because {@link reprice} can take it from the catalog.
 */
export function parsePrices(values = []) {
  const supplied = {}
  for (const pair of values) {
    const at = pair.indexOf('=')
    const model = pair.slice(0, at)
    if (at < 1) throw Error(form)
    if (aliases.includes(model))
      throw Error(`Cannot price ${model}: --price needs the full model ID, as the transcript records it`)
    if (Object.hasOwn(supplied, model)) throw Error('Price for ' + model + ' given twice')
    const given = {}
    for (const field of pair.slice(at + 1).split(',')) {
      const [key, value, ...extra] = field.split(':')
      if (!fields.includes(key) || extra.length || value === undefined || Object.hasOwn(given, key)) throw Error(form)
      given[key] = amount(value)
    }
    supplied[model] = given
  }
  return supplied
}

/** Returns the prices a budget saved, and throws where another version of allowance saved them in another format. */
export function savedPrices(rates) {
  if (Object.values(rates).every(isCard)) return rates
  throw Error('The budget holds prices that another version of allowance saved. Stop it and start a new one.')
}

/**
 * Returns `rates` with the supplied prices put over the known ones.
 *
 * With `pinned`, a supplied price may only repeat a known one or add a missing one, and a different value throws. A
 * model that ends up without a required price, or that gets a long-context price and has no threshold, throws too.
 */
export function reprice(rates, supplied, { pinned = false } = {}) {
  const result = { ...rates }
  for (const [model, given] of Object.entries(supplied)) {
    const known = Object.hasOwn(rates, model) ? rates[model] : {}
    if (pinned && Object.entries(given).some(([key, n]) => key in known && known[key] !== n))
      throw Error(
        `Prices are pinned at start, and ${model} has ${showCard(known)}. extend --price adds only a price the budget lacks.`,
      )
    const card = { ...known, ...given }
    const missing = required.filter((kind) => !(kind in card))
    if (missing.length) throw Error(`${model} has no price for ${missing.join(', ')}. ${form}`)
    if (!('threshold' in card) && Object.keys(given).some((key) => !kinds.includes(key)))
      throw Error(`${model} has no long-context threshold in the catalog, so an above_ price does not apply to it`)
    result[model] = card
  }
  return result
}

export async function catalog(folder, offline, models, request = fetch) {
  const path = join(folder, 'prices.json')
  let cache
  try {
    const data = JSON.parse(readFileSync(path))
    if (
      valid(data.time) &&
      Object.values(data.rates).every(isCard)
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

// The price field each token kind of a request is charged at. A row of aggregate tokens covers many requests, so its
// total says nothing about their size, and it is charged as ordinary ones.
function charged(card, tokens, aggregate) {
  const size = tokens[0] + tokens[1] + tokens[3] + tokens[4]
  return !aggregate && size > card.threshold ? kinds.map(above) : kinds
}

/**
 * Returns the names of the prices that a request needs and the model lacks. For a model without any price, `input`,
 * `cache_read` and `output` are always among them.
 */
export function missingPrices(rates, model, tokens, aggregate = false) {
  if (!Object.hasOwn(rates, model)) return kinds.filter((kind, i) => tokens[i] || required.includes(kind))
  return charged(rates[model], tokens, aggregate).filter((field, i) => tokens[i] && !(field in rates[model]))
}

/** Returns the cost in USD, or null where {@link missingPrices} names a price. */
export function price(rates, model, tokens, aggregate = false) {
  if (missingPrices(rates, model, tokens, aggregate).length) return null
  const card = rates[model]
  const usd = charged(card, tokens, aggregate).map((field, i) => tokens[i] && tokens[i] * card[field])
  return usd.reduce((a, b) => a + b) / 1e6
}
