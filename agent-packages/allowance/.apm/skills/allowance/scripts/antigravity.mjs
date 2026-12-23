import { DatabaseSync } from 'node:sqlite'
import { createHash } from 'node:crypto'
import { existsSync, readdirSync } from 'node:fs'
import { homedir } from 'node:os'
import { join } from 'node:path'

// Antigravity documents neither its conversation databases nor the protobuf messages in them. The table names and
// field numbers here match the databases T3 Code kept in December 2026, and a release can change them.
const INVOKE_SUBAGENT = 127

function fields(bytes) {
  if (!(bytes instanceof Uint8Array)) throw Error('not a protobuf message')
  const result = new Map()
  let offset = 0
  function varint() {
    let value = 0n
    for (let shift = 0n; shift < 70n; shift += 7n) {
      const byte = bytes[offset++]
      if (byte === undefined) break
      value |= BigInt(byte & 127) << shift
      if (byte < 128) return Number(value)
    }
    throw Error('invalid protobuf number')
  }
  while (offset < bytes.length) {
    const tag = varint()
    const wire = tag % 8
    let value
    if (wire === 0) value = varint()
    else {
      const length = wire === 2 ? varint() : { 1: 8, 5: 4 }[wire]
      if (length === undefined || length > bytes.length - offset) throw Error('invalid protobuf field')
      value = bytes.subarray(offset, offset + length)
      offset += length
    }
    const key = Math.floor(tag / 8)
    if (!result.has(key)) result.set(key, [])
    result.get(key).push(value)
  }
  return result
}

const all = (message, key) => message.get(key) ?? []
const number = (message, key) => all(message, key)[0] ?? 0
const text = (message, key) => Buffer.from(all(message, key)[0] ?? []).toString()

// The usage of one model response. Field 3 is the whole output, and fields 9 and 10 are its thinking and its visible
// text; a record can hold the total, the two parts, or all three. `parts` has the order `usage` in usage.mjs gives:
// fresh input, cache read, output with thinking, cache write, one-hour cache write.
function response(bytes) {
  const u = fields(bytes)
  const output = Math.max(number(u, 3), number(u, 9) + number(u, 10))
  const parts = [number(u, 2), number(u, 5), output, number(u, 4), 0]
  if (!parts.every(Number.isSafeInteger)) throw Error('invalid token counts')
  return { id: text(u, 11) || text(u, 12) || text(u, 7), modelId: number(u, 1), parts }
}

// The primary usage and the usage of each retry. A request without a retry still has one entry in its retry list, a
// copy of the primary usage, so the result can hold one response twice.
function responses(message, primary, retries) {
  const found = [
    ...all(message, primary),
    ...all(message, retries).flatMap((retry) => all(fields(retry), 2)),
  ]
    .map(response)
    .filter((r) => r.parts.some(Boolean))
  if (found.some((r) => !r.id)) throw Error('usage without a response ID')
  return found
}

function launches(payload) {
  const [invoke] = all(fields(payload), 143)
  if (!invoke) throw Error('invalid subagent launch')
  const launch = fields(invoke)
  const titles = all(launch, 9).map((spec) => text(fields(spec), 2))
  const ids = all(launch, 10).map((result) => text(fields(result), 1))
  if (!ids.length || ids.length !== titles.length || !ids.every((id) => /^[\w-]+$/.test(id)))
    throw Error('unidentified subagent')
  return ids.map((key, i) => ({ key, title: titles[i] }))
}

function read(path) {
  const db = new DatabaseSync(path, { readOnly: true })
  const found = [],
    steps = [],
    names = new Map()
  let gaps = 0
  function each(sql, decode) {
    for (const { data } of db.prepare(sql).iterate()) {
      try {
        decode(data)
      } catch {
        gaps++
      }
    }
  }
  try {
    db.exec('PRAGMA busy_timeout=5000')
    each('SELECT data FROM gen_metadata ORDER BY idx', (data) => {
      const [generation] = all(fields(data), 1)
      const message = fields(generation)
      const used = responses(message, 4, 17)
      if (!used.length) throw Error('no usage')
      const name = text(message, 19)
      const model = /^[\w.-]+$/.test(name) ? name : undefined
      if (model && used[0].modelId) names.set(used[0].modelId, model)
      found.push(...used.map((r) => ({ ...r, model })))
    })
    // A step repeats the usage of the request that produced it.
    each('SELECT metadata AS data FROM steps WHERE metadata IS NOT NULL ORDER BY idx', (data) =>
      found.push(...responses(fields(data), 9, 28)),
    )
    each(`SELECT step_payload AS data FROM steps WHERE step_type = ${INVOKE_SUBAGENT} ORDER BY idx`, (data) =>
      steps.push(launches(data)),
    )
  } finally {
    db.close()
  }
  return { found: found.map((r) => ({ ...r, model: r.model ?? names.get(r.modelId) })), steps, gaps }
}

function locate(key, instance) {
  const profiles = join(homedir(), '.t3/userdata/providers/antigravity')
  const names = instance
    ? [createHash('sha256').update(instance).digest('hex')]
    : existsSync(profiles)
      ? readdirSync(profiles)
      : []
  return [
    ...names.map((name) => join(profiles, name, 'antigravity-acp')),
    join(homedir(), '.gemini/antigravity-cli'),
  ]
    .map((folder) => join(folder, 'conversations', key + '.db'))
    .find((path) => existsSync(path))
}

// Reads a conversation and the subagent conversations it launched into `requests`, keyed by response ID, because a
// conversation stores the usage of one response up to three times. Returns the number of launch steps
// of the session itself and a row of unknown cost for each conversation with usage that cannot be read. T3 records one
// subagent per launch step, whatever number of conversations the step launched.
export function antigravity(session, visited, requests, warnings, labels) {
  const queue = [{ key: session.key, source: session.id }]
  let launched = 0
  const unknown = []
  for (const { key, source } of queue) {
    const path = locate(key, session.instance)
    if (!path) {
      warnings.add('Missing transcript for antigravity:' + key)
      continue
    }
    let data
    try {
      data = read(path)
    } catch (e) {
      data = { found: [], steps: [], gaps: 1, reason: ': ' + e.message }
    }
    if (data.gaps) {
      warnings.add('Unreadable Antigravity usage in ' + path + (data.reason ?? ''))
      unknown.push({ provider: 'gemini', model: 'unknown', usd: null, tokens: null, source })
    }
    for (const { id, model, parts } of data.found) {
      const known = requests.get(id)
      requests.set(id, {
        source: known?.source ?? source,
        model: known?.model ?? model,
        parts: known ? parts.map((n, i) => Math.max(n, known.parts[i])) : parts,
      })
    }
    for (const step of data.steps) {
      const fresh = step.filter(({ key }) => !visited.has('antigravity:' + key))
      for (const child of fresh) {
        visited.add('antigravity:' + child.key)
        const id = session.id + '/agent:' + child.key
        labels?.set(id, { parent: source, title: child.title })
        queue.push({ key: child.key, source: id })
      }
      if (fresh.length && source === session.id) launched++
    }
  }
  return { launched, unknown }
}

// Antigravity also serves models of other vendors. They use neither the Gemini quota nor the vendor's subscription, so
// they are reported under a provider of their own.
export function requestRows(requests) {
  return [...requests.values()].map(({ model = 'unknown', ...row }) => ({
    ...row,
    model,
    provider: /^(gemini-|unknown$)/.test(model) ? 'gemini' : 'antigravity',
  }))
}
