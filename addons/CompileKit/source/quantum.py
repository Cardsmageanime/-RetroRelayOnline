"""Workspace productivity and portable collections; no credentials or browser history."""
import json
from pathlib import Path
from uuid import uuid4
from fusion import clean, web_url

LIMIT = 1024 * 1024
KINDS = ('Gaming', 'Anime')
STATES = ('Planned', 'Active', 'Completed')

class Quantum:
    def __init__(self, foundation):
        self.db = foundation.db
        self.db.execute('''CREATE TABLE IF NOT EXISTS quantum_tasks(
            id TEXT PRIMARY KEY, profile TEXT NOT NULL REFERENCES profiles(id),
            title TEXT NOT NULL, done INTEGER NOT NULL CHECK(done IN (0,1)))''')
        self.db.commit()

    def add_task(self, profile, title):
        ident = uuid4().hex
        with self.db:
            self.db.execute('INSERT INTO quantum_tasks VALUES (?,?,?,0)', (ident, profile, clean(title, 160, True)))
        return ident

    def tasks(self, profile):
        return self.db.execute('SELECT id,title,done FROM quantum_tasks WHERE profile=? ORDER BY done,title,id LIMIT 500', (profile,)).fetchall()

    def finish(self, profile, ident, done):
        if type(done) is not bool:
            raise ValueError('Expected a boolean')
        with self.db:
            if self.db.execute('UPDATE quantum_tasks SET done=? WHERE profile=? AND id=?', (int(done), profile, ident)).rowcount != 1:
                raise ValueError('Task not found')

    def remove(self, profile, ident):
        with self.db:
            if self.db.execute('DELETE FROM quantum_tasks WHERE profile=? AND id=?', (profile, ident)).rowcount != 1:
                raise ValueError('Task not found')

    def export_collection(self, profile, path):
        rows = self.db.execute('SELECT kind,title,url,status FROM fusion_library WHERE profile=? ORDER BY kind,title,id LIMIT 1001', (profile,)).fetchall()
        if len(rows) > 1000:
            raise ValueError('Collection exceeds 1000 entries')
        data = json.dumps({'format':'retro-relay-collection-1','items':rows}, ensure_ascii=False).encode('utf-8')
        if len(data) > LIMIT:
            raise ValueError('Export exceeds 1 MiB')
        with Path(path).open('xb') as stream:
            stream.write(data)
        return len(rows)

    def import_collection(self, profile, path):
        with Path(path).open('rb') as stream:
            raw = stream.read(LIMIT+1)
        if len(raw)>LIMIT:
            raise ValueError('Import exceeds 1 MiB')
        data = json.loads(raw)
        if not isinstance(data,dict) or data.get('format')!='retro-relay-collection-1' or not isinstance(data.get('items'),list) or len(data['items'])>1000:
            raise ValueError('Invalid collection format')
        validated=[]
        for row in data['items']:
            if not isinstance(row,list) or len(row)!=4:
                raise ValueError('Invalid collection entry')
            kind,title,url,status=row
            if kind not in KINDS or status not in STATES:
                raise ValueError('Invalid collection category or status')
            validated.append((kind,clean(title,160,True),web_url(url),status))
        # Validate the entire document before a single transactional write.
        added=0
        with self.db:
            for kind,title,url,status in validated:
                if self.db.execute('SELECT 1 FROM fusion_library WHERE profile=? AND kind=? AND title=? AND url=?',(profile,kind,title,url)).fetchone():
                    continue
                self.db.execute('INSERT INTO fusion_library VALUES (?,?,?,?,?,?)',(uuid4().hex,profile,kind,title,url,status))
                added+=1
        return added

    def summary(self, profile):
        result={}
        for label,table in [('Library','fusion_library'),('Drafts','fusion_drafts'),('Tasks','quantum_tasks'),('Sessions','fusion_sessions')]:
            result[label]=self.db.execute(f'SELECT COUNT(*) FROM {table} WHERE profile=?',(profile,)).fetchone()[0]
        result['Open tasks']=self.db.execute('SELECT COUNT(*) FROM quantum_tasks WHERE profile=? AND done=0',(profile,)).fetchone()[0]
        return result


def eligible_tabs(tabs, active):
    """Only regular inactive tabs are candidates; Qt lifecycle checks still apply."""
    return [i for i,t in enumerate(tabs) if i!=active and not t.get('private') and not t.get('mail') and not t.get('loading') and not t.get('audible')]
