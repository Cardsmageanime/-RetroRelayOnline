"""Titan local library, security and resource utilities. No automatic network activity."""
import csv, io, re, ssl, smtplib, imaplib, sqlite3, time, os
from pathlib import Path
from contextlib import closing
from urllib.parse import urlsplit
from email.message import EmailMessage
from email import policy
from email.parser import BytesParser
from fusion import clean, web_url

class Titan:
    def __init__(self, foundation):
        self.db=foundation.db
        self.db.executescript('''CREATE TABLE IF NOT EXISTS titan_playtime(item TEXT PRIMARY KEY REFERENCES fusion_library(id) ON DELETE CASCADE, minutes INTEGER NOT NULL);
        CREATE TABLE IF NOT EXISTS titan_blocks(profile TEXT REFERENCES profiles(id),host TEXT,PRIMARY KEY(profile,host));''')
    def add_playtime(self,profile,item,minutes):
        if type(minutes) is not int or not 1<=minutes<=1440: raise ValueError('Enter 1–1440 minutes')
        with self.db:
            if not self.db.execute("SELECT 1 FROM fusion_library WHERE id=? AND profile=? AND kind='Gaming'",(item,profile)).fetchone(): raise ValueError('Game not found')
            self.db.execute('INSERT INTO titan_playtime VALUES (?,?) ON CONFLICT(item) DO UPDATE SET minutes=minutes+excluded.minutes',(item,minutes))
    def games(self,profile):
        return self.db.execute("SELECT l.id,l.title,COALESCE(t.minutes,0) FROM fusion_library l LEFT JOIN titan_playtime t ON l.id=t.item WHERE l.profile=? AND l.kind='Gaming' ORDER BY l.title",(profile,)).fetchall()
    def export_games(self,profile,path):
        with Path(path).open('x',encoding='utf-8-sig',newline='') as f:
            w=csv.writer(f); w.writerow(['Game','Minutes']); w.writerows((safe_cell(title),minutes) for _,title,minutes in self.games(profile))
    def block(self,profile,host):
        with self.db:self.db.execute('INSERT OR IGNORE INTO titan_blocks VALUES (?,?)',(profile,normalize_host(host)))
    def unblock(self,profile,host):
        with self.db:self.db.execute('DELETE FROM titan_blocks WHERE profile=? AND host=?',(profile,normalize_host(host)))
    def blocks(self,profile):
        return [r[0] for r in self.db.execute('SELECT host FROM titan_blocks WHERE profile=? ORDER BY host',(profile,))]
    def blocked(self,profile,url):
        host=urlsplit(url).hostname
        if not host:return False
        host=host.rstrip('.').lower()
        return any(host==h or host.endswith('.'+h) for h in self.blocks(profile))

def safe_cell(value):
    return "'"+value if value.lstrip().startswith(('=','+','-','@')) or value.startswith(('\t','\r','\n')) else value

def normalize_host(host):
    host=host.strip().rstrip('.').lower().encode('idna').decode('ascii')
    if len(host)>253 or not re.fullmatch(r'[a-z0-9-]+(?:\.[a-z0-9-]+)+',host) or any(len(x)>63 or x.startswith('-') or x.endswith('-') for x in host.split('.')):raise ValueError('Enter a domain only')
    return host

def make_message(sender,recipient,subject,body,attachment=None):
    for v in (sender,recipient,subject):
        if not isinstance(v,str) or not v or len(v)>320 or any(c in v for c in '\r\n\x00'):raise ValueError('Invalid header')
    for address in (sender,recipient):
        if not re.fullmatch(r'[^\s@,;<>]+@[^\s@,;<>]+\.[^\s@,;<>]+',address):raise ValueError('One email address required')
    if not isinstance(body,str) or len(body)>20000:raise ValueError('Invalid body')
    msg=EmailMessage(policy=policy.SMTP); msg['From']=sender; msg['To']=recipient; msg['Subject']=subject; msg.set_content(body)
    if attachment:
        p=Path(attachment)
        if not p.is_file():raise ValueError('Choose a regular file')
        with p.open('rb') as f:data=f.read(5*1024*1024+1)
        if len(data)>5*1024*1024:raise ValueError('Attachment exceeds 5 MiB')
        msg.add_attachment(data,maintype='application',subtype='octet-stream',filename=p.name)
    return msg

def send_message(host,port,mode,username,password,message):
    if mode not in ('Implicit TLS','STARTTLS'):raise ValueError('TLS required')
    ctx=ssl.create_default_context(); ctx.minimum_version=ssl.TLSVersion.TLSv1_2
    conn=smtplib.SMTP_SSL(host,port,timeout=8,context=ctx) if mode=='Implicit TLS' else smtplib.SMTP(host,port,timeout=8)
    try:
        if mode=='STARTTLS':
            conn.ehlo()
            if not conn.has_extn('starttls'):raise RuntimeError('STARTTLS unavailable')
            conn.starttls(context=ctx); conn.ehlo()
        conn.login(username,password)
        if conn.send_message(message):raise RuntimeError('Recipient refused')
        return 'Message accepted by SMTP server; delivery is not guaranteed.'
    finally:conn.close()

def inbox_headers(host,port,username,password):
    ctx=ssl.create_default_context(); ctx.minimum_version=ssl.TLSVersion.TLSv1_2
    conn=imaplib.IMAP4_SSL(host,port,ssl_context=ctx,timeout=8)
    try:
        if conn.login(username,password)[0]!='OK' or conn.select('INBOX',readonly=True)[0]!='OK':raise RuntimeError('Inbox unavailable')
        status,data=conn.search(None,'ALL')
        if status!='OK':raise RuntimeError('Search failed')
        rows=[]
        for ident in reversed(data[0].split()[-20:]):
            status,parts=conn.fetch(ident,'(BODY.PEEK[HEADER.FIELDS (FROM SUBJECT DATE)])')
            if status!='OK':continue
            for part in parts:
                if isinstance(part,tuple) and len(part[1])<=65536:
                    msg=BytesParser(policy=policy.default).parsebytes(part[1]); rows.append(' | '.join(str(msg.get(k,''))[:300] for k in ('Date','From','Subject')))
        return '\n'.join(rows) or 'No message headers returned.'
    finally:conn.shutdown()

def inspect_backup(path):
    p=Path(path).resolve()
    if not p.is_file():raise ValueError('Backup not found')
    with closing(sqlite3.connect(p.as_uri()+'?mode=ro',uri=True)) as db:
        if db.execute('PRAGMA quick_check').fetchone()!=('ok',):raise ValueError('Database integrity check failed')
        if not {'profiles','preferences','app_state'} <= {r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}:raise ValueError('Not a workspace backup')
        return 'Backup integrity check passed; no data restored.'

def resources():
    import psutil
    cpu=psutil.cpu_percent(interval=0.5); mem=psutil.virtual_memory(); process=psutil.Process()
    children=process.children(recursive=True); rss=process.memory_info().rss
    for child in children:
        try:rss+=child.memory_info().rss
        except (psutil.NoSuchProcess,psutil.AccessDenied):pass
    return f'System CPU: {cpu:.1f}%\nSystem RAM: {mem.percent:.1f}%\nBrowser process tree RSS: {rss/1048576:.0f} MiB (shared pages may be counted twice)'
