"""Local browser persistence and URL policy."""
import sqlite3
from urllib.parse import urlsplit, urlencode
from pathlib import Path

def destination(text):
    text = text.strip()
    if not text:
        return None
    if any(ord(c)<32 for c in text):
        raise ValueError('Control characters are not allowed')
    if '://' in text:
        parsed = urlsplit(text)
        if parsed.scheme not in ('http','https') or not parsed.hostname or parsed.username or parsed.password:
            raise ValueError('Only HTTP(S) addresses without embedded credentials are supported')
        return text
    if ' ' not in text and '.' in text and ':' not in text.split('/')[0]:
        return 'https://' + text
    return 'https://duckduckgo.com/?' + urlencode({'q':text})

class Store:
    def __init__(self, path):
        self.db = sqlite3.connect(path)
        self.db.executescript('CREATE TABLE IF NOT EXISTS bookmarks(url TEXT PRIMARY KEY,title TEXT); CREATE TABLE IF NOT EXISTS history(id INTEGER PRIMARY KEY,url TEXT,title TEXT,visited TEXT DEFAULT CURRENT_TIMESTAMP);')
    def bookmark(self,url,title):
        self.db.execute('INSERT OR REPLACE INTO bookmarks VALUES (?,?)',(url,title)); self.db.commit()
    def visit(self,url,title):
        self.db.execute('INSERT INTO history(url,title) VALUES (?,?)',(url,title)); self.db.commit()
    def entries(self,kind):
        if kind=='bookmarks': return self.db.execute('SELECT title,url FROM bookmarks ORDER BY title').fetchall()
        if kind=='history': return self.db.execute('SELECT title,url FROM history ORDER BY id DESC LIMIT 500').fetchall()
        raise ValueError('Unknown list')
    def clear_history(self):
        self.db.execute('DELETE FROM history'); self.db.commit()
    def close(self): self.db.close()
