"""Encrypted database recovery copies and local workspace maintenance."""
import os
import re
import sqlite3
from contextlib import closing
from pathlib import Path
from cryptography.fernet import Fernet, InvalidToken
from ascension import key_for
from eternity import bounded_read

MAGIC = b'RRG1'
MAX_DB = 32 * 1024 * 1024
MAX_ENCRYPTED = 45 * 1024 * 1024


def inspect_database(raw):
    if not isinstance(raw, bytes) or not 100 <= len(raw) <= MAX_DB or not raw.startswith(b'SQLite format 3\x00'):
        raise ValueError('Invalid database or database exceeds 32 MiB')
    try:
        with closing(sqlite3.connect(':memory:')) as db:
            db.deserialize(raw)
            db.execute('PRAGMA trusted_schema=OFF')
            db.execute('PRAGMA query_only=ON')
            if db.execute('PRAGMA integrity_check(1)').fetchone() != ('ok',):
                raise ValueError('Database integrity check failed')
            tables = {r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
            if not {'profiles','preferences','app_state'} <= tables:
                raise ValueError('Not a Retro Relay workspace database')
            if db.execute('PRAGMA foreign_key_check').fetchone() is not None:
                raise ValueError('Database has broken references')
    except sqlite3.DatabaseError as exc:
        raise ValueError('Invalid workspace database') from exc
    return len(raw)


def export_database(db, destination, password):
    """Snapshot committed data through SQLite backup, without plaintext temp files."""
    if db.in_transaction:
        raise ValueError('Finish pending changes before backup')
    if db.execute('PRAGMA page_count').fetchone()[0] * db.execute('PRAGMA page_size').fetchone()[0] > MAX_DB:
        raise ValueError('Database exceeds 32 MiB')
    with closing(sqlite3.connect(':memory:')) as snapshot:
        db.backup(snapshot)
        raw = snapshot.serialize()
    inspect_database(raw)
    salt = os.urandom(16)
    blob = MAGIC + salt + Fernet(key_for(password, salt)).encrypt(raw)
    with Path(destination).open('xb') as stream:
        stream.write(blob)
    return len(raw)


def decode_database_backup(source, password):
    """Authenticate and inspect a backup in memory without writing plaintext."""
    blob = bounded_read(source, MAX_ENCRYPTED)
    if len(blob) < 21 or blob[:4] != MAGIC:
        raise ValueError('Invalid Genesis backup')
    try:
        raw = Fernet(key_for(password, blob[4:20])).decrypt(blob[20:])
    except InvalidToken as exc:
        raise ValueError('Wrong passphrase or damaged backup') from exc
    inspect_database(raw)
    return raw


def recover_database(source, destination, password):
    """Recover to a NEW plaintext file; never overwrite or activate a live database."""
    raw = decode_database_backup(source, password)
    with Path(destination).open('xb') as stream:
        stream.write(raw)
    return len(raw)


def release_order(version, installed):
    """Compare strict three-part versions; advisory, not automatic rollback enforcement."""
    def parts(value):
        if not isinstance(value, str) or not re.fullmatch(r'(0|[1-9][0-9]{0,5})\.(0|[1-9][0-9]{0,5})\.(0|[1-9][0-9]{0,5})', value):
            raise ValueError('Expected a numeric major.minor.patch version')
        return tuple(map(int, value.split('.')))
    a,b = parts(version),parts(installed)
    return 'newer' if a>b else 'older' if a<b else 'same'


def rename_workspace(foundation, profile, name):
    name = name.strip()
    if not name or len(name)>60 or any(ord(c)<32 for c in name):
        raise ValueError('Choose a name of 1–60 printable characters')
    try:
        with foundation.db:
            if foundation.db.execute('UPDATE profiles SET name=? WHERE id=?',(name,profile)).rowcount != 1:
                raise ValueError('Unknown workspace')
    except sqlite3.IntegrityError as exc:
        raise ValueError('Workspace name already exists') from exc
