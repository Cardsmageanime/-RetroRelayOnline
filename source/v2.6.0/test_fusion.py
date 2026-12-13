import tempfile,unittest
from pathlib import Path
from foundation import Foundation
from fusion import Fusion,web_url,search_url,DIRECTORY

class FusionTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.base=Foundation(Path(self.tmp.name)/'db'); self.f=Fusion(self.base); self.other=self.base.create('Other')
    def tearDown(self):self.base.close(); self.tmp.cleanup()
    def test_library(self):
        i=self.f.add('default','Gaming','Game','https://example.com','Planned'); self.assertEqual(self.f.library('default','Gaming')[0][0],i); self.assertFalse(self.f.library(self.other,'Gaming')); self.f.remove(self.other,i); self.assertTrue(self.f.library('default','Gaming')); self.f.remove('default',i); self.assertFalse(self.f.library('default','Gaming'))
    def test_anime(self):
        self.f.add('default','Anime','Anime','https://example.org','Active'); self.assertFalse(self.f.library('default','Gaming'))
    def test_invalid_url(self):
        for url in ['file:///a','https://a:b@example.com','http://127.0.0.1:8899','https://example.com:99999','https://example.com/a b']:
            with self.assertRaises(ValueError):web_url(url)
    def test_draft(self):
        i=self.f.draft('default','a@example.com','Subject','Body'); self.f.draft('default','','Updated','Text',i); self.assertEqual(self.f.drafts('default')[0][2],'Updated'); self.assertFalse(self.f.drafts(self.other)); self.f.delete_draft('default',i); self.assertFalse(self.f.drafts('default'))
    def test_draft_cross_profile(self):
        i=self.f.draft('default','','','Text')
        with self.assertRaises(ValueError):self.f.draft(self.other,'','','Other',i)
    def test_session(self):
        self.f.save_session('default','Work',['https://example.com']); self.assertEqual(self.f.sessions('default'),[('Work',['https://example.com'])]); self.assertFalse(self.f.sessions(self.other)); self.f.delete_session('default','Work'); self.assertFalse(self.f.sessions('default'))
    def test_session_limit(self):
        with self.assertRaises(ValueError):self.f.save_session('default','Empty',[])
        with self.assertRaises(ValueError):self.f.save_session('default','Large',['https://example.com']*31)
    def test_search(self):self.assertEqual(search_url('Bing','a b'),'https://www.bing.com/search?q=a+b')
    def test_search_preference(self):
        self.base.set('default','search','Google'); self.assertEqual(self.base.get('default','search'),'Google')
        with self.assertRaises(ValueError):self.base.set('default','search','Unknown')
    def test_directory(self):
        for links in DIRECTORY.values():
            for _,url in links:self.assertEqual(web_url(url),url)
