import { DatabaseSync } from 'node:sqlite'
import { mkdirSync, existsSync } from 'node:fs'
import { join } from 'node:path'
import { randomUUID } from 'node:crypto'

export function ledger(folder, create) {
  const file = join(folder, 'tasks.sqlite')
  if (!create && !existsSync(file)) return null
  mkdirSync(folder, { recursive: true, mode: 0o700 })
  const db = new DatabaseSync(file)
  db.exec(`PRAGMA busy_timeout=5000;
    CREATE TABLE IF NOT EXISTS tasks(id TEXT PRIMARY KEY, scope TEXT, data TEXT, closed INTEGER);
    CREATE UNIQUE INDEX IF NOT EXISTS active ON tasks(scope) WHERE closed IS NULL;`)
  return {
    activeScopes() {
      return db
        .prepare('SELECT scope FROM tasks WHERE closed IS NULL')
        .all()
        .map((row) => row.scope)
    },
    // The scope of the active budget that holds a pending reservation, or undefined.
    scopeOf(attempt) {
      return db
        .prepare('SELECT scope, data FROM tasks WHERE closed IS NULL')
        .all()
        .find((row) => JSON.parse(row.data).pending.some((r) => r.id === attempt))?.scope
    },
    get(scope) {
      const row = db.prepare('SELECT data FROM tasks WHERE scope=? AND closed IS NULL').get(scope)
      return row && JSON.parse(row.data)
    },
    history(scope) {
      return db
        .prepare('SELECT data FROM tasks WHERE scope=? AND closed IS NOT NULL ORDER BY rowid DESC')
        .all(scope)
        .map((r) => JSON.parse(r.data).report)
    },
    edit(scope, fn) {
      db.exec('BEGIN IMMEDIATE')
      try {
        const existing = this.get(scope)
        const task = fn(existing)
        if (task) {
          task.id ??= randomUUID()
          db.prepare(
            `INSERT INTO tasks VALUES(?,?,?,?)
            ON CONFLICT(id) DO UPDATE SET data=excluded.data, closed=excluded.closed`,
          ).run(task.id, scope, JSON.stringify(task), task.report ? Date.now() : null)
        }
        db.exec('COMMIT')
      } catch (e) {
        db.exec('ROLLBACK')
        throw e
      }
    },
  }
}
