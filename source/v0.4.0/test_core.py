import unittest
from core import Store,destination
class CoreTests(unittest.TestCase):
    def test_domain(self): self.assertEqual(destination('example.com'),'https://example.com')
    def test_search(self): self.assertIn('q=retro+relay',destination('retro relay'))
    def test_empty(self): self.assertIsNone(destination(' '))
    def test_reject(self):
        for s in ('file:///a','https://user:password@example.com','https://','ftp://example.com'):
            with self.assertRaises(ValueError): destination(s)
    def test_store(self):
        s=Store(':memory:'); s.bookmark('https://example.com','Example'); s.visit('https://example.com','Example'); self.assertEqual(len(s.entries('bookmarks')),1); self.assertEqual(len(s.entries('history')),1); s.clear_history(); self.assertEqual(s.entries('history'),[]); s.close()
if __name__=='__main__': unittest.main()
