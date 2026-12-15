"""Portable encrypted workspace exchange and offline release verification.
No network sync, executable extensions, or automatic installation.
"""
import os
import json
import hashlib
from pathlib import Path
from uuid import uuid4
from urllib.parse import urlsplit
from cryptography.fernet import Fernet, InvalidToken
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
from cryptography.exceptions import InvalidSignature
from ascension import key_for
from fusion import clean, web_url
from quantum import KINDS, STATES

MAX_PLAIN = 1024 * 1024
MAX_TOKEN = 1500000
MAGIC = b'RRE1'


def bounded_read(path, limit):
    with Path(path).open('rb') as stream:
        data = stream.read(limit + 1)
    if len(data) > limit:
        raise ValueError('File exceeds size limit')
    return data


def encrypt_snapshot(data, password):
    raw = json.dumps(data, ensure_ascii=False, separators=(',', ':')).encode('utf-8')
    if len(raw) > MAX_PLAIN:
        raise ValueError('Snapshot exceeds 1 MiB')
    salt = os.urandom(16)
    return MAGIC + salt + Fernet(key_for(password, salt)).encrypt(raw)


def decrypt_snapshot(blob, password):
    if not isinstance(blob, bytes) or len(blob) > MAX_TOKEN or len(blob) < 21 or blob[:4] != MAGIC:
        raise ValueError('Invalid encrypted snapshot')
    try:
        raw = Fernet(key_for(password, blob[4:20])).decrypt(blob[20:])
        if len(raw) > MAX_PLAIN:
            raise ValueError('Snapshot exceeds 1 MiB')
        return json.loads(raw)
    except (InvalidToken, UnicodeError, RecursionError) as exc:
        raise ValueError('Wrong passphrase or invalid snapshot') from exc


def validate_snapshot(data):
    if not isinstance(data, dict) or set(data) != {'format', 'library', 'tasks'} or data['format'] != 'retro-relay-eternity-1':
        raise ValueError('Unsupported snapshot schema')
    library, tasks = data['library'], data['tasks']
    if not isinstance(library, list) or not isinstance(tasks, list) or len(library) > 1000 or len(tasks) > 500:
        raise ValueError('Invalid snapshot collections')
    result, todo = [], []
    for row in library:
        if not isinstance(row, list) or len(row) != 4 or row[0] not in KINDS or row[3] not in STATES:
            raise ValueError('Invalid library entry')
        result.append((row[0], clean(row[1], 160, True), web_url(row[2]), row[3]))
    for row in tasks:
        if not isinstance(row, list) or len(row) != 2 or type(row[1]) is not int or row[1] not in (0, 1):
            raise ValueError('Invalid task entry')
        todo.append((clean(row[0], 160, True), row[1]))
    return result, todo


def verify_release(path, manifest_path, signature_path, public_key_hex):
    """Verify exact manifest bytes with a separately trusted raw Ed25519 key.
    Return metadata only; never execute or extract a package.
    """
    raw = bounded_read(manifest_path, 16384)
    signature = bounded_read(signature_path, 64)
    try:
        if len(public_key_hex) != 64 or len(signature) != 64:
            raise ValueError('Expected 32-byte hex key and 64-byte raw signature')
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(public_key_hex)).verify(signature, raw)
    except (InvalidSignature, ValueError, TypeError) as exc:
        raise ValueError('Manifest signature verification failed') from exc
    data = json.loads(raw)
    if not isinstance(data, dict) or set(data) != {'format', 'filename', 'version', 'size', 'sha256'} or data['format'] != 'retro-relay-release-1':
        raise ValueError('Invalid signed manifest')
    if data['filename'] != Path(path).name or type(data['size']) is not int or not 0 <= data['size'] <= 2**31:
        raise ValueError('Package name or size invalid')
    version = clean(data['version'], 40, True)
    expected = data['sha256']
    if not isinstance(expected, str) or len(expected) != 64 or any(c not in '0123456789abcdef' for c in expected):
        raise ValueError('Invalid SHA-256 digest')
    digest = hashlib.sha256()
    size = 0
    with Path(path).open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            size += len(chunk)
            if size > data['size']:
                raise ValueError('Package exceeds signed size')
            digest.update(chunk)
    if size != data['size'] or digest.hexdigest() != expected:
        raise ValueError('Package does not match signed manifest')
    return version


class Eternity:
    def __init__(self, foundation):
        self.db = foundation.db
        self.db.execute('''CREATE TABLE IF NOT EXISTS eternity_shortcuts(
            id TEXT PRIMARY KEY, profile TEXT NOT NULL REFERENCES profiles(id),
            title TEXT NOT NULL, url TEXT NOT NULL, UNIQUE(profile,title))''')
        self.db.commit()

    def add_shortcut(self, profile, title, url):
        title, url = clean(title, 80, True), web_url(url)
        if urlsplit(url).scheme != 'https':
            raise ValueError('Shortcuts require HTTPS')
        ident = uuid4().hex
        with self.db:
            self.db.execute('INSERT INTO eternity_shortcuts VALUES (?,?,?,?)', (ident, profile, title, url))
        return ident

    def shortcuts(self, profile):
        return self.db.execute('SELECT id,title,url FROM eternity_shortcuts WHERE profile=? ORDER BY title LIMIT 200', (profile,)).fetchall()

    def remove_shortcut(self, profile, ident):
        with self.db:
            if self.db.execute('DELETE FROM eternity_shortcuts WHERE profile=? AND id=?', (profile, ident)).rowcount != 1:
                raise ValueError('Shortcut not found')

    def export(self, profile, path, password):
        library = self.db.execute('SELECT kind,title,url,status FROM fusion_library WHERE profile=? ORDER BY id LIMIT 1001', (profile,)).fetchall()
        tasks = self.db.execute('SELECT title,done FROM quantum_tasks WHERE profile=? ORDER BY id LIMIT 501', (profile,)).fetchall()
        data = {'format': 'retro-relay-eternity-1', 'library': [list(r) for r in library], 'tasks': [list(r) for r in tasks]}
        validate_snapshot(data)
        blob = encrypt_snapshot(data, password)
        with Path(path).open('xb') as stream:
            stream.write(blob)
        return len(library), len(tasks)

    def import_(self, profile, path, password):
        library, tasks = validate_snapshot(decrypt_snapshot(bounded_read(path, MAX_TOKEN), password))
        added = [0, 0]
        with self.db:
            for kind, title, url, status in library:
                if not self.db.execute('SELECT 1 FROM fusion_library WHERE profile=? AND kind=? AND title=? AND url=?', (profile, kind, title, url)).fetchone():
                    self.db.execute('INSERT INTO fusion_library VALUES (?,?,?,?,?,?)', (uuid4().hex, profile, kind, title, url, status))
                    added[0] += 1
            for title, done in tasks:
                if not self.db.execute('SELECT 1 FROM quantum_tasks WHERE profile=? AND title=?', (profile, title)).fetchone():
                    self.db.execute('INSERT INTO quantum_tasks VALUES (?,?,?,?)', (uuid4().hex, profile, title, done))
                    added[1] += 1
        return tuple(added)
