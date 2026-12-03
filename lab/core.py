import hashlib
import json
import sqlite3
from pathlib import Path


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


class Store:
    def __init__(self, path, chained):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.chained = chained
        with self.connect() as db:
            db.executescript('CREATE TABLE IF NOT EXISTS records(id TEXT PRIMARY KEY, body TEXT); CREATE TABLE IF NOT EXISTS ledger(seq INTEGER PRIMARY KEY, id TEXT, hash TEXT, previous TEXT, block TEXT);')

    def connect(self):
        return sqlite3.connect(self.path, timeout=30)

    def reset(self):
        with self.connect() as db:
            db.execute('DELETE FROM records')
            db.execute('DELETE FROM ledger')

    def write(self, record, create=False):
        with self.connect() as db:
            db.execute('BEGIN IMMEDIATE')
            sql = 'INSERT INTO records VALUES (?,?)' if create else 'UPDATE records SET body=? WHERE id=?'
            body = json.dumps(record, sort_keys=True)
            db.execute(sql, (record['record_id'], body) if create else (body, record['record_id']))
            if self.chained:
                last = db.execute('SELECT block FROM ledger ORDER BY seq DESC LIMIT 1').fetchone()
                previous = last[0] if last else '0'*64
                h = digest(record)
                block = digest([previous, record['record_id'], h])
                db.execute('INSERT INTO ledger(id,hash,previous,block) VALUES (?,?,?,?)', (record['record_id'], h, previous, block))

    def read(self, record_id):
        with self.connect() as db:
            row = db.execute('SELECT body FROM records WHERE id=?', (record_id,)).fetchone()
        if not row:
            raise KeyError(record_id)
        return json.loads(row[0])

    def tamper(self, record_id):
        record = self.read(record_id)
        record['amount_cents'] += 10000
        with self.connect() as db:
            db.execute('UPDATE records SET body=? WHERE id=?', (json.dumps(record), record_id))

    def verify(self, record_id):
        record = self.read(record_id)
        if not self.chained:
            return False
        with self.connect() as db:
            row = db.execute('SELECT hash FROM ledger WHERE id=? ORDER BY seq DESC LIMIT 1', (record_id,)).fetchone()
        return not row or row[0] != digest(record)
