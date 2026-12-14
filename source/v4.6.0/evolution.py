"""Local discovery shortcuts, wallpaper positioning, mail TLS settings and tab tools."""
from urllib.parse import urlsplit
from uuid import uuid4
from fusion import clean, web_url

POSITIONS = {'Center':'center', 'Top':'center top', 'Bottom':'center bottom', 'Left':'left center', 'Right':'right center'}

class Evolution:
    def __init__(self, foundation):
        self.db = foundation.db
        self.db.executescript('''CREATE TABLE IF NOT EXISTS evolution_links(
            id TEXT PRIMARY KEY, profile TEXT NOT NULL REFERENCES profiles(id),
            kind TEXT NOT NULL, title TEXT NOT NULL, url TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS evolution_mail_tls(
            account TEXT PRIMARY KEY REFERENCES nexus_accounts(id) ON DELETE CASCADE,
            imap_port INTEGER NOT NULL, smtp_port INTEGER NOT NULL, smtp_mode TEXT NOT NULL);''')

    def add_link(self, profile, kind, title, url):
        if kind not in ('Gaming','Anime'): raise ValueError('Invalid category')
        url = web_url(url)
        if urlsplit(url).scheme != 'https': raise ValueError('HTTPS required')
        ident = uuid4().hex
        with self.db:
            self.db.execute('INSERT INTO evolution_links VALUES (?,?,?,?,?)', (ident, profile, kind, clean(title,100,True), url))
        return ident

    def links(self, profile, kind):
        return self.db.execute('SELECT id,title,url FROM evolution_links WHERE profile=? AND kind=? ORDER BY title COLLATE NOCASE',(profile,kind)).fetchall()

    def remove_link(self, profile, ident):
        with self.db:
            self.db.execute('DELETE FROM evolution_links WHERE profile=? AND id=?',(profile,ident))

    def set_tls(self, profile, account, imap_port, smtp_port, mode):
        if mode not in ('Implicit TLS','STARTTLS'): raise ValueError('Choose a TLS mode')
        if any(type(p) is not int or not 1 <= p <= 65535 for p in (imap_port,smtp_port)):
            raise ValueError('Invalid port')
        if not self.db.execute('SELECT 1 FROM nexus_accounts WHERE id=? AND profile=?',(account,profile)).fetchone():
            raise ValueError('Account not found')
        with self.db:
            self.db.execute('INSERT OR REPLACE INTO evolution_mail_tls VALUES (?,?,?,?)',(account,imap_port,smtp_port,mode))

    def tls(self, profile, account):
        row = self.db.execute('''SELECT t.imap_port,t.smtp_port,t.smtp_mode FROM nexus_accounts a
            LEFT JOIN evolution_mail_tls t ON a.id=t.account WHERE a.profile=? AND a.id=?''',(profile,account)).fetchone()
        if row is None: raise ValueError('Account not found')
        return row if row[0] is not None else (993,465,'Implicit TLS')


def safe_reopen(url, private, mail):
    if private or mail: return None
    try: return web_url(url)
    except (ValueError, TypeError): return None


def remember_closed(stack, url, private, mail):
    value = safe_reopen(url,private,mail)
    if value:
        stack.append(value)
        del stack[:-20]


def position_css(position):
    if position not in POSITIONS: raise ValueError('Unknown wallpaper position')
    return 'background-position:'+POSITIONS[position]+';'
