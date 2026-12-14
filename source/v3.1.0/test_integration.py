import unittest, tempfile, json, sys
from pathlib import Path
from integration import Components
class IntegrationTests(unittest.TestCase):
    def test_launch(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder)
            (root/'sources.json').write_text(json.dumps({'gaming':{'folder':folder,'command':[sys.executable,'-c','print("ok")']}}))
            c=Components(root); c.start('gaming'); self.assertEqual(c.processes['gaming'].wait(timeout=20),0); self.assertIn('ok',(root/'gaming.log').read_text()); self.assertFalse(c.running('gaming'))
    def test_missing(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder); (root/'sources.json').write_text(json.dumps({'anime':{'folder':folder,'command':[str(root/'missing.exe')]}})); c=Components(root)
            with self.assertRaises(FileNotFoundError): c.start('anime')
    def test_mail_not_started(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder); (root/'sources.json').write_text('{}'); self.assertFalse(Components(root).mail_ready())
