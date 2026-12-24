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
const form = `Expected MODEL=FIELD:N[,FIELD:N...], where FIELD is threshold, in tokens, or one of these prices in USD per million tokens: ${fields.join(', ')}`

// A price card holds the USD per million tokens of one model under the names of `fields`. `threshold` is the size in
// input and cache tokens above which a request pays the `above_` prices, or null for a model that charges one price
// for any size. Every card has it: without it, a long request would be charged the ordinary prices. A price that is
// not known is left out.
const isCard = (card) =>
  'threshold' in card &&
  Object.entries(card).every(([key, n]) => (key === 'threshold' ? n === null || valid(n) : fields.includes(key) && valid(n)))

// Whether a card has every price that an ordinary request and a long one need.
const isComplete = (card) =>
  required.every((kind) => kind in card && (card.threshold === null || above(kind) in card))

const showCard = (card) =>
  Object.entries(card)
    .map(([key, n]) => key + ':' + (n ?? 'none'))
    .join(',')

/** Returns the names of the models that the bundled table prices. */
export const bundledModels = () => Object.keys(bundled)

export function normalize(document) {
  const rates = {}
  const listed = (cost, name) =>
    kinds.flatMap((kind) => (valid(cost[kind]) ? [[name(kind), cost[kind]]] : []))
  for (const { models } of [document.anthropic, document.openai, document.google ?? { models: {} }]) {
    for (const [name, { cost }] of Object.entries(models)) {
      if (!/^(claude-|gpt-|gemini-)/.test(name) || !cost) continue
      const tier = cost.tiers?.find((t) => t.tier.type === 'context')
      // models.dev has no price for a one-hour cache write.
      const long = bundled[name]?.cache_write_long
      const card = Object.fromEntries([
        ...listed(cost, (kind) => kind),
        ...(long ? [['cache_write_long', long]] : []),
        ['threshold', tier ? tier.tier.size : null],
        ...(tier ? listed(tier, above) : []),
      ])
      // A listed model that lacks a price keeps its threshold, which a price given by hand needs. The bundled card of
      // a model has all prices, so one that lacks some does not replace it.
      if (isCard(card) && (isComplete(card) || !Object.hasOwn(bundled, name))) rates[name] = card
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
      const known = fields.includes(key) || key === 'threshold'
      if (!known || extra.length || value === undefined || Object.hasOwn(given, key)) throw Error(form)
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
 * A model that `rates` lacks starts from its card in `listed`, so a field that was not supplied, the long-context
 * threshold included, comes from the catalog. With `pinned`, a supplied value for a model of `rates` may only repeat
 * a known one or add a missing one, and a different value throws. A model in neither table throws without a required
 * price, and without a threshold is charged one price for any size, which a note on stderr says. A long-context price
 * for a model without a threshold throws.
 */
export function reprice(rates, supplied, { pinned = false, listed = {} } = {}) {
  const result = { ...rates }
  for (const [model, given] of Object.entries(supplied)) {
    const saved = Object.hasOwn(rates, model)
    const known = saved ? rates[model] : Object.hasOwn(listed, model) ? listed[model] : undefined
    if (pinned && saved && Object.entries(given).some(([key, n]) => key in known && known[key] !== n))
      throw Error(
        `Prices are pinned at start, and ${model} has ${showCard(known)}. extend --price adds only a price the budget lacks.`,
      )
    const card = { threshold: null, ...known, ...given }
    const missing = required.filter((kind) => !(kind in card))
    if (!known && missing.length) throw Error(`${model} has no price for ${missing.join(', ')}. ${form}`)
    if (card.threshold === null && Object.keys(given).some((key) => !kinds.includes(key)))
      throw Error(
        pinned && saved
          ? `${model} has no long-context threshold in this budget, so an above_ price does not apply to it`
          : `${model} has no long-context threshold in the catalog. Give threshold:N together with its above_ prices.`,
      )
    if (!known && card.threshold === null)
      console.error(
        `The catalog does not list ${model} and no threshold was given, so its prices are applied to requests of any size. If long requests cost more, the total is too low: give threshold:N and the above_ prices with the others.`,
      )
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
  return !aggregate && card.threshold !== null && size > card.threshold ? kinds.map(above) : kinds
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
