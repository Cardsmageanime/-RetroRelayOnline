"""Local service organization, explicit TLS authentication and download safety."""
import ssl
import smtplib
import imaplib
import hashlib
from pathlib import Path
from fusion import clean

class Vanguard:
    def __init__(self, foundation):
        self.db=foundation.db
        self.db.execute('''CREATE TABLE IF NOT EXISTS vanguard_progress(
            item TEXT PRIMARY KEY REFERENCES fusion_library(id) ON DELETE CASCADE,
            amount INTEGER NOT NULL, target INTEGER NOT NULL)''')
        self.db.commit()

    def progress(self, profile, item, amount, target):
        if type(amount) is not int or type(target) is not int or not 0<=amount<=target<=1000000 or target==0:
            raise ValueError('Invalid progress or target')
        with self.db:
            if not self.db.execute('SELECT 1 FROM fusion_library WHERE profile=? AND id=?',(profile,item)).fetchone():
                raise ValueError('Item not found')
            self.db.execute('INSERT OR REPLACE INTO vanguard_progress VALUES (?,?,?)',(item,amount,target))

    def items(self, profile, kind):
        if kind not in ('Gaming','Anime'): raise ValueError('Unknown category')
        return self.db.execute('''SELECT l.id,l.title,COALESCE(p.amount,0),COALESCE(p.target,100)
            FROM fusion_library l LEFT JOIN vanguard_progress p ON p.item=l.id
            WHERE l.profile=? AND l.kind=? ORDER BY l.title COLLATE NOCASE''',(profile,kind)).fetchall()


def authenticate(host, port, protocol, mode, username, password):
    """Explicit authentication only; no sending, mailbox reads or stored secrets."""
    if not isinstance(host,str) or not host or any(c.isspace() or c in '/\\@:' for c in host): raise ValueError('Invalid hostname')
    if type(port) is not int or not 1<=port<=65535: raise ValueError('Invalid port')
    if protocol not in ('IMAP','SMTP') or mode not in ('Implicit TLS','STARTTLS') or (protocol=='IMAP' and mode!='Implicit TLS'): raise ValueError('Invalid protocol or TLS mode')
    for value in (username,password):
        if not isinstance(value,str) or not value or len(value)>1024 or any(c in value for c in '\r\n\x00'): raise ValueError('Invalid credentials')
    ctx=ssl.create_default_context(); ctx.minimum_version=ssl.TLSVersion.TLSv1_2
    if protocol=='IMAP':
        conn=imaplib.IMAP4_SSL(host,port,ssl_context=ctx,timeout=8)
        try:
            status,_=conn.login(username,password)
            if status!='OK': raise RuntimeError('Authentication rejected')
        finally: conn.shutdown()
    else:
        conn=smtplib.SMTP_SSL(host,port,timeout=8,context=ctx) if mode=='Implicit TLS' else smtplib.SMTP(host,port,timeout=8)
        try:
            if mode=='STARTTLS':
                conn.ehlo()
                if not conn.has_extn('starttls'): raise RuntimeError('STARTTLS unavailable')
                conn.starttls(context=ctx); conn.ehlo()
            conn.login(username,password)
        finally: conn.close()
    return 'Authentication succeeded; no messages accessed or sent.'


def sha256_file(path):
    path=Path(path)
    if not path.is_file(): raise ValueError('Choose a regular file')
    digest=hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda:stream.read(1024*1024),b''): digest.update(chunk)
    return digest.hexdigest()


def download_summary(entries, profile):
    rows=[e for e in entries if e.get('profile')==profile]
    return len(rows),sum(max(0,int(e.get('received',0))) for e in rows)
