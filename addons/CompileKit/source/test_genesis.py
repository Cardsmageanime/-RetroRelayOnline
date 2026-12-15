import unittest,tempfile,sqlite3
from pathlib import Path
from contextlib import closing
from foundation import Foundation
from fusion import Fusion
from genesis import export_database,recover_database,inspect_database,rename_workspace,release_order

class GenesisTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name);self.f=Foundation(self.root/'live.sqlite');self.lib=Fusion(self.f);self.p=self.root/'backup.rrg';self.out=self.root/'recovered.sqlite';self.pw='a long backup password';self.other=self.f.create('Other')
    def tearDown(self):self.f.close();self.tmp.cleanup()
    def backup(self):return export_database(self.f.db,self.p,self.pw)
    def test_roundtrip(self):
        self.lib.draft(self.other,'x@example.com','Private','Secret');size=self.backup();self.assertNotIn(b'Secret',self.p.read_bytes());self.assertEqual(recover_database(self.p,self.out,self.pw),size)
        with closing(sqlite3.connect(self.out)) as db:self.assertEqual(db.execute('SELECT body FROM fusion_drafts').fetchone(),('Secret',));self.assertEqual(db.execute('SELECT count(*) FROM profiles').fetchone(),(2,))
    def test_wrong_password(self):
        self.backup();self.assertRaises(ValueError,recover_database,self.p,self.out,'incorrect password');self.assertFalse(self.out.exists())
    def test_tamper(self):
        self.backup();b=bytearray(self.p.read_bytes());b[40]^=1;self.p.write_bytes(b);self.assertRaises(ValueError,recover_database,self.p,self.out,self.pw);self.assertFalse(self.out.exists())
    def test_export_no_overwrite(self):
        self.p.write_bytes(b'keep');self.assertRaises(FileExistsError,self.backup);self.assertEqual(self.p.read_bytes(),b'keep')
    def test_recover_no_overwrite(self):
        self.backup();self.out.write_bytes(b'keep');self.assertRaises(FileExistsError,recover_database,self.p,self.out,self.pw);self.assertEqual(self.out.read_bytes(),b'keep')
    def test_live_protected(self):
        self.backup();self.assertRaises(FileExistsError,recover_database,self.p,self.f.path,self.pw);self.assertEqual(self.f.active(),'default')
    def test_invalid_database(self):self.assertRaises(ValueError,inspect_database,b'bad')
    def test_unrelated_database(self):
        with closing(sqlite3.connect(':memory:')) as db:db.execute('CREATE TABLE unrelated(x)');self.assertRaises(ValueError,inspect_database,db.serialize())
    def test_pending(self):
        self.f.db.execute("INSERT INTO app_state VALUES ('test','value')");self.assertRaises(ValueError,self.backup);self.f.db.rollback()
    def test_rename(self):
        rename_workspace(self.f,self.other,'Renamed');self.assertEqual(dict(self.f.profiles())[self.other],'Renamed');self.assertEqual(dict(self.f.profiles())['default'],'Default')
    def test_rename_invalid(self):
        for name in ('','Default','x\n'): # trailing newline is stripped; use internal newline instead
            if name=='x\n':name='x\ny'
            self.assertRaises(ValueError,rename_workspace,self.f,self.other,name)
    def test_order(self):
        self.assertEqual(release_order('16.10.0','16.1.0'),'newer');self.assertEqual(release_order('14.1.0','16.1.0'),'older');self.assertEqual(release_order('16.1.0','16.1.0'),'same')
    def test_invalid_order(self):
        for v in ('16.1','16.1.0-beta','016.1.0'):self.assertRaises(ValueError,release_order,v,'16.1.0')
    def test_palettes(self):
        from themes import PALETTES
        self.assertIn('Genesis Emerald',PALETTES);self.assertIn('Anime Nebula',PALETTES)
