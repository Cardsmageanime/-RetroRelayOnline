import unittest
import xml.etree.ElementTree as ET
from icon_pack import PATHS,BRANDS,key_for,svg
from visual_design import dashboard,CLASSIC
class IconTests(unittest.TestCase):
    def test_all_vectors_parse(self):
        for key in PATHS.keys()|BRANDS.keys():
            self.assertEqual(ET.fromstring(svg(key)).tag,'{http://www.w3.org/2000/svg}svg')
    def test_brands(self):
        for key in ['YouTube','Kick','Twitch','Discord','Reddit','X','Instagram','Bluesky','Steam','GOG','Epic Games','AniList','MyAnimeList','Crunchyroll','Toei Animation','Aniplex','Kyoto Animation','VIZ','GKIDS']:
            self.assertIn(key_for(key),BRANDS)
    def test_unknown(self):self.assertEqual(key_for('<script>'),'globe');self.assertNotIn('<script>',svg('<script>'))
    def test_dashboard(self):
        html=dashboard(CLASSIC,links=[('YouTube','https://www.youtube.com'),('Kick','https://kick.com'),('Twitch','https://twitch.tv')]);
        for k in ['YouTube','Kick','Twitch','themes','performance','security']:self.assertIn(svg(k),html)
    def test_static(self):
        for k in PATHS.keys()|BRANDS.keys():
            self.assertNotIn('href=',svg(k));self.assertNotIn('<script',svg(k))
if __name__=='__main__':unittest.main()
