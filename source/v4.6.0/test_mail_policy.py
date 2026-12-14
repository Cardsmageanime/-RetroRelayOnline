import unittest
from mail_policy import mail_allowed
from diagnostics import PROFILES
class MailTests(unittest.TestCase):
    def test_loopback(self): self.assertTrue(mail_allowed('http://127.0.0.1:8899/inbox'))
    def test_external(self): self.assertFalse(mail_allowed('https://example.com'))
    def test_wrong_port(self): self.assertFalse(mail_allowed('http://127.0.0.1:8765'))
    def test_credentials(self): self.assertFalse(mail_allowed('http://x@127.0.0.1:8899'))
    def test_invalid_port(self): self.assertFalse(mail_allowed('http://127.0.0.1:bad'))
    def test_profiles(self): self.assertEqual(len(PROFILES),4)
