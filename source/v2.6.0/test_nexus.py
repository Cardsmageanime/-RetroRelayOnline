import tempfile, unittest
from pathlib import Path
from foundation import Foundation
from fusion import Fusion
from nexus import Nexus, export_file, MAX_FILE
from themes import PALETTES

class NexusTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(); self.root=Path(self.temp.name)
        self.base=Foundation(self.root/'db'); self.f=Fusion(self.base); self.n=Nexus(self.base)
        self.other=self.base.create('Other'); self.pw='a strong test phrase'
    def tearDown(self):self.base.close(); self.temp.cleanup()
    def item(self):return self.f.add('default','Gaming','Example Game','https://example.com','Active')
    def file(self):
        p=self.root/'source.txt'; p.write_bytes(b'private example'); return self.n.import_file('default',p,self.pw)
    def test_filter(self):
        i=self.item(); self.n.tag('default',i,'RPG',True)
        self.assertEqual(self.n.library('default','Gaming','rpg',True)[0][0],i)
        self.assertEqual(self.n.library('default','Gaming','missing'),[])
    def test_favorite(self):
        self.item(); self.assertEqual(self.n.library('default','Gaming',favorites=True),[])
    def test_tag_isolation(self):
        i=self.item(); self.assertRaises(ValueError,self.n.tag,self.other,i,'RPG',True)
    def test_tag_cascade(self):
        i=self.item(); self.n.tag('default',i,'RPG',True); self.f.remove('default',i)
        self.assertFalse(self.base.db.execute('SELECT * FROM nexus_tags').fetchall())
    def test_account(self):
        i=self.n.account('default','user@example.com','imap.example.com','smtp.example.com')
        self.assertEqual(self.n.accounts('default')[0][0],i); self.assertFalse(self.n.accounts(self.other))
        self.n.remove_account(self.other,i); self.assertTrue(self.n.accounts('default'))
        self.n.remove_account('default',i); self.assertFalse(self.n.accounts('default'))
    def test_account_validation(self):
        self.assertRaises(ValueError,self.n.account,'default','bad','imap.example.com','smtp.example.com')
        self.assertRaises(ValueError,self.n.account,'default','a@example.com','https://example.com','smtp.example.com')
    def test_file_roundtrip(self):
        i=self.file(); self.assertEqual(self.n.read_file('default',i,self.pw),('source.txt',b'private example'))
        blob=self.base.db.execute('SELECT payload FROM nexus_files').fetchone()[0]
        self.assertNotIn(b'private example',blob); self.assertNotIn(b'source.txt',blob)
    def test_file_wrong_password(self):self.assertRaises(ValueError,self.n.read_file,'default',self.file(),'wrong password here')
    def test_file_isolation(self):
        i=self.file(); self.assertFalse(self.n.files(self.other)); self.assertRaises(ValueError,self.n.read_file,self.other,i,self.pw)
        self.n.remove_file(self.other,i); self.assertIn(i,self.n.files('default'))
    def test_file_limit(self):
        p=self.root/'large'; p.write_bytes(b'x'*(MAX_FILE+1)); self.assertRaises(ValueError,self.n.import_file,'default',p,self.pw)
    def test_file_tamper(self):
        i=self.file(); blob=self.base.db.execute('SELECT payload FROM nexus_files').fetchone()[0]
        with self.base.db:self.base.db.execute('UPDATE nexus_files SET payload=?',(blob[:40]+b'!!!'+blob[43:],))
        self.assertRaises(ValueError,self.n.read_file,'default',i,self.pw)
    def test_export_no_overwrite(self):
        p=self.root/'output'; export_file(p,b'first'); self.assertRaises(FileExistsError,export_file,p,b'second'); self.assertEqual(p.read_bytes(),b'first')
    def test_palettes(self):
        for name in ('Anime Twilight','Anime Sky','Arcade Ember'):
            self.assertIn(name,PALETTES); self.base.set('default','theme',name)
