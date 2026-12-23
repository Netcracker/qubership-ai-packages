import { DatabaseSync } from 'node:sqlite'
import { readFileSync, readdirSync, existsSync } from 'node:fs'
import { homedir } from 'node:os'
import { basename, join } from 'node:path'
import { zstdDecompressSync } from 'node:zlib'
import { antigravity, requestRows } from './antigravity.mjs'

export function current(env = process.env) {
  for (const [key, provider] of [
    ['T3CODE_THREAD_ID', 't3'],
    ['CLAUDE_CODE_SESSION_ID', 'claude'],
    ['CODEX_THREAD_ID', 'codex'],
    ['CODEX_SESSION_ID', 'codex'],
    ['ANTIGRAVITY_CONVERSATION_ID', 'antigravity'],
  ]) {
    if (env[key]) return provider + ':' + env[key]
  }
  throw Error('No session. Supply --session provider:id or --runs DIR')
}

export function budgetOwner(scope, active, starting = false) {
  if (!scope.startsWith('t3:') || !active.some((s) => s.startsWith('t3:'))) return scope
  const db = new DatabaseSync(join(homedir(), '.t3/userdata/statev2.sqlite'), { readOnly: true })
  db.exec('PRAGMA busy_timeout=5000')
  try {
    const relatives = db
      .prepare(
        `
      WITH RECURSIVE ancestors(id) AS (
        SELECT ?
        UNION
        SELECT s.thread_id FROM orchestration_v2_projection_subagents s
          JOIN ancestors a ON a.id = s.child_thread_id
      ), descendants(id) AS (
        SELECT ?
        UNION
        SELECT s.child_thread_id FROM orchestration_v2_projection_subagents s
          JOIN descendants d ON d.id = s.thread_id
      )
      SELECT id FROM ancestors UNION SELECT id FROM descendants WHERE ?
    `,
      )
      .all(scope.slice(3), scope.slice(3), Number(starting))
    const owners = relatives.map((row) => 't3:' + row.id).filter((s) => active.includes(s))
    if (owners.length > 1 || (starting && owners.length))
      throw Error('Overlapping T3 budgets: ' + owners.join(', '))
    return owners[0] ?? scope
  } finally {
    db.close()
  }
}

function tree(id) {
  const db = new DatabaseSync(join(homedir(), '.t3/userdata/statev2.sqlite'), { readOnly: true })
  db.exec('PRAGMA busy_timeout=5000')
  try {
    const titles = db
      .prepare("SELECT 1 FROM sqlite_master WHERE name='orchestration_v2_projection_threads'")
      .get()
    const refs = db
      .prepare(
        "SELECT 1 FROM pragma_table_info('orchestration_v2_projection_subagents') WHERE name='payload_json'",
      )
      .get()
    return db
      .prepare(
        `
      WITH RECURSIVE tree(id) AS (
        SELECT ?
        UNION
        SELECT s.child_thread_id FROM orchestration_v2_projection_subagents s
          JOIN tree ON tree.id = s.thread_id WHERE s.child_thread_id IS NOT NULL
      )
      SELECT DISTINCT p.driver, json_extract(p.payload_json,'$.nativeThreadRef.nativeId') AS key,
        json_extract(p.payload_json,'$.status') AS state,
        json_extract(p.payload_json,'$.providerInstanceId') AS instance,
        't3:' || tree.id AS id, 't3:' || s.thread_id AS parent,
        ${titles ? 't.title' : 'NULL'} AS title,
        ${refs ? "json_extract(s.payload_json,'$.nativeTaskRef.nativeId')" : 'NULL'} AS agent,
        ${refs ? "json_extract(s.payload_json,'$.driver')" : 'NULL'} AS agent_driver
      FROM tree LEFT JOIN orchestration_v2_projection_provider_threads p ON p.thread_id = tree.id
      LEFT JOIN orchestration_v2_projection_subagents s ON s.child_thread_id = tree.id
      ${titles ? 'LEFT JOIN orchestration_v2_projection_threads t ON t.thread_id = tree.id' : ''}
      ORDER BY tree.id = ? DESC
    `,
      )
      .all(id, id)
  } finally {
    db.close()
  }
}

