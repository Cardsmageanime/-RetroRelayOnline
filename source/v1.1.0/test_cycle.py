import unittest, tempfile
from pathlib import Path
from themes import palette, stylesheet, wallpaper_data, PALETTES
from privacy import assess
from performance import can_freeze
from foundation import Foundation
class CycleTests(unittest.TestCase):
    def test_palettes(self):
        for name in PALETTES: self.assertIn(palette(name)[0],stylesheet(name))
    def test_unknown_palette(self): self.assertEqual(palette('x'),palette('Relay Midnight'))
    def test_wallpaper(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'test.png';p.write_bytes(b'\x89PNG\r\n\x1a\n');self.assertTrue(wallpaper_data(p).startswith('data:image/png;'))
    def test_wallpaper_reject(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'test.svg';p.write_text('<svg>');self.assertRaises(ValueError,wallpaper_data,p)
    def test_credentials(self): self.assertEqual(assess('https://user@example.com')[0],'block')
    def test_http(self): self.assertEqual(assess('http://example.com')[0],'warn')
    def test_https(self): self.assertEqual(assess('https://example.com')[0],'allow')
    def test_idn(self): self.assertEqual(assess('https://xn--abc.example')[0],'warn')
    def test_bad_port(self): self.assertEqual(assess('https://example.com:99999')[0],'block')
    def test_ip(self): self.assertEqual(assess('https://127.0.0.1')[0],'warn')
    def test_unsupported(self): self.assertEqual(assess('file:///abc')[0],'block')
    def test_freeze(self):
        args=dict(active=False,private=False,mail=False,audible=False,loading=False)
        self.assertTrue(can_freeze(**args))
        for key in args: self.assertFalse(can_freeze(**{**args,key:True}))
    def test_settings(self):
        with tempfile.TemporaryDirectory() as d:
            f=Foundation(Path(d)/'prefs.db')
            try:
                f.set('default','theme','Anime Sakura');f.set('default','warnings','on');self.assertEqual(f.get('default','theme'),'Anime Sakura')
            finally:f.close()
