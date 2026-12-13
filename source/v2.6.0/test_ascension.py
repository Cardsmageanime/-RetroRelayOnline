import tempfile
import unittest
from pathlib import Path
from foundation import Foundation
from ascension import Ascension,seal,unseal,storage_report

class AscensionTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.f=Foundation(Path(self.tmp.name)/'db.sqlite')
        self.a=Ascension(self.f)
        self.other=self.f.create('Other')
    def tearDown(self):
        self.f.close(); self.tmp.cleanup()
    def test_release_order(self):
        self.a.schedule('default','Gaming','Later','2027-12-01','https://example.com')
        self.a.schedule('default','Gaming','Sooner','2027-01-01','https://example.com')
        self.assertEqual([r[1] for r in self.a.releases('default','Gaming')],['Sooner','Later'])
    def test_release_isolation(self):
        ident=self.a.schedule('default','Anime','Title','2027-01-01','https://example.com')
        self.a.remove_release(self.other,ident)
        self.assertEqual(len(self.a.releases('default','Anime')),1)
        self.assertEqual(self.a.releases(self.other,'Anime'),[])
    def test_release_invalid(self):
        with self.assertRaises(ValueError):self.a.schedule('default','Anime','Title','2027-02-30','https://example.com')
    def test_note_roundtrip(self):
        ident=self.a.save_note('default','Private text','a long test password')
        self.assertEqual(self.a.read_note('default',ident,'a long test password'),'Private text')
        self.assertNotIn(b'Private text',self.f.db.execute('SELECT payload FROM secure_notes').fetchone()[0])
    def test_note_wrong_password(self):
        data=seal('text','a long test password')
        with self.assertRaises(ValueError):unseal(data,'another long password')
    def test_note_tamper(self):
        data=bytearray(seal('text','a long test password')); data[40]^=1
        with self.assertRaises(ValueError):unseal(bytes(data),'a long test password')
    def test_note_isolation(self):
        ident=self.a.save_note('default','text','a long test password')
        with self.assertRaises(ValueError):self.a.read_note(self.other,ident,'a long test password')
        self.assertEqual(self.a.notes(self.other),[])
    def test_short_passphrase(self):
        with self.assertRaises(ValueError):seal('text','short')
    def test_checkpoint(self):
        self.a.checkpoint('default',['https://example.com']); self.assertEqual(self.a.recover('default'),['https://example.com']); self.assertEqual(self.a.recover(self.other),[])
    def test_checkpoint_reject(self):
        with self.assertRaises(ValueError):self.a.checkpoint('default',['file:///secret'])
    def test_checkpoint_limit(self):
        with self.assertRaises(ValueError):self.a.checkpoint('default',['https://example.com']*31)
    def test_disk(self):
        result=storage_report(self.tmp.name); self.assertGreater(result['disk_total_mib'],0); self.assertGreaterEqual(result['disk_free_mib'],0)
