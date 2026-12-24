import { summarize } from './budget.mjs'

function group(rows) {
  const groups = new Map()
  for (const row of rows) {
    const id = row.source ?? 'receipts'
    if (!groups.has(id)) groups.set(id, [])
    groups.get(id).push(row)
  }
  return groups
}

export function sourceBaseline(rows, rates, warnings) {
  return Object.fromEntries(
    [...group(rows)].map(([id, items]) => [id, summarize(items, rates, warnings).models]),
  )
}

function label(title, fallback) {
  if (typeof title !== 'string') return fallback
  return (
    title
      .replace(/[\p{Cc}\p{Cf}\s]+/gu, ' ')
      .trim()
      .slice(0, 120) || fallback
  )
}

export function breakdown(scope, rows, labels, rates, baseline, total) {
  const groups = group(rows)
  const nodes = new Map()
  const gaps = new Set()
  labels.set('receipts', { parent: scope, title: 'Isolated runs' })
  labels.set('pending', { parent: scope, title: 'Pending reservations' })
  for (const [id, items] of groups) {
    const own = summarize(items, rates, gaps, baseline?.[id])
    let key = id
    while (key && !nodes.has(key)) {
      const { title, parent } = labels.get(key) ?? {}
      const fallback = key === scope ? 'Main session' : key.split('/').at(-1)
      nodes.set(key, {
        id: key,
        title: label(title, fallback),
        parent,
        known_usd: 0,
        models: [],
        children: [],
      })
      key = parent
    }
    Object.assign(nodes.get(id), own)
  }
  if (Object.keys(baseline ?? {}).some((id) => !groups.has(id))) return null
  const root = nodes.get(scope) ?? {
    id: scope,
    title: 'Main session',
    known_usd: 0,
    models: [],
    children: [],
  }
  for (const node of nodes.values()) {
    if (node !== root) (nodes.get(node.parent) ?? root).children.push(node)
  }
  function rollUp(node) {
    node.share_percent = total > 0 ? (100 * node.known_usd) / total : 0
    node.subtree_usd = node.known_usd + node.children.reduce((sum, child) => sum + rollUp(child), 0)
    node.subtree_share_percent = total > 0 ? (100 * node.subtree_usd) / total : 0
    node.children.sort((a, b) => b.subtree_usd - a.subtree_usd)
    return node.subtree_usd
  }
  if (Math.abs(rollUp(root) - total) > 1e-7) return null
  return root
}

export function displayTree(result, money, percentage) {
  const providers = new Set(result.models.map((m) => m.provider))
  const quotas = [...providers].map((p) => p + ' ' + percentage(result.weekly_percent[p]))
  console.log('Known API equivalent:', money(result.known_usd))
  if (result.pending.length) console.log('Including reservations:', money(result.committed_usd))
  for (const m of result.models)
    if (m.lower_bound) console.log(m.model, 'lower bound: usage of its subagents is not included')
  for (const n of result.not_counted ?? []) console.log('Not counted:', n)
  if (quotas.length)
    console.log(
      'Estimated weekly usage' + (result.pending.length ? ' including reservations:' : ':'),
      quotas.join(', '),
    )
  function show(node, indent) {
    const partial = node.models.some((m) => m.usd == null)
    const models = node.models
      .filter((m) => m.usd !== 0)
      .map((m) => m.model)
      .join(', ')
    const branch =
      node.children.length && indent
        ? ' (branch ' + money(node.subtree_usd) + ', ' + node.subtree_share_percent.toFixed(1) + '%)'
        : ''
    console.log(
      indent +
        node.title +
        '  ' +
        (partial ? money(node.known_usd) + ' + unknown' : money(node.known_usd)) +
        '  ' +
        node.share_percent.toFixed(1) +
        '%' +
        branch,
      models,
    )
    for (const child of node.children) show(child, indent + '  ')
  }
  if (result.tree) {
    console.log(
      result.pending.length ? 'Own cost and share of known USD including reservations:' : 'Own cost and share of known USD:',
    )
    show(result.tree, '')
  } else console.error('Breakdown unavailable. Use status --total --tree for transcript history.')
  for (const w of result.warnings) console.error('Warning:', w)
}
