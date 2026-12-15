import json
import tempfile
import unittest
from pathlib import Path
from foundation import Foundation
from genesis import export_database
from infinity import VERSION, MANIFEST, digest_file, verify_source, recovery_drill, health_summary

class InfinityTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.file = self.root / 'main.py'
        self.file.write_bytes(b'example')
        self.data = {'format':'rr-source-1','version':VERSION,'files':{'main.py':digest_file(self.file)}}
        self.manifest()
    def tearDown(self):
        self.tmp.cleanup()
    def manifest(self):
        (self.root / MANIFEST).write_text(json.dumps(self.data))
    def test_good(self):
        self.assertEqual(verify_source(self.root, ['main.py']), 1)
    def test_changed(self):
        self.file.write_bytes(b'changed'); self.assertRaises(ValueError, verify_source, self.root)
    def test_missing(self):
        self.file.unlink(); self.assertRaises(ValueError, verify_source, self.root)
    def test_traversal(self):
        self.data['files']['../outside']=self.data['files'].pop('main.py');self.manifest();self.assertRaises(ValueError,verify_source,self.root)
    def test_expected(self):
        self.assertRaises(ValueError,verify_source,self.root,['main.py','other.py'])
    def test_bad_version(self):
        self.data['version']='16.1.0';self.manifest();self.assertRaises(ValueError,verify_source,self.root)
    def test_invalid_metadata(self):
        self.data['files']['main.py']['size']=True;self.manifest();self.assertRaises(ValueError,verify_source,self.root)
    def test_recovery_drill(self):
        f=Foundation(self.root/'live.sqlite')
        try:
            path=self.root/'backup.rrg';pw='a long backup passphrase';size=export_database(f.db,path,pw)
            before=set(self.root.iterdir());self.assertEqual(recovery_drill(path,pw),size);self.assertEqual(before,set(self.root.iterdir()));self.assertEqual(f.active(),'default')
            self.assertRaises(ValueError,recovery_drill,path,'incorrect passphrase')
        finally:f.close()
    def test_health(self):
        f=Foundation(self.root/'live.sqlite')
        try:
            result=health_summary(f.db);self.assertEqual(result['Database quick check'],'OK');self.assertEqual(result['Workspaces'],1);self.assertEqual(result['Library entries'],'Unavailable')
        finally:f.close()
    def test_palettes(self):
        from themes import PALETTES
        self.assertIn('Infinity Obsidian', PALETTES);self.assertIn('Anime Cosmos',PALETTES)
