"""Local workspace preferences, not authenticated accounts or credential storage."""
import sqlite3
from contextlib import closing
from pathlib import Path
from uuid import uuid4
from diagnostics import PROFILES
from themes import PALETTES
from fusion import SEARCH
from horizon import FITS
from evolution import POSITIONS

class Foundation:
    def __init__(self, path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(self.path)
        self.db.execute('PRAGMA foreign_keys=ON')
        self.db.executescript('''CREATE TABLE IF NOT EXISTS profiles(id TEXT PRIMARY KEY, name TEXT UNIQUE NOT NULL);
        CREATE TABLE IF NOT EXISTS preferences(profile TEXT REFERENCES profiles(id), key TEXT, value TEXT, PRIMARY KEY(profile,key));
        CREATE TABLE IF NOT EXISTS app_state(key TEXT PRIMARY KEY,value TEXT);
        INSERT OR IGNORE INTO profiles VALUES ('default','Default');''')
    def profiles(self):
        return self.db.execute('SELECT id,name FROM profiles ORDER BY name').fetchall()
    def create(self,name):
        name=name.strip()
        if not name or len(name)>60 or any(ord(c)<32 for c in name): raise ValueError('Choose a name of 1–60 printable characters')
        ident=uuid4().hex
        try:
            with self.db: self.db.execute('INSERT INTO profiles VALUES (?,?)',(ident,name))
        except sqlite3.IntegrityError: raise ValueError('Profile name already exists') from None
        return ident
    def active(self):
        row=self.db.execute("SELECT value FROM app_state WHERE key='active'").fetchone()
        return row[0] if row else 'default'
    def activate(self,ident):
        if ident not in dict(self.profiles()): raise ValueError('Unknown profile')
        with self.db: self.db.execute("INSERT OR REPLACE INTO app_state VALUES ('active',?)",(ident,))
    def get(self,ident,key,default=''):
        row=self.db.execute('SELECT value FROM preferences WHERE profile=? AND key=?',(ident,key)).fetchone()
        return row[0] if row else default
    def set(self,ident,key,value):
        if key=='wallpaper_position' and value not in POSITIONS: raise ValueError('Unknown wallpaper position')
        if key=='wallpaper_fit' and value not in FITS: raise ValueError('Unknown wallpaper fit')
        if key=='search' and value not in SEARCH: raise ValueError('Unknown search provider')
        if key=='theme' and value not in PALETTES: raise ValueError('Unknown theme')
        if key=='warnings' and value not in ('on','off'): raise ValueError('Invalid warning preference')
        if key=='performance' and value not in PROFILES: raise ValueError('Unknown performance profile')
        if key=='home' and value not in ('Home','Gaming','Anime'): raise ValueError('Unknown home workspace')
        if key not in ('performance','home','gaming','anime','mail_label','theme','warnings','search','wallpaper_fit','wallpaper_position'): raise ValueError('Unsupported preference')
        if not isinstance(value,str) or len(value)>200 or any(ord(c)<32 for c in value): raise ValueError('Invalid preference')
        with self.db: self.db.execute('INSERT OR REPLACE INTO preferences VALUES (?,?,?)',(ident,key,value))
    def backup(self,folder):
        folder=Path(folder); folder.mkdir(parents=True,exist_ok=True)
        target=folder/f'preferences-{uuid4().hex}.sqlite'
        with closing(sqlite3.connect(target)) as dest: self.db.backup(dest)
        return target
    def close(self): self.db.close()
