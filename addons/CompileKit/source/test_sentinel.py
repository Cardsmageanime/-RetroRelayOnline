import unittest,tempfile,hashlib
from pathlib import Path
from datetime import date
from foundation import Foundation
from fusion import Fusion
from ascension import Ascension
from sentinel import Sentinel,compare_hash,link_warnings
from themes import PALETTES
class SentinelTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.f=Foundation(Path(self.tmp.name)/'db');self.lib=Fusion(self.f);self.a=Ascension(self.f);self.s=Sentinel(self.f);self.other=self.f.create('Other')
    def tearDown(self):self.f.close();self.tmp.cleanup()
    def release(self,profile='default',day='2026-12-15'):return self.a.schedule(profile,'Gaming','Game',day,'https://example.com')
    def test_search(self):
        self.lib.add('default','Gaming','Dragon','https://example.com','Planned');self.assertEqual(len(self.s.search_library('default','Gaming','DRAGON')),1);self.assertEqual(self.s.search_library(self.other,'Gaming',''),[])
    def test_search_kind(self):self.assertRaises(ValueError,self.s.search_library,'default','Bad','')
    def test_reminder(self):
        ident=self.release();self.release(day='2027-01-01');self.release(self.other);self.assertEqual([r[0] for r in self.s.upcoming('default',date(2026,12,14))],[ident])
    def test_dismiss(self):
        ident=self.release();self.s.dismiss('default',ident);self.assertEqual(self.s.upcoming('default',date(2026,12,14)),[])
    def test_dismiss_isolation(self):self.assertRaises(ValueError,self.s.dismiss,self.other,self.release())
    def test_window(self):self.assertRaises(ValueError,self.s.upcoming,'default',date.today(),91)
    def test_https(self):
        self.assertFalse(self.s.https_only('default'));self.s.set_https_only('default',True);self.assertTrue(self.s.https_only('default'));self.assertFalse(self.s.https_only(self.other));self.s.set_https_only('default',False);self.assertFalse(self.s.https_only('default'))
    def test_https_validation(self):self.assertRaises(ValueError,self.s.set_https_only,'default',1)
    def test_hash(self):
        p=Path(self.tmp.name)/'file';p.write_bytes(b'abc');self.assertTrue(compare_hash(p,hashlib.sha256(b'abc').hexdigest()));self.assertFalse(compare_hash(p,'0'*64));self.assertRaises(ValueError,compare_hash,p,'bad')
    def test_link(self):self.assertEqual(link_warnings('https://example.com'),[]);self.assertIn('Unencrypted HTTP',link_warnings('http://example.com'));self.assertTrue(link_warnings('https://user@example.com'));self.assertTrue(link_warnings('https://xn--example.com'));self.assertTrue(link_warnings('https://example.com:8443'))
    def test_themes(self):self.assertIn('Sentinel Violet',PALETTES);self.assertIn('Anime Sunburst',PALETTES)
