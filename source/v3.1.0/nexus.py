"""Nexus local organization, encrypted file vault and download tracking."""
import os
import re
from pathlib import Path
from uuid import uuid4
from cryptography.fernet import Fernet, InvalidToken
from ascension import key_for
from fusion import clean

MAX_FILE = 5 * 1024 * 1024

class Nexus:
    def __init__(self, foundation):
        self.db = foundation.db
        self.db.executescript('''CREATE TABLE IF NOT EXISTS nexus_tags(
            item TEXT PRIMARY KEY REFERENCES fusion_library(id) ON DELETE CASCADE,
            category TEXT NOT NULL, favorite INTEGER NOT NULL CHECK(favorite IN (0,1)));
            CREATE TABLE IF NOT EXISTS nexus_accounts(id TEXT PRIMARY KEY,
            profile TEXT NOT NULL REFERENCES profiles(id), email TEXT NOT NULL,
            imap TEXT NOT NULL, smtp TEXT NOT NULL, UNIQUE(profile,email));
            CREATE TABLE IF NOT EXISTS nexus_files(id TEXT PRIMARY KEY,
            profile TEXT NOT NULL REFERENCES profiles(id), payload BLOB NOT NULL);''')

    def tag(self, profile, item, category, favorite):
        category = clean(category, 80)
        if not self.db.execute('SELECT 1 FROM fusion_library WHERE id=? AND profile=?', (item,profile)).fetchone():
            raise ValueError('Library item not found')
        with self.db:
            self.db.execute('INSERT OR REPLACE INTO nexus_tags VALUES (?,?,?)', (item,category,int(bool(favorite))))

    def library(self, profile, kind, query='', favorites=False):
        query = clean(query,160).casefold()
        rows = self.db.execute('''SELECT l.id,l.title,l.url,l.status,COALESCE(t.category,''),COALESCE(t.favorite,0)
            FROM fusion_library l LEFT JOIN nexus_tags t ON l.id=t.item
            WHERE l.profile=? AND l.kind=? ORDER BY l.title COLLATE NOCASE''',(profile,kind))
        return [r for r in rows if (not favorites or r[5]) and query in ' '.join((r[1],r[3],r[4])).casefold()]

    def account(self, profile, email, imap, smtp):
        email = clean(email,254,True)
        if not re.fullmatch(r'[^\s@]+@[^\s@]+\.[^\s@]+',email):
            raise ValueError('Enter an email address')
        hosts = [clean(h,253,True).lower() for h in (imap,smtp)]
        if any(not re.fullmatch(r'[a-z0-9](?:[a-z0-9.-]*[a-z0-9])?',h) or '..' in h for h in hosts):
            raise ValueError('Use server hostnames only, without URLs or credentials')
        ident = uuid4().hex
        with self.db:
            self.db.execute('INSERT INTO nexus_accounts VALUES (?,?,?,?,?)',(ident,profile,email,*hosts))
        return ident

    def accounts(self, profile):
        return self.db.execute('SELECT id,email,imap,smtp FROM nexus_accounts WHERE profile=? ORDER BY email',(profile,)).fetchall()

    def remove_account(self, profile, ident):
        with self.db:
            self.db.execute('DELETE FROM nexus_accounts WHERE profile=? AND id=?',(profile,ident))

    def import_file(self, profile, path, password):
        path = Path(path)
        with path.open('rb') as stream:
            data = stream.read(MAX_FILE+1)
        if len(data)>MAX_FILE:
            raise ValueError('File exceeds 5 MiB')
        name = path.name.encode('utf-8')
        if not name or len(name)>1024:
            raise ValueError('Invalid file name')
        salt = os.urandom(16)
        payload = b'RRF1'+salt+Fernet(key_for(password,salt)).encrypt(len(name).to_bytes(2,'big')+name+data)
        ident = uuid4().hex
        with self.db:
            self.db.execute('INSERT INTO nexus_files VALUES (?,?,?)',(ident,profile,payload))
        return ident

    def files(self, profile):
        return [r[0] for r in self.db.execute('SELECT id FROM nexus_files WHERE profile=? ORDER BY id',(profile,))]

    def read_file(self, profile, ident, password):
        row = self.db.execute('SELECT payload FROM nexus_files WHERE profile=? AND id=?',(profile,ident)).fetchone()
        if not row:
            raise ValueError('File not found')
        blob = row[0]
        if not blob.startswith(b'RRF1') or len(blob)>8*1024*1024:
            raise ValueError('Invalid vault file')
        try:
            raw = Fernet(key_for(password,blob[4:20])).decrypt(blob[20:])
            n = int.from_bytes(raw[:2],'big')
            if not 1<=n<=1024 or len(raw)<2+n or len(raw)-2-n>MAX_FILE:
                raise ValueError('Invalid file data')
            return raw[2:2+n].decode('utf-8'),raw[2+n:]
        except (InvalidToken,UnicodeError) as exc:
            raise ValueError('Wrong passphrase or damaged file') from exc

    def remove_file(self, profile, ident):
        with self.db:
            self.db.execute('DELETE FROM nexus_files WHERE profile=? AND id=?',(profile,ident))


def export_file(path, data):
    # Never overwrite an existing file or launch its contents.
    with Path(path).open('xb') as stream:
        stream.write(data)
