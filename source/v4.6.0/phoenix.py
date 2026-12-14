"""Phoenix collection reviews, local palette choices and secure mail probes."""
import ssl
import smtplib
import imaplib
from urllib.parse import urlsplit
from fusion import clean, web_url

class Phoenix:
    def __init__(self, foundation):
        self.db = foundation.db
        self.db.execute('''CREATE TABLE IF NOT EXISTS phoenix_reviews(
            item TEXT PRIMARY KEY REFERENCES fusion_library(id) ON DELETE CASCADE,
            rating INTEGER NOT NULL CHECK(rating BETWEEN 0 AND 5), notes TEXT NOT NULL)''')
        self.db.commit()

    def review(self, profile, item, rating, notes):
        if type(rating) is not int or not 0 <= rating <= 5:
            raise ValueError('Rating must be 0 through 5')
        notes = clean(notes, 2000)
        with self.db:
            if not self.db.execute('SELECT 1 FROM fusion_library WHERE id=? AND profile=?',(item,profile)).fetchone():
                raise ValueError('Collection item not found')
            self.db.execute('INSERT OR REPLACE INTO phoenix_reviews VALUES (?,?,?)',(item,rating,notes))

    def reviews(self, profile, kind):
        if kind not in ('Gaming','Anime'): raise ValueError('Unknown collection')
        return self.db.execute('''SELECT l.id,l.title,l.url,COALESCE(r.rating,0),COALESCE(r.notes,'')
            FROM fusion_library l LEFT JOIN phoenix_reviews r ON l.id=r.item
            WHERE l.profile=? AND l.kind=? ORDER BY l.title COLLATE NOCASE''',(profile,kind)).fetchall()


def probe_mail(host, port, protocol, mode='Implicit TLS'):
    """Explicit connection check only: no credentials, mailbox access or messages."""
    if not isinstance(host,str) or not host or any(c.isspace() or c in '/\\@:' for c in host):
        raise ValueError('Invalid server hostname')
    if type(port) is not int or not 1 <= port <= 65535:
        raise ValueError('Invalid port')
    if protocol not in ('IMAP','SMTP') or mode not in ('Implicit TLS','STARTTLS') or (protocol=='IMAP' and mode!='Implicit TLS'):
        raise ValueError('Invalid TLS protocol or mode')
    context = ssl.create_default_context()
    context.minimum_version = ssl.TLSVersion.TLSv1_2
    if protocol == 'IMAP':
        conn = imaplib.IMAP4_SSL(host,port,ssl_context=context,timeout=8)
        try: return 'IMAP TLS connection established; no login performed.'
        finally: conn.shutdown()
    if mode == 'Implicit TLS':
        conn = smtplib.SMTP_SSL(host,port,timeout=8,context=context)
    else:
        conn = smtplib.SMTP(host,port,timeout=8)
    try:
        if mode == 'STARTTLS':
            conn.ehlo()
            if not conn.has_extn('starttls'): raise RuntimeError('Server does not advertise STARTTLS')
            conn.starttls(context=context)
        return 'SMTP TLS connection established; no login or message sent.'
    finally: conn.close()


def duplicate_url(url, private, mail):
    if private or mail: return None
    try: return web_url(url)
    except (ValueError,TypeError): return None


def storage_summary(db, profile):
    return {name: db.execute(f'SELECT COUNT(*) FROM {table} WHERE profile=?',(profile,)).fetchone()[0]
            for name,table in [('Library items','fusion_library'),('Drafts','fusion_drafts'),('Saved sessions','fusion_sessions'),('Encrypted files','nexus_files'),('Mail settings','nexus_accounts')]}
