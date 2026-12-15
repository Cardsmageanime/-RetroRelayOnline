import tempfile, unittest, ssl
from pathlib import Path
from unittest.mock import patch
from foundation import Foundation
from fusion import Fusion
from nexus import Nexus
from phoenix import Phoenix, probe_mail, duplicate_url, storage_summary
from themes import PALETTES

class PhoenixTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.f=Foundation(Path(self.tmp.name)/'db.sqlite')
        self.fusion=Fusion(self.f); self.n=Nexus(self.f); self.p=Phoenix(self.f)
        self.item=self.fusion.add('default','Gaming','Game','https://example.com','Planned')
        self.other=self.f.create('Other')
    def tearDown(self):
        self.f.close(); self.tmp.cleanup()
    def test_review(self):
        self.p.review('default',self.item,4,'Good'); self.assertEqual(self.p.reviews('default','Gaming')[0][3:],(4,'Good'))
    def test_review_update(self):
        self.p.review('default',self.item,5,'A'); self.p.review('default',self.item,0,''); self.assertEqual(self.p.reviews('default','Gaming')[0][3:],(0,''))
    def test_review_isolation(self):
        with self.assertRaises(ValueError):self.p.review(self.other,self.item,3,'X')
        self.assertFalse(self.p.reviews(self.other,'Gaming'))
    def test_review_validation(self):
        for rating in (-1,6,True):
            with self.assertRaises(ValueError):self.p.review('default',self.item,rating,'')
    def test_review_cascade(self):
        self.p.review('default',self.item,1,'X'); self.fusion.remove('default',self.item)
        self.assertEqual(self.f.db.execute('SELECT COUNT(*) FROM phoenix_reviews').fetchone()[0],0)
    def test_summary(self):
        self.assertEqual(storage_summary(self.f.db,'default')['Library items'],1)
        self.assertEqual(storage_summary(self.f.db,self.other)['Library items'],0)
    def test_palettes(self):
        for name in ('Phoenix Crimson','Anime Moonlight'):
            self.assertIn(name,PALETTES); self.f.set('default','theme',name)
    def test_duplicate(self):
        self.assertEqual(duplicate_url('https://example.com',False,False),'https://example.com')
        for private,mail in ((True,False),(True,True),(False,True)):
            self.assertIsNone(duplicate_url('https://example.com',private,mail))
        self.assertIsNone(duplicate_url('file:///test',False,False))
    def test_imap_probe(self):
        with patch('phoenix.imaplib.IMAP4_SSL') as imap:
            self.assertIn('no login',probe_mail('example.com',993,'IMAP'))
            ctx=imap.call_args.kwargs['ssl_context']; self.assertTrue(ctx.check_hostname); self.assertEqual(ctx.verify_mode,ssl.CERT_REQUIRED)
            imap.return_value.shutdown.assert_called_once(); imap.return_value.login.assert_not_called()
    def test_smtp_probe(self):
        with patch('phoenix.smtplib.SMTP_SSL') as smtp:
            probe_mail('example.com',465,'SMTP'); self.assertTrue(smtp.call_args.kwargs['context'].check_hostname)
            smtp.return_value.close.assert_called_once(); smtp.return_value.send_message.assert_not_called()
    def test_starttls(self):
        with patch('phoenix.smtplib.SMTP') as smtp:
            smtp.return_value.has_extn.return_value=True; probe_mail('example.com',587,'SMTP','STARTTLS')
            smtp.return_value.starttls.assert_called_once(); smtp.return_value.login.assert_not_called()
            smtp.return_value.has_extn.return_value=False
            with self.assertRaises(RuntimeError):probe_mail('example.com',587,'SMTP','STARTTLS')
    def test_probe_validation(self):
        for args in [('https://example.com',993,'IMAP'),('example.com',0,'SMTP'),('example.com',993,'IMAP','STARTTLS')]:
            with self.assertRaises(ValueError):probe_mail(*args)
