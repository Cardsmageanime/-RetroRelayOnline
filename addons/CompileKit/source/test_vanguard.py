import unittest,tempfile,ssl,hashlib
from pathlib import Path
from unittest.mock import patch
from foundation import Foundation
from fusion import Fusion
from vanguard import Vanguard,authenticate,sha256_file,download_summary
from themes import PALETTES

class VanguardTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.f=Foundation(Path(self.tmp.name)/'db'); self.fusion=Fusion(self.f); self.v=Vanguard(self.f)
        self.item=self.fusion.add('default','Anime','Show','https://example.com','Active'); self.other=self.f.create('Other')
    def tearDown(self):self.f.close(); self.tmp.cleanup()
    def test_progress(self):
        self.v.progress('default',self.item,5,12); self.assertEqual(self.v.items('default','Anime')[0][2:],(5,12))
    def test_update(self):
        self.v.progress('default',self.item,5,12); self.v.progress('default',self.item,12,12); self.assertEqual(self.v.items('default','Anime')[0][2:],(12,12))
    def test_isolation(self):
        with self.assertRaises(ValueError):self.v.progress(self.other,self.item,1,2)
        self.assertFalse(self.v.items(self.other,'Anime'))
    def test_invalid(self):
        for a,t in [(3,2),(-1,2),(True,2),(0,0)]:
            with self.assertRaises(ValueError):self.v.progress('default',self.item,a,t)
    def test_cascade(self):
        self.v.progress('default',self.item,1,2); self.fusion.remove('default',self.item); self.assertEqual(self.f.db.execute('SELECT COUNT(*) FROM vanguard_progress').fetchone()[0],0)
    def test_hash(self):
        p=Path(self.tmp.name)/'sample'; p.write_bytes(b'hello'); self.assertEqual(sha256_file(p),hashlib.sha256(b'hello').hexdigest())
    def test_missing_hash(self):
        with self.assertRaises(ValueError):sha256_file(Path(self.tmp.name)/'missing')
    def test_download_summary(self):self.assertEqual(download_summary([{'profile':'default','received':12},{'profile':self.other,'received':100}],'default'),(1,12))
    def test_palettes(self):self.assertIn('Anime Aurora',PALETTES); self.assertIn('Vanguard Jade',PALETTES)
    @patch('vanguard.imaplib.IMAP4_SSL')
    def test_imap(self,cls):
        cls.return_value.login.return_value=('OK',[]); authenticate('example.com',993,'IMAP','Implicit TLS','a','b'); cls.return_value.login.assert_called_once_with('a','b'); cls.return_value.shutdown.assert_called_once(); self.assertTrue(cls.call_args.kwargs['ssl_context'].check_hostname)
    @patch('vanguard.smtplib.SMTP')
    def test_starttls_required(self,cls):
        cls.return_value.has_extn.return_value=False
        with self.assertRaises(RuntimeError):authenticate('example.com',587,'SMTP','STARTTLS','a','b')
        cls.return_value.login.assert_not_called(); cls.return_value.close.assert_called_once()
    @patch('vanguard.smtplib.SMTP')
    def test_starttls_order(self,cls):
        cls.return_value.has_extn.return_value=True; authenticate('example.com',587,'SMTP','STARTTLS','a','b'); calls=[c[0] for c in cls.return_value.method_calls]; self.assertLess(calls.index('starttls'),calls.index('login'))
    @patch('vanguard.smtplib.SMTP_SSL')
    def test_smtp(self,cls):
        authenticate('example.com',465,'SMTP','Implicit TLS','a','b'); self.assertEqual(cls.call_args.kwargs['context'].minimum_version,ssl.TLSVersion.TLSv1_2); cls.return_value.login.assert_called_once_with('a','b')
    def test_invalid_credentials(self):
        with self.assertRaises(ValueError):authenticate('example.com',465,'SMTP','Implicit TLS','a','b\n')
