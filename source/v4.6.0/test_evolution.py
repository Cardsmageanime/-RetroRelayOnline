import tempfile, unittest
from pathlib import Path
from foundation import Foundation
from fusion import Fusion
from nexus import Nexus
from evolution import Evolution, remember_closed, position_css

class EvolutionTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.f=Foundation(Path(self.tmp.name)/'db.sqlite')
        self.fusion=Fusion(self.f); self.n=Nexus(self.f); self.e=Evolution(self.f)
        self.other=self.f.create('Other')
    def tearDown(self):
        self.f.close(); self.tmp.cleanup()
    def test_links(self):
        ident=self.e.add_link('default','Gaming','Steam','https://store.steampowered.com/')
        self.assertEqual(self.e.links('default','Gaming')[0][0],ident)
        self.assertFalse(self.e.links('default','Anime'))
        self.e.remove_link('default',ident); self.assertFalse(self.e.links('default','Gaming'))
    def test_links_isolation(self):
        ident=self.e.add_link('default','Anime','Studio','https://example.org/')
        self.e.remove_link(self.other,ident)
        self.assertFalse(self.e.links(self.other,'Anime')); self.assertEqual(len(self.e.links('default','Anime')),1)
    def test_links_validation(self):
        for url in ('http://example.org','javascript:alert(1)','https://u:p@example.org'):
            with self.assertRaises(ValueError):self.e.add_link('default','Gaming','x',url)
    def account(self):return self.n.account('default','a@example.org','imap.example.org','smtp.example.org')
    def test_tls_default(self):self.assertEqual(self.e.tls('default',self.account()),(993,465,'Implicit TLS'))
    def test_tls_update(self):
        a=self.account(); self.e.set_tls('default',a,993,587,'STARTTLS'); self.assertEqual(self.e.tls('default',a),(993,587,'STARTTLS'))
    def test_tls_isolation(self):
        a=self.account()
        with self.assertRaises(ValueError):self.e.set_tls(self.other,a,993,587,'STARTTLS')
        with self.assertRaises(ValueError):self.e.tls(self.other,a)
    def test_tls_validation(self):
        a=self.account()
        for p,m in [(0,'STARTTLS'),(65536,'STARTTLS'),(465,'Plaintext')]:
            with self.assertRaises(ValueError):self.e.set_tls('default',a,993,p,m)
    def test_tls_cascade(self):
        a=self.account();self.e.set_tls('default',a,993,465,'Implicit TLS');self.n.remove_account('default',a)
        self.assertEqual(self.f.db.execute('SELECT COUNT(*) FROM evolution_mail_tls').fetchone()[0],0)
    def test_closed_exclusions(self):
        stack=[]
        for url,p,m in [('https://example.org',True,False),('https://example.org',False,True),('data:text/html,test',False,False),('http://127.0.0.1:8899',False,False)]:remember_closed(stack,url,p,m)
        self.assertEqual(stack,[])
    def test_closed_limit(self):
        stack=[]
        for i in range(30):remember_closed(stack,f'https://example.org/{i}',False,False)
        self.assertEqual(len(stack),20);self.assertEqual(stack.pop(),'https://example.org/29')
    def test_position(self):
        self.f.set('default','wallpaper_position','Top');self.assertEqual(position_css(self.f.get('default','wallpaper_position')),'background-position:center top;')
        with self.assertRaises(ValueError):self.f.set('default','wallpaper_position','invalid')
