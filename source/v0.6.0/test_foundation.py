import tempfile, unittest, sqlite3
from contextlib import closing
from pathlib import Path
from foundation import Foundation
class FoundationTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.path=Path(self.tmp.name)/'prefs.db'; self.f=Foundation(self.path)
    def tearDown(self): self.f.close(); self.tmp.cleanup()
    def test_default(self): self.assertEqual(self.f.active(),'default')
    def test_create(self):
        ident=self.f.create('Gaming'); self.f.activate(ident); self.assertEqual(self.f.active(),ident)
    def test_duplicate(self):
        with self.assertRaises(ValueError): self.f.create('Default')
    def test_validation(self):
        with self.assertRaises(ValueError): self.f.set('default','performance','Invalid')
        with self.assertRaises(ValueError): self.f.set('default','password','secret')
    def test_isolation(self):
        ident=self.f.create('Anime'); self.f.set(ident,'performance','Gaming'); self.assertEqual(self.f.get('default','performance','Balanced'),'Balanced')
    def test_persistence(self):
        self.f.set('default','home','Anime'); other=Foundation(self.path)
        try: self.assertEqual(other.get('default','home'),'Anime')
        finally: other.close()
    def test_backup(self):
        self.f.set('default','home','Gaming'); target=self.f.backup(Path(self.tmp.name)/'backups')
        with closing(sqlite3.connect(target)) as db: self.assertEqual(db.execute('SELECT value FROM preferences').fetchone()[0],'Gaming')