function codexSessions(key, warnings) {
  const root = { driver: 'codex', key, id: 'codex:' + key }
  const { CODEX_SQLITE_HOME, CODEX_HOME } = process.env
  const path = join(CODEX_SQLITE_HOME || CODEX_HOME || join(homedir(), '.codex'), 'state_5.sqlite')
  let db
  try {
    db = new DatabaseSync(path, { readOnly: true })
    db.exec('PRAGMA busy_timeout=5000')
    const entries = db
      .prepare(
        `
      WITH RECURSIVE family(id) AS (
        SELECT ? UNION SELECT child_thread_id FROM thread_spawn_edges JOIN family ON parent_thread_id = family.id
      )
      SELECT f.id AS key, 'codex' AS driver, 'codex:' || f.id AS id,
        'codex:' || e.parent_thread_id AS parent, coalesce(t.agent_path, t.name, t.agent_nickname) AS title
      FROM family f LEFT JOIN threads t ON t.id=f.id
      LEFT JOIN thread_spawn_edges e ON e.child_thread_id=f.id
      ORDER BY f.id = ? DESC
    `,
      )
      .all(key, key)
    return entries
  } catch {
    warnings.add('Codex subagents not counted: cannot read ' + path)
    return [root]
  } finally {
    db?.close()
  }
}

function agentLabel(file) {
  try {
    const meta = JSON.parse(readFileSync(file.slice(0, -6) + '.meta.json', 'utf8'))
    return meta.description || meta.agentType
  } catch {
    return undefined
  }
}

function* files(folder, recursive = true) {
  if (!existsSync(folder)) return
  for (const entry of readdirSync(folder, { withFileTypes: true })) {
    const path = join(folder, entry.name)
    if (recursive && entry.isDirectory()) yield* files(path)
    if (entry.isFile()) yield path
  }
}

function* records(path) {
  const data = readFileSync(path)
  const lines = (path.endsWith('.zst') ? zstdDecompressSync(data) : data).toString('utf8').split('\n')
  for (const [i, line] of lines.entries()) {
    if (!line.trim()) continue
    try {
      yield JSON.parse(line)
    } catch {
      if (i < lines.length - 1) throw Error('Invalid JSON in ' + path + ' line ' + (i + 1))
    }
  }
}

export function usage(model, u, provider = 'codex') {
  const cached = u.cached_input_tokens ?? u.cache_read_input_tokens ?? 0
  const long = u.cache_creation?.ephemeral_1h_input_tokens ?? 0
  const write = u.cache_write_input_tokens ?? u.cache_creation_input_tokens ?? 0
  const input = provider === 'codex' ? u.input_tokens - cached - write : u.input_tokens
  const parts = [input, cached, u.output_tokens, write - long, long]
  if (!parts.every((n) => Number.isSafeInteger(n) && n >= 0)) throw Error('Invalid token counts for ' + model)
  return { provider, model, parts }
}

function codex(path, seen, plans, key) {
  plans.set(key, undefined)
  const modern = [],
    legacy = []
  let previous = [0, 0, 0, 0, 0],
    start = 0,
    ordinal = -1,
    model = 'unknown',
    hasRecords = false
  for (const { type, payload: p } of records(path)) {
    ordinal++
    if (type === 'session_meta') start = p.subagent_history_start_ordinal ?? 0
    if (type === 'turn_context') model = p.model ?? 'unknown'
    if (
      ordinal >= start &&
      type === 'event_msg' &&
      p.type === 'token_count' &&
      p.rate_limits?.plan_type != null
    )
      plans.set(key, p.rate_limits.plan_type)
    if (!seen) continue
    if (type === 'token_usage_record' && ordinal >= start) {
      hasRecords = true
      if (p.response_id && seen.has(p.response_id)) continue
      if (p.response_id) seen.add(p.response_id)
      modern.push(usage(p.model, p.usage))
    }
    if (type === 'event_msg' && p.type === 'token_count' && p.info?.total_token_usage) {
      const total = usage(model, p.info.total_token_usage)
      const parts = total.parts.map((n, i) => n - previous[i])
      previous = total.parts
      if (ordinal >= start && parts.some(Boolean)) legacy.push({ ...total, parts })
    }
  }
  if (hasRecords) return modern
  if (legacy.some((r) => r.parts.some((n) => n < 0))) throw Error('Counter reset in ' + path)
  return legacy
}

// The rollout file of each Codex session. Codex compresses the file of an idle session, and where both files exist the
// plain one is current.
function rollouts() {
  const home = process.env.CODEX_HOME || join(homedir(), '.codex')
  const found = new Map()
  for (const dir of ['sessions', 'archived_sessions']) {
    for (const file of files(join(home, dir))) {
      const [, id, compressed] = /^rollout-.*-([a-f0-9-]{36})\.jsonl(\.zst)?$/i.exec(basename(file)) ?? []
      if (id && !(compressed && found.has(id))) found.set(id, file)
    }
  }
  return found
}

