import unittest
from visual_design import dashboard,CLASSIC,local_action,ACTIONS
class VisualTests(unittest.TestCase):
    def test_cards(self):
        html=dashboard(CLASSIC)
        for k in ('gaming','anime','mail','infinity'):self.assertIn('rrvisual://action/'+k,html)
        self.assertIn('200.0',html)
    def test_private(self):
        html=dashboard(CLASSIC,private=True)
        self.assertNotIn('rrvisual://action/history',html);self.assertNotIn('rrvisual://action/bookmarks',html)
    def test_escape(self):
        html=dashboard(CLASSIC,links=[('<script>alert(1)</script>','https://example.com/?x=1&y=2'),('bad','javascript:alert(1)'),('bad2','https://user:pass@example.com')])
        self.assertIn('&lt;script&gt;',html);self.assertIn('&amp;y=2',html);self.assertNotIn('javascript:',html);self.assertNotIn('user:pass',html)
    def test_offline(self):
        html=dashboard(CLASSIC)
        self.assertIn("script-src 'none'",html);self.assertNotIn('<script',html)
    def test_actions(self):
        for k in ACTIONS:self.assertEqual(local_action('rrvisual://action/'+k,internal=True,clicked=True,main_frame=True),k)
    def test_external_denied(self):
        for flags in [(False,True,True),(True,False,True),(True,True,False)]:self.assertIsNone(local_action('rrvisual://action/mail',internal=flags[0],clicked=flags[1],main_frame=flags[2]))
    def test_unknown_denied(self):
        for u in ['rrvisual://action/unknown','rrvisual://action/mail?x=1','rrvisual://action/mail#x','https://action/mail','rrvisual://other/mail']:
            self.assertIsNone(local_action(u,internal=True,clicked=True,main_frame=True))
    def test_hubs(self):
        self.assertIn('Gaming destinations',dashboard(CLASSIC,'Gaming'));self.assertIn('Anime destinations',dashboard(CLASSIC,'Anime'))
if __name__=='__main__':unittest.main()
