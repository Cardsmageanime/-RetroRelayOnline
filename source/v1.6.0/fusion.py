"""Local Fusion workspace data; never sends mail or connects external accounts."""
import json
from urllib.parse import urlsplit, urlencode
from uuid import uuid4

DIRECTORY = {
    'Gaming': [('Steam','https://store.steampowered.com/'),('Epic Games','https://store.epicgames.com/'),('GOG','https://www.gog.com/'),('itch.io','https://itch.io/'),('Twitch','https://www.twitch.tv/'),('Kick','https://kick.com/'),('PC Gamer','https://www.pcgamer.com/'),('Steam upcoming','https://store.steampowered.com/explore/upcoming/')],
    'Anime': [('AniList','https://anilist.co/'),('MyAnimeList','https://myanimelist.net/'),('Crunchyroll','https://www.crunchyroll.com/'),('Toei Animation','https://www.toei-animation.com/'),('Aniplex','https://www.aniplex.co.jp/'),('Kyoto Animation','https://www.kyotoanimation.co.jp/'),('VIZ','https://www.viz.com/'),('GKIDS','https://gkids.com/')],
}
SEARCH = {'DuckDuckGo':'https://duckduckgo.com/?','Google':'https://www.google.com/search?','Bing':'https://www.bing.com/search?'}

def web_url(value):
    if not isinstance(value,str) or len(value)>4096 or any(ord(c)<33 for c in value): raise ValueError('Invalid web address')
    p=urlsplit(value)
    if p.scheme not in ('http','https') or not p.hostname or p.username is not None or p.password is not None: raise ValueError('Use HTTP(S) without credentials')
    if p.port is not None and not 1<=p.port<=65535: raise ValueError('Invalid port')
    if p.hostname.lower() in ('localhost','127.0.0.1','::1'): raise ValueError('Local service addresses are excluded')
    return value

def clean(value,limit,required=False):
    if not isinstance(value,str) or len(value)>limit or '\x00' in value or (required and not value.strip()): raise ValueError('Invalid text or length')
    return value.strip()

def search_url(engine, query):
    if engine not in SEARCH: raise ValueError('Unknown search provider')
    return SEARCH[engine]+urlencode({'q':clean(query,4096,True)})

class Fusion:
    def __init__(self, foundation):
        self.db=foundation.db
        self.db.executescript('''CREATE TABLE IF NOT EXISTS fusion_library(id TEXT PRIMARY KEY, profile TEXT NOT NULL REFERENCES profiles(id), kind TEXT NOT NULL, title TEXT NOT NULL, url TEXT NOT NULL, status TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS fusion_drafts(id TEXT PRIMARY KEY, profile TEXT NOT NULL REFERENCES profiles(id), recipient TEXT NOT NULL, subject TEXT NOT NULL, body TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS fusion_sessions(profile TEXT NOT NULL REFERENCES profiles(id), name TEXT NOT NULL, urls TEXT NOT NULL, PRIMARY KEY(profile,name));''')
    def add(self,profile,kind,title,url,status):
        if kind not in DIRECTORY or status not in ('Planned','Active','Completed'): raise ValueError('Invalid category or status')
        ident=uuid4().hex
        with self.db: self.db.execute('INSERT INTO fusion_library VALUES (?,?,?,?,?,?)',(ident,profile,kind,clean(title,160,True),web_url(url),status))
        return ident
    def library(self,profile,kind):
        return self.db.execute('SELECT id,title,url,status FROM fusion_library WHERE profile=? AND kind=? ORDER BY title',(profile,kind)).fetchall()
    def remove(self,profile,ident):
        with self.db: self.db.execute('DELETE FROM fusion_library WHERE profile=? AND id=?',(profile,ident))
    def draft(self,profile,recipient,subject,body,ident=None):
        values=(clean(recipient,320),clean(subject,200),clean(body,20000))
        values=(*values[:2],body)
        with self.db:
            if ident is None:
                ident=uuid4().hex; self.db.execute('INSERT INTO fusion_drafts VALUES (?,?,?,?,?)',(ident,profile,*values))
            elif self.db.execute('UPDATE fusion_drafts SET recipient=?,subject=?,body=? WHERE id=? AND profile=?',(*values,ident,profile)).rowcount!=1: raise ValueError('Draft not found')
        return ident
    def drafts(self,profile):
        return self.db.execute('SELECT id,recipient,subject,body FROM fusion_drafts WHERE profile=? ORDER BY subject',(profile,)).fetchall()
    def delete_draft(self,profile,ident):
        with self.db: self.db.execute('DELETE FROM fusion_drafts WHERE profile=? AND id=?',(profile,ident))
    def save_session(self,profile,name,urls):
        name=clean(name,80,True)
        if not 1<=len(urls)<=30: raise ValueError('Save 1–30 regular web tabs')
        urls=[web_url(u) for u in urls]
        with self.db: self.db.execute('INSERT OR REPLACE INTO fusion_sessions VALUES (?,?,?)',(profile,name,json.dumps(urls)))
    def sessions(self,profile):
        return [(n,json.loads(u)) for n,u in self.db.execute('SELECT name,urls FROM fusion_sessions WHERE profile=? ORDER BY name',(profile,))]
    def delete_session(self,profile,name):
        with self.db: self.db.execute('DELETE FROM fusion_sessions WHERE profile=? AND name=?',(profile,name))
