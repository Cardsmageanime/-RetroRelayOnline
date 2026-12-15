"""Free built-in palettes and bounded local wallpaper data."""
import base64
from pathlib import Path
PALETTES = {
    'Relay Midnight': ('#101827','#e6efff','#263b60','#405e91'),
    'Gaming Neon': ('#10101d','#f2f2ff','#352453','#7949a8'),
    'Anime Sakura': ('#301e36','#fff0f7','#603456','#a34f78'),
    'Ocean Mail': ('#10282c','#e4fffa','#1c4a50','#287780'),
    'Anime Twilight': ('#16152e','#f7e9ff','#42365f','#7955a0'),
    'Anime Sky': ('#172b44','#e9f7ff','#284d70','#397fac'),
    'Arcade Ember': ('#241820','#fff2e4','#63372e','#aa593b'),
    'Phoenix Crimson': ('#291a20','#fff0eb','#593140','#a14b52'),
    'Anime Moonlight': ('#151c36','#edf0ff','#2c3863','#596ba7'),
    'Vanguard Jade': ('#112b29','#e0fff3','#23544b','#38796a'),
    'Anime Aurora': ('#28213e','#f6ecff','#50376d','#8062a5'),
    'Titan Steel': ('#1b2635','#e6f1ff','#304760','#526d89'),
    'Anime Blossom': ('#35243e','#fff0fa','#65436d','#a76597'),
    'Sentinel Violet': ('#201a35','#f4edff','#49376c','#70549b'),
    'Anime Sunburst': ('#35251d','#fff2dd','#70452e','#a65e32'),
    'Quantum Indigo': ('#171d37','#eaf0ff','#354569','#576da2'),
    'Anime Lotus': ('#33243b','#fff0f9','#67426c','#95638d'),
    'Eternity Gold': ('#252018','#fff5da','#51432a','#80683a'),
    'Anime Starlight': ('#20263e','#edf3ff','#3b4b70','#627ba6'),
    'Genesis Emerald': ('#142a25','#ecfff5','#254d42','#356b5b'),
    'Anime Nebula': ('#251d38','#f5efff','#46365e','#72558e'),
    'Infinity Obsidian': ('#161820','#f4f1ff','#38364b','#6a638f'),
    'Anime Cosmos': ('#20233c','#f8edff','#4b3d70','#815b9c'),
    'Light Studio': ('#e8edf5','#17253d','#d3deee','#b2c7e6'),
}
def palette(name):
    return PALETTES.get(name, PALETTES['Relay Midnight'])
def stylesheet(name):
    bg, fg, panel, hover = palette(name)
    return f'QWidget{{background:{bg};color:{fg};font:14px "Segoe UI"}} QPushButton{{background:{panel};border:0;border-radius:6px;padding:8px}} QPushButton:hover{{background:{hover}}} QLineEdit{{background:{panel};padding:8px;border:1px solid {hover};border-radius:6px}} QTabBar::tab{{padding:9px;background:{panel}}} QTabBar::tab:selected{{background:{hover}}}'
def wallpaper_data(path):
    with Path(path).open('rb') as file:
        data=file.read(512*1024+1)
    if len(data)>512*1024: raise ValueError('Wallpaper exceeds 512 KiB')
    if data.startswith(b'\x89PNG\r\n\x1a\n'): mime='png'
    elif data.startswith(b'\xff\xd8\xff'): mime='jpeg'
    else: raise ValueError('Choose a PNG or JPEG image')
    return 'data:image/'+mime+';base64,'+base64.b64encode(data).decode('ascii')
