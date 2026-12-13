"""Profile-scoped release planner, encrypted portable notes and diagnostics."""
import base64
import json
import os
import time
from datetime import date
from pathlib import Path
from uuid import uuid4
from cryptography.fernet import Fernet, InvalidToken
from cryptography.hazmat.primitives.kdf.scrypt import Scrypt
from fusion import clean, web_url


def key_for(password, salt):
    if not isinstance(password, str) or not 12 <= len(password) <= 1024:
        raise ValueError('Use a passphrase of 12–1024 characters')
    return base64.urlsafe_b64encode(Scrypt(salt=salt, length=32, n=2**15, r=8, p=1).derive(password.encode()))


def seal(text, password):
    if not isinstance(text, str) or len(text) > 20000:
        raise ValueError('Note exceeds 20,000 characters')
    salt = os.urandom(16)
    return b'RRV1' + salt + Fernet(key_for(password, salt)).encrypt(text.encode())


def unseal(data, password):
    if len(data) > 150000 or len(data) < 21 or data[:4] != b'RRV1':
        raise ValueError('Invalid encrypted note')
    try:
        return Fernet(key_for(password, data[4:20])).decrypt(data[20:]).decode()
    except (InvalidToken, UnicodeError) as exc:
        raise ValueError('Wrong passphrase or damaged note') from exc


class Ascension:
    def __init__(self, foundation):
        self.db = foundation.db
        self.db.executescript('''CREATE TABLE IF NOT EXISTS release_planner(
            id TEXT PRIMARY KEY, profile TEXT NOT NULL REFERENCES profiles(id),
            kind TEXT NOT NULL, title TEXT NOT NULL, day TEXT NOT NULL, url TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS secure_notes(
            id TEXT PRIMARY KEY, profile TEXT NOT NULL REFERENCES profiles(id), payload BLOB NOT NULL);
            CREATE TABLE IF NOT EXISTS recovery_tabs(
            profile TEXT PRIMARY KEY REFERENCES profiles(id), urls TEXT NOT NULL);''')

    def schedule(self, profile, kind, title, day, url):
        if kind not in ('Gaming', 'Anime'):
            raise ValueError('Invalid category')
        day = date.fromisoformat(day).isoformat()
        ident = uuid4().hex
        with self.db:
            self.db.execute('INSERT INTO release_planner VALUES (?,?,?,?,?,?)',
                            (ident, profile, kind, clean(title,160,True), day, web_url(url)))
        return ident

    def releases(self, profile, kind):
        return self.db.execute('SELECT id,title,day,url FROM release_planner WHERE profile=? AND kind=? ORDER BY day,title', (profile,kind)).fetchall()

    def remove_release(self, profile, ident):
        with self.db:
            self.db.execute('DELETE FROM release_planner WHERE profile=? AND id=?',(profile,ident))

    def save_note(self, profile, text, password):
        ident = uuid4().hex
        payload = seal(text,password)
        with self.db:
            self.db.execute('INSERT INTO secure_notes VALUES (?,?,?)',(ident,profile,payload))
        return ident

    def notes(self, profile):
        return [r[0] for r in self.db.execute('SELECT id FROM secure_notes WHERE profile=? ORDER BY id',(profile,))]

    def read_note(self, profile, ident, password):
        row = self.db.execute('SELECT payload FROM secure_notes WHERE profile=? AND id=?',(profile,ident)).fetchone()
        if not row:
            raise ValueError('Note not found')
        return unseal(row[0],password)

    def delete_note(self, profile, ident):
        with self.db:
            self.db.execute('DELETE FROM secure_notes WHERE profile=? AND id=?',(profile,ident))

    def checkpoint(self, profile, urls):
        if len(urls)>30:
            raise ValueError('Recovery supports up to 30 tabs')
        data=json.dumps([web_url(u) for u in urls])
        with self.db:
            self.db.execute('INSERT OR REPLACE INTO recovery_tabs VALUES (?,?)',(profile,data))

    def recover(self, profile):
        row=self.db.execute('SELECT urls FROM recovery_tabs WHERE profile=?',(profile,)).fetchone()
        return [web_url(u) for u in json.loads(row[0])] if row else []


def storage_report(folder):
    import shutil
    stats=shutil.disk_usage(Path(folder))
    return {'logical_cpus':os.cpu_count(), 'disk_free_mib':stats.free//2**20,
            'disk_total_mib':stats.total//2**20, 'sample_time':int(time.time())}
