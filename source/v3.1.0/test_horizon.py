import tempfile
import unittest
from pathlib import Path
from email import policy
from email.parser import BytesParser
from foundation import Foundation
from fusion import Fusion
from nexus import Nexus
from horizon import discovery_url, wallpaper_css, message_bytes, export_message, update_progress, workspace_counts


class HorizonTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.f = Foundation(Path(self.tmp.name)/'db.sqlite')
        self.fusion = Fusion(self.f)
        self.nexus = Nexus(self.f)
    def tearDown(self):
        self.f.close()
        self.tmp.cleanup()
    def test_search_encoding(self):
        self.assertEqual(discovery_url('Steam','A & B'),'https://store.steampowered.com/search/?term=A+%26+B')
    def test_search_invalid(self):
        for platform, query in [('unknown','test'),('Steam',''),('Steam','a'*201)]:
            with self.assertRaises(ValueError): discovery_url(platform,query)
    def test_fit(self):
        self.assertIn('background-size:contain',wallpaper_css('Contain'))
        self.assertIn('background-repeat:repeat',wallpaper_css('Tile'))
    def test_fit_preference(self):
        self.f.set('default','wallpaper_fit','Tile')
        self.assertEqual(self.f.get('default','wallpaper_fit'),'Tile')
        with self.assertRaises(ValueError): self.f.set('default','wallpaper_fit','bad')
    def test_message_roundtrip(self):
        msg=BytesParser(policy=policy.default).parsebytes(message_bytes('test@example.com','Subject','Hello world'))
        self.assertEqual(msg['To'],'test@example.com')
        self.assertEqual(msg.get_content().strip(),'Hello world')
    def test_header_injection(self):
        with self.assertRaises(ValueError): message_bytes('test@example.com','Hi\r\nBcc: x@example.com','body')
    def test_export(self):
        p=Path(self.tmp.name)/'draft.eml'
        export_message(p,'test@example.com','Hi','body')
        self.assertTrue(p.exists())
        with self.assertRaises(FileExistsError): export_message(p,'test@example.com','Hi','body')
    def test_export_extension(self):
        with self.assertRaises(ValueError): export_message(Path(self.tmp.name)/'draft.exe','test@example.com','Hi','body')
    def test_progress(self):
        ident=self.fusion.add('default','Gaming','Test','https://example.com','Planned')
        update_progress(self.f.db,'default',ident,'Completed')
        self.assertEqual(self.fusion.library('default','Gaming')[0][3],'Completed')
    def test_progress_isolation(self):
        ident=self.fusion.add('default','Anime','Test','https://example.com','Planned')
        other=self.f.create('Other')
        with self.assertRaises(ValueError): update_progress(self.f.db,other,ident,'Active')
        with self.assertRaises(ValueError): update_progress(self.f.db,'default',ident,'bad')
    def test_counts(self):
        self.fusion.add('default','Anime','Test','https://example.com','Planned')
        self.assertEqual(workspace_counts(self.f.db,'default')['fusion_library'],1)
        self.assertEqual(workspace_counts(self.f.db,self.f.create('Other'))['fusion_library'],0)
