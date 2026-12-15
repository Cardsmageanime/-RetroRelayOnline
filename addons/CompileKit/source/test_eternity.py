import unittest,tempfile,json,hashlib
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives.serialization import Encoding,PublicFormat
from foundation import Foundation
from fusion import Fusion
from quantum import Quantum
from eternity import Eternity,verify_release,validate_snapshot,encrypt_snapshot,decrypt_snapshot

class EternityTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name)
        self.f=Foundation(self.root/'db');self.lib=Fusion(self.f);self.q=Quantum(self.f);self.e=Eternity(self.f);self.other=self.f.create('Other');self.p=self.root/'snapshot.rre';self.password='a long passphrase'
    def tearDown(self):self.f.close();self.tmp.cleanup()
    def test_roundtrip(self):
        self.lib.add('default','Gaming','Game','https://example.com','Active');self.q.add_task('default','Task');self.lib.draft('default','x@example.com','Private','Secret')
        self.assertEqual(self.e.export('default',self.p,self.password),(1,1));self.assertNotIn(b'Game',self.p.read_bytes());self.assertEqual(self.e.import_(self.other,self.p,self.password),(1,1));self.assertEqual(self.e.import_(self.other,self.p,self.password),(0,0));self.assertEqual(self.lib.drafts(self.other),[])
    def test_wrong_password(self):
        self.e.export('default',self.p,self.password);self.assertRaises(ValueError,self.e.import_,self.other,self.p,'different password')
    def test_tamper(self):
        self.e.export('default',self.p,self.password);b=bytearray(self.p.read_bytes());b[40]^=1;self.p.write_bytes(b);self.assertRaises(ValueError,self.e.import_,self.other,self.p,self.password)
    def test_exclusive(self):
        self.e.export('default',self.p,self.password);self.assertRaises(FileExistsError,self.e.export,'default',self.p,self.password)
    def test_atomic(self):
        data={'format':'retro-relay-eternity-1','library':[['Gaming','Good','https://example.com','Active'],['Anime','Bad','file:///tmp/test','Active']],'tasks':[]};self.p.write_bytes(encrypt_snapshot(data,self.password));self.assertRaises(ValueError,self.e.import_,self.other,self.p,self.password);self.assertEqual(self.lib.library(self.other,'Gaming'),[])
    def test_invalid_task(self):
        self.assertRaises(ValueError,validate_snapshot,{'format':'retro-relay-eternity-1','library':[],'tasks':[['Task',True]]})
    def test_shortcuts(self):
        i=self.e.add_shortcut('default','Game','https://example.com');self.assertEqual(self.e.shortcuts(self.other),[]);self.assertRaises(ValueError,self.e.remove_shortcut,self.other,i);self.e.remove_shortcut('default',i);self.assertEqual(self.e.shortcuts('default'),[])
    def test_shortcut_validation(self):
        for url in ['http://example.com','https://user:pw@example.com','javascript:alert(1)']:
            self.assertRaises(ValueError,self.e.add_shortcut,'default','Game',url)
    def signed(self):
        p=self.root/'package.zip';p.write_bytes(b'package');m=self.root/'manifest.json';s=self.root/'manifest.sig';key=Ed25519PrivateKey.generate();m.write_text(json.dumps({'format':'retro-relay-release-1','filename':p.name,'version':'14.1.0','size':7,'sha256':hashlib.sha256(b'package').hexdigest()}));s.write_bytes(key.sign(m.read_bytes()));return p,m,s,key.public_key().public_bytes(Encoding.Raw,PublicFormat.Raw).hex()
    def test_signature(self):self.assertEqual(verify_release(*self.signed()),'14.1.0')
    def test_package_tamper(self):
        args=self.signed();args[0].write_bytes(b'changed');self.assertRaises(ValueError,verify_release,*args)
    def test_manifest_tamper(self):
        args=self.signed();args[1].write_bytes(args[1].read_bytes()+b' ');self.assertRaises(ValueError,verify_release,*args)
    def test_wrong_key(self):
        args=self.signed();self.assertRaises(ValueError,verify_release,*args[:3],'00'*32)
    def test_palettes(self):
        from themes import PALETTES
        self.assertIn('Eternity Gold',PALETTES);self.assertIn('Anime Starlight',PALETTES)
