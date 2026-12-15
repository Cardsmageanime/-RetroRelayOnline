"""Local release reminders, collection search and integrity verification."""
from datetime import date,timedelta
from urllib.parse import urlsplit
import re,hmac
from fusion import clean,web_url
from vanguard import sha256_file

class Sentinel:
    def __init__(self,foundation):
        self.db=foundation.db
        self.db.executescript('''CREATE TABLE IF NOT EXISTS sentinel_seen(profile TEXT NOT NULL REFERENCES profiles(id), release_id TEXT NOT NULL REFERENCES release_planner(id) ON DELETE CASCADE, PRIMARY KEY(profile,release_id));
        CREATE TABLE IF NOT EXISTS sentinel_https(profile TEXT PRIMARY KEY REFERENCES profiles(id), enabled INTEGER NOT NULL CHECK(enabled IN (0,1)));''')
    def search_library(self,profile,kind,query):
        if kind not in ('Gaming','Anime'):raise ValueError('Invalid collection')
        query=clean(query,160).casefold()
        return [r for r in self.db.execute('SELECT id,title,url,status FROM fusion_library WHERE profile=? AND kind=? ORDER BY title',(profile,kind)) if query in r[1].casefold()][:200]
    def upcoming(self,profile,today=None,days=7):
        today=today or date.today()
        if type(days) is not int or not 0<=days<=90:raise ValueError('Invalid reminder window')
        return self.db.execute('''SELECT r.id,r.kind,r.title,r.day,r.url FROM release_planner r LEFT JOIN sentinel_seen s ON s.profile=r.profile AND s.release_id=r.id WHERE r.profile=? AND r.day BETWEEN ? AND ? AND s.release_id IS NULL ORDER BY r.day,r.title LIMIT 200''',(profile,today.isoformat(),(today+timedelta(days=days)).isoformat())).fetchall()
    def dismiss(self,profile,ident):
        with self.db:
            if not self.db.execute('SELECT 1 FROM release_planner WHERE profile=? AND id=?',(profile,ident)).fetchone():raise ValueError('Release not found')
            self.db.execute('INSERT OR IGNORE INTO sentinel_seen VALUES (?,?)',(profile,ident))
    def https_only(self,profile):
        row=self.db.execute('SELECT enabled FROM sentinel_https WHERE profile=?',(profile,)).fetchone()
        return bool(row and row[0])
    def set_https_only(self,profile,enabled):
        if type(enabled) is not bool:raise ValueError('Expected boolean')
        with self.db:self.db.execute('INSERT OR REPLACE INTO sentinel_https VALUES (?,?)',(profile,int(enabled)))

def compare_hash(path,expected):
    if not isinstance(expected,str) or not re.fullmatch('[0-9a-fA-F]{64}',expected.strip()):raise ValueError('Enter a trusted 64-character SHA-256 digest')
    actual=sha256_file(path)
    return hmac.compare_digest(actual,expected.strip().lower())

def link_warnings(url):
    try:
        p=urlsplit(web_url(url)); host=p.hostname.rstrip('.').lower()
    except (ValueError,TypeError):return ['Invalid or unsupported web URL']
    warnings=[]
    if p.scheme!='https':warnings.append('Unencrypted HTTP')
    if not host.isascii() or any(x.startswith('xn--') for x in host.split('.')):warnings.append('Internationalized domain: verify spelling')
    if len(host.split('.'))>5:warnings.append('Unusually deep subdomain structure')
    if p.port not in (None,80,443):warnings.append('Nonstandard port')
    return warnings
