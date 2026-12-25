"""The one store (SQLite). It holds the word list, the texts, the exact statements, the rewrite log, the items
with their sources, the commitment register, the maps that were worked out, and a log of every change."""
import json
import sqlite3
from contextlib import contextmanager

SCHEMA = """
CREATE TABLE IF NOT EXISTS words(name TEXT PRIMARY KEY, kind TEXT NOT NULL, places INTEGER NOT NULL, reading TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS statements(id INTEGER PRIMARY KEY, exact TEXT NOT NULL UNIQUE, plain TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS texts(id INTEGER PRIMARY KEY, title TEXT NOT NULL, source TEXT NOT NULL, body TEXT NOT NULL);
-- the rewrite log: which words became which exact statement; text_id is empty for words that came from no text
CREATE TABLE IF NOT EXISTS rewrites(id INTEGER PRIMARY KEY, text_id INTEGER REFERENCES texts(id), words TEXT NOT NULL,
  statement_id INTEGER NOT NULL REFERENCES statements(id), added INTEGER NOT NULL, via TEXT NOT NULL,
  at TEXT NOT NULL DEFAULT (datetime('now')));
CREATE TABLE IF NOT EXISTS arguments(id INTEGER PRIMARY KEY, title TEXT NOT NULL, text_id INTEGER REFERENCES texts(id),
  point INTEGER NOT NULL REFERENCES statements(id), replaced INTEGER NOT NULL DEFAULT 0);
-- against: the writer grants that these reasons speak against the point
CREATE TABLE IF NOT EXISTS steps(argument_id INTEGER NOT NULL REFERENCES arguments(id), n INTEGER NOT NULL,
  point INTEGER NOT NULL REFERENCES statements(id), reasons TEXT NOT NULL,
  against INTEGER NOT NULL DEFAULT 0, PRIMARY KEY(argument_id, n));
-- covers: the kind of item this commitment backs when the item names no commitment of its own
CREATE TABLE IF NOT EXISTS commitments(id INTEGER PRIMARY KEY, words TEXT NOT NULL, low REAL NOT NULL, high REAL NOT NULL,
  declared_by TEXT NOT NULL, covers TEXT, withdrawn INTEGER NOT NULL DEFAULT 0, CHECK(0 <= low AND low <= high AND high <= 100));
-- argument_id is empty for items put in the store directly; an argument's own items count for other questions only once kept
CREATE TABLE IF NOT EXISTS items(id INTEGER PRIMARY KEY, statement_id INTEGER NOT NULL REFERENCES statements(id),
  words TEXT NOT NULL, kind TEXT NOT NULL, source TEXT NOT NULL, commitment_id INTEGER REFERENCES commitments(id),
  argument_id INTEGER REFERENCES arguments(id),
  kept INTEGER NOT NULL DEFAULT 0, used INTEGER NOT NULL DEFAULT 1);
CREATE TABLE IF NOT EXISTS maps(id INTEGER PRIMARY KEY, argument_id INTEGER NOT NULL REFERENCES arguments(id),
  at TEXT NOT NULL DEFAULT (datetime('now')), result TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS changes(id INTEGER PRIMARY KEY, at TEXT NOT NULL DEFAULT (datetime('now')), via TEXT NOT NULL,
  what TEXT NOT NULL, detail TEXT NOT NULL);
CREATE VIRTUAL TABLE IF NOT EXISTS search USING fts5(plain, statement_id UNINDEXED, tokenize='porter unicode61');
"""


class Store:
    def __init__(self, path):
        self.db = sqlite3.connect(path, timeout=10, isolation_level=None, check_same_thread=False)
        self.db.row_factory = sqlite3.Row
        self.db.execute('PRAGMA journal_mode=WAL')
        self.db.execute('PRAGMA foreign_keys=ON')
        self.db.executescript(SCHEMA)

    @contextmanager
    def change(self, via, what, detail):
        """Everything inside happens together or not at all, and is written to the log of changes."""
        self.db.execute('BEGIN IMMEDIATE')
        try:
            yield
            self.add('changes', via=via, what=what, detail=json.dumps(detail, ensure_ascii=False))
            self.db.execute('COMMIT')
        except BaseException:
            self.db.execute('ROLLBACK')
            raise

    def all(self, sql, *args):
        return [dict(r) for r in self.db.execute(sql, args)]

    def one(self, sql, *args):
        r = self.db.execute(sql, args).fetchone()
        return dict(r) if r else None

    def add(self, table, **row):
        marks = ', '.join('?' * len(row))
        return self.db.execute(f"INSERT INTO {table}({', '.join(row)}) VALUES({marks})", tuple(row.values())).lastrowid

    def set(self, table, id, **row):
        self.db.execute(f"UPDATE {table} SET {', '.join(f'{k}=?' for k in row)} WHERE id=?", (*row.values(), id))