function claudePlan() {
  const path = process.env.CLAUDE_CONFIG_DIR
    ? join(process.env.CLAUDE_CONFIG_DIR, '.claude.json')
    : join(homedir(), '.claude.json')
  const name = JSON.parse(readFileSync(path, 'utf8')).oauthAccount?.planDisplayName
  if (typeof name !== 'string') return
  return new Map([
    ['pro', 'claude-pro'],
    ['ultra', 'claude-ultra'],
    ['max 5x', 'claude-max-5x'],
  ]).get(
    name
      .trim()
      .toLowerCase()
      .replace(/^claude /, ''),
  )
}

function codexPlan(scope, plans) {
  if (!scope || scope.startsWith('task:')) {
    const { T3CODE_THREAD_ID, CODEX_THREAD_ID, CODEX_SESSION_ID } = process.env
    const ids = T3CODE_THREAD_ID
      ? tree(T3CODE_THREAD_ID)
          .filter((s) => s.driver === 'codex')
          .map((s) => s.key)
      : [CODEX_THREAD_ID || CODEX_SESSION_ID].filter(Boolean)
    if (!ids.length) return
    for (const id of ids) plans.set(id, undefined)
    for (const [key, path] of rollouts()) {
      if (plans.has(key)) codex(path, null, plans, key)
    }
  }
  const labels = new Set(plans.values())
  if (labels.size !== 1) return
  const label = labels.values().next().value
  return new Map([
    ['plus', 'chatgpt-plus'],
    ['prolite', 'chatgpt-pro-10x'],
    ['pro', 'chatgpt-pro-20x'],
    ['promax', 'chatgpt-pro-500'],
  ]).get(label)
}

export function detectPlan(provider, scope, plans) {
  try {
    return provider === 'claude' ? claudePlan() : codexPlan(scope, plans)
  } catch {
    return undefined
  }
}

// Returns the usage rows of a session and its descendants. Adds to `notCounted` the kinds of Codex session that no record
// links to this one, whose usage the rows therefore lack. It does so before it reads any transcript, so the report names
// them even where reading fails.
export function transcripts(scope, warnings, notCounted, plans = new Map(), labels) {
  const match = /^(t3|codex|claude|antigravity):(.+)$/.exec(scope)
  if (!match) throw Error('Expected t3:ID, claude:ID, codex:ID or antigravity:ID')
  const [, driver, key] = match
  const sessions =
    driver === 't3'
      ? tree(key)
      : driver === 'codex'
        ? codexSessions(key, warnings)
        : [{ driver, key, id: scope }]
  if (sessions.some((s) => s.driver === 'codex' && s.key)) notCounted.add('Codex approval reviews and /review sessions')
  const visited = new Set()
  const delegated = sessions.filter((s) => !s.key && s.agent)
  const agents = new Map(
    delegated.filter((s) => s.agent_driver !== 'antigravity').map((s) => [s.agent, s]),
  )
  // T3 records no conversation for a subagent Antigravity launched itself. The parent conversation names it.
  const launched = new Map(delegated.filter((s) => s.agent_driver === 'antigravity').map((s) => [s.id, s]))
  for (const s of sessions) labels?.set(s.id, { title: s.title, parent: s.id === scope ? null : s.parent })
  const projects = join(process.env.CLAUDE_CONFIG_DIR || join(homedir(), '.claude'), 'projects')
  const paths = sessions.some((s) => s.driver === 'codex') ? rollouts() : new Map()
  const seen = new Set(),
    messages = new Map(),
    requests = new Map(),
    rows = []
  for (const s of sessions) {
    if (!s.key && s.agent) continue
    // T3 queues a provider thread as `not_loaded` before any native session exists, so it has spent nothing.
    if (!s.key && s.state === 'not_loaded') continue
    if (!s.key || !/^[\w-]+$/.test(s.key)) {
      warnings.add('Unresolved native session')
      continue
    }
    const native = (s.driver === 'claudeAgent' ? 'claude' : s.driver) + ':' + s.key
    if (visited.has(native)) continue
    visited.add(native)
    if (s.driver === 'antigravity') {
      const result = antigravity(s, visited, requests, warnings, labels)
      rows.push(...result.unknown)
      // The conversation names some of the subagents T3 saw, and the rest stay missing.
      let named = result.launched
      for (const [id, { parent }] of launched) {
        if (named > 0 && parent === s.id) {
          launched.delete(id)
          named--
        }
      }
      continue
    }
    if (s.driver === 'codex' && paths.has(s.key)) {
      for (const row of codex(paths.get(s.key), seen, plans, s.key)) rows.push({ ...row, source: s.id })
      continue
    }
    if (['claude', 'claudeAgent'].includes(s.driver) && existsSync(projects)) {
      const parents = readdirSync(projects)
        .map((d) => join(projects, d, s.key + '.jsonl'))
        .filter((p) => existsSync(p))
      for (const path of parents) {
        const children = [...files(join(path.slice(0, -6), 'subagents'))].filter((p) =>
          /^agent-.*\.jsonl$/.test(basename(p)),
        )
        for (const file of [path, ...children]) {
          let source = s.id
          if (file !== path) {
            const agent = basename(file, '.jsonl').slice(6)
            const mapped = agents.get(agent)
            agents.delete(agent)
            source = mapped?.id ?? s.id + '/agent:' + agent
            labels?.set(source, {
              parent: mapped?.parent ?? s.id,
              title: mapped?.title || (labels && agentLabel(file)),
            })
          }
          for (const event of records(file)) {
            const { type, message: m } = event
            if (labels && type === 'custom-title' && !labels.get(source).title)
              labels.get(source).title = event.customTitle
            if (type === 'assistant' && m.usage && m.model !== '<synthetic>') {
              if (!m.id) throw Error('Missing Claude message ID')
              messages.set(m.id, {
                ...usage(m.model, m.usage, 'claude'),
                source: messages.get(m.id)?.source ?? source,
              })
            }
          }
        }
      }
      if (parents.length) continue
    }
    warnings.add('Missing transcript for ' + s.driver + ':' + s.key)
  }
  for (const s of [...agents.values(), ...launched.values()]) warnings.add('Missing transcript for ' + s.id)
  return rows.concat([...messages.values()], requestRows(requests))
}

