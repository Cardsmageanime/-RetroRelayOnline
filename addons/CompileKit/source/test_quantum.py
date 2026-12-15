import unittest,tempfile,json
from pathlib import Path
from foundation import Foundation
from fusion import Fusion
from quantum import Quantum,eligible_tabs,LIMIT
from themes import PALETTES

class QuantumTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.root=Path(self.tmp.name)
        self.f=Foundation(self.root/'db'); self.lib=Fusion(self.f); self.q=Quantum(self.f); self.other=self.f.create('Other')
        self.path=self.root/'collection.json'
    def tearDown(self):self.f.close();self.tmp.cleanup()
    def game(self,profile='default'):return self.lib.add(profile,'Gaming','Game','https://example.com/game','Active')
    def data(self,rows):self.path.write_text(json.dumps({'format':'retro-relay-collection-1','items':rows}),encoding='utf-8')
    def test_task(self):
        ident=self.q.add_task('default','Play'); self.q.finish('default',ident,True);self.assertEqual(self.q.tasks('default'),[(ident,'Play',1)]);self.q.finish('default',ident,False);self.assertEqual(self.q.tasks('default')[0][2],0)
    def test_task_remove(self):
        ident=self.q.add_task('default','Read');self.q.remove('default',ident);self.assertEqual(self.q.tasks('default'),[])
    def test_task_isolation(self):
        ident=self.q.add_task('default','Play');self.assertEqual(self.q.tasks(self.other),[]);self.assertRaises(ValueError,self.q.finish,self.other,ident,True);self.assertRaises(ValueError,self.q.remove,self.other,ident)
    def test_task_validation(self):
        self.assertRaises(ValueError,self.q.add_task,'default',' ');self.assertRaises(ValueError,self.q.finish,'default','missing',1)
    def test_collection_roundtrip(self):
        self.game();self.lib.add('default','Anime','Show','https://example.org','Planned');self.assertEqual(self.q.export_collection('default',self.path),2);self.assertEqual(self.q.import_collection(self.other,self.path),2);self.assertEqual(self.q.import_collection(self.other,self.path),0)
    def test_export_isolation(self):
        self.game(self.other);self.lib.draft('default','x@example.com','private','secret');self.assertEqual(self.q.export_collection('default',self.path),0);self.assertNotIn('secret',self.path.read_text());self.assertRaises(FileExistsError,self.q.export_collection,'default',self.path)
    def test_import_atomic(self):
        self.data([['Gaming','Game','https://example.com','Active'],['Anime','Bad','file:///etc/passwd','Active']]);self.assertRaises(ValueError,self.q.import_collection,'default',self.path);self.assertEqual(self.lib.library('default','Gaming'),[])
    def test_import_limit(self):
        self.path.write_bytes(b'x'*(LIMIT+1));self.assertRaises(ValueError,self.q.import_collection,'default',self.path)
    def test_import_schema(self):
        for rows in ([['Gaming','Game','https://example.com','Bad']], [['Bad','Game','https://example.com','Active']], [None], [['Anime','Show','https://user:pw@example.com','Active']]):
            self.data(rows);self.assertRaises(ValueError,self.q.import_collection,'default',self.path)
    def test_duplicate_preserves_status(self):
        self.game();self.data([['Gaming','Game','https://example.com/game','Completed']]);self.assertEqual(self.q.import_collection('default',self.path),0);self.assertEqual(self.lib.library('default','Gaming')[0][3],'Active')
    def test_summary(self):
        self.game();self.q.add_task('default','Play');self.assertEqual(self.q.summary('default'),{'Library':1,'Drafts':0,'Tasks':1,'Sessions':0,'Open tasks':1});self.assertEqual(self.q.summary(self.other)['Tasks'],0)
    def test_candidates(self):self.assertEqual(eligible_tabs([{}, {'private':True},{'mail':True},{'loading':True},{'audible':True},{}],0),[5])
    def test_palettes(self):self.assertIn('Quantum Indigo',PALETTES);self.assertIn('Anime Lotus',PALETTES)
