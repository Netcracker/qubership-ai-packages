export const aliases = ['opus', 'sonnet', 'haiku', 'fable']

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