export function runs(dir, warnings, { completeOnly = false } = {}) {
  const rows = []
  for (const file of files(dir)) {
    if (!/(^|\.)run\.txt$/.test(basename(file))) continue
    const text = readFileSync(file, 'utf8')
    const fields = Object.fromEntries(
      text.split(/\r?\n/).flatMap((line) => {
        const m = /^([a-z_]+): (.+)$/.exec(line)
        return m ? [[m[1], m[2]]] : []
      }),
    )
    const details = [
      ...text.matchAll(
        /^(claude-[\w.-]+): cost_usd ([\d.]+), input (\d+), output (\d+), cache_read (\d+), cache_write (\d+)/gm,
      ),
    ]
    if (completeOnly && (details.length > 1 || fields.usage_scope === 'main session')) continue
    if (details.length > 1) warnings.add('Multiple model breakdowns in ' + file)
    if (details.length === 1) {
      const [, name, cost, ...counts] = details[0]
      fields.model = name
      fields.cost_usd ??= cost
      fields.tokens ??= String(counts.reduce((sum, n) => sum + Number(n), 0))
    }
    const model = fields.model?.replace(/ \(requested as [^)]+\)$/, '') ?? 'unknown'
    const provider =
      model.startsWith('gemini-') && [undefined, 'agy', 'antigravity'].includes(fields.harness)
        ? 'gemini'
        : (fields.harness ?? 'claude')
    if (fields.usage_scope === 'main session') warnings.add('Runner excludes subagents')
    if (
      (!fields.cost_usd || fields.cost_usd === 'n/a') &&
      provider === 'codex' &&
      ['input_tokens', 'cached_input_tokens', 'output_tokens'].every((k) => /^\d+$/.test(fields[k]))
    ) {
      rows.push({
        ...usage(model, {
          input_tokens: +fields.input_tokens,
          cached_input_tokens: +fields.cached_input_tokens,
          output_tokens: +fields.output_tokens,
        }),
        aggregate: true,
        attempts: 1,
      })
    } else {
      const usd = fields.cost_usd && fields.cost_usd !== 'n/a' ? Number(fields.cost_usd) : null
      const tokens = fields.tokens && fields.tokens !== 'n/a' ? Number(fields.tokens) : null
      rows.push({ provider, model, usd, tokens, attempts: 1 })
    }
  }
  return rows
}
