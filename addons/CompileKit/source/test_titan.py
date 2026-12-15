import tempfile,unittest,sqlite3
from pathlib import Path
from unittest.mock import patch,MagicMock
from foundation import Foundation
from fusion import Fusion
from titan import Titan,normalize_host,make_message,send_message,inbox_headers,inspect_backup,safe_cell
class TitanTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.root=Path(self.tmp.name); self.f=Foundation(self.root/'db.sqlite'); self.fusion=Fusion(self.f); self.t=Titan(self.f)
    def tearDown(self):self.f.close();self.tmp.cleanup()
    def game(self):return self.fusion.add('default','Gaming','Game','https://example.com','Planned')
    def test_playtime(self):
        g=self.game();self.t.add_playtime('default',g,5);self.t.add_playtime('default',g,10);self.assertEqual(self.t.games('default')[0][2],15)
    def test_isolation(self):
        g=self.game();other=self.f.create('Other');self.assertRaises(ValueError,self.t.add_playtime,other,g,1)
    def test_invalid_minutes(self):self.assertRaises(ValueError,self.t.add_playtime,'default','x',0)
    def test_block(self):
        self.t.block('default','Example.com');self.assertTrue(self.t.blocked('default','https://sub.example.com'));self.assertFalse(self.t.blocked('default','https://notexample.com'));self.t.unblock('default','example.com');self.assertFalse(self.t.blocked('default','https://example.com'))
    def test_block_isolation(self):
        self.t.block('default','example.com');self.assertFalse(self.t.blocked(self.f.create('Other'),'https://example.com'))
    def test_invalid_domain(self):self.assertRaises(ValueError,normalize_host,'https://example.com')
    def test_csv_cell(self):self.assertEqual(safe_cell('=1+1'),"'=1+1")
    def test_message(self):self.assertEqual(make_message('a@example.com','b@example.com','Hi','Body')['Subject'],'Hi')
    def test_header(self):self.assertRaises(ValueError,make_message,'a@example.com','b@example.com\nBcc:x@example.com','Hi','Body')
    def test_attachment(self):
        p=self.root/'a.txt';p.write_text('hi');self.assertEqual(len(list(make_message('a@example.com','b@example.com','Hi','Body',p).iter_attachments())),1)
    def test_attachment_limit(self):
        p=self.root/'a';p.write_bytes(b'x'*(5*1024*1024+1));self.assertRaises(ValueError,make_message,'a@example.com','b@example.com','Hi','Body',p)
    def test_backup(self):self.assertIn('passed',inspect_backup(self.f.backup(self.root)))
    @patch('titan.smtplib.SMTP')
    def test_smtp(self,ctor):
        conn=ctor.return_value;conn.send_message.return_value={};msg=make_message('a@example.com','b@example.com','Hi','Body');send_message('example.com',587,'STARTTLS','a','pw',msg);names=[c[0] for c in conn.method_calls];self.assertLess(names.index('starttls'),names.index('login'));self.assertLess(names.index('login'),names.index('send_message'))
    @patch('titan.smtplib.SMTP')
    def test_no_tls(self,ctor):
        conn=ctor.return_value;conn.has_extn.return_value=False;self.assertRaises(RuntimeError,send_message,'example.com',587,'STARTTLS','a','pw',None);conn.login.assert_not_called()
    @patch('titan.imaplib.IMAP4_SSL')
    def test_inbox(self,ctor):
        conn=ctor.return_value;conn.login.return_value=('OK',[]);conn.select.return_value=('OK',[]);conn.search.return_value=('OK',[b'1']);conn.fetch.return_value=('OK',[(b'x',b'Subject: Test\r\n\r\n')]);self.assertIn('Test',inbox_headers('example.com',993,'a','pw'));conn.select.assert_called_with('INBOX',readonly=True)
