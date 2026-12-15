"""Infinity 200.0 visual add-on: offline HTML, no scripts or remote assets."""
from html import escape
from urllib.parse import urlsplit
from icon_pack import svg

CLASSIC = ('#1c1615','#fff1dc','#392b25','#765438')
ACTIONS = frozenset(('gaming','anime','mail','infinity','themes','history','bookmarks','performance','security','library','watchlist','drafts'))

def local_action(url, *, internal, clicked, main_frame):
    """Only explicitly clicked links on the local dashboard can invoke a native action."""
    if not (internal and clicked and main_frame): return None
    p=urlsplit(url)
    if p.scheme=='rrvisual' and p.netloc=='action' and not p.query and not p.fragment and p.path[1:] in ACTIONS:
        return p.path[1:]
    return None

ART = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 210" preserveAspectRatio="xMidYMid slice"><defs><linearGradient id="sky" x2="1" y2="1"><stop stop-color="#17182e"/><stop offset="1" stop-color="#4b2854"/></linearGradient><linearGradient id="glow"><stop stop-color="#e7b46a"/><stop offset=".5" stop-color="#efc4ff"/><stop offset="1" stop-color="#8c75eb"/></linearGradient></defs><rect width="900" height="210" fill="url(#sky)"/><path d="M0 210V170L100 75 185 150 270 90 380 180 530 110 650 165 790 50 900 145V210Z" fill="#171727"/><path d="M0 210V195L130 145 230 190 365 140 520 200 685 132 810 175 900 120V210Z" fill="#10121c"/><path d="M450 99 C400 23 325 30 325 99 S400 175 450 99 S575 23 575 99 S500 175 450 99" fill="none" stroke="url(#glow)" stroke-width="9" opacity=".65"/><g fill="#eedcff" opacity=".8"><circle cx="76" cy="36" r="2"/><circle cx="211" cy="46" r="1.5"/><circle cx="705" cy="24" r="2"/><circle cx="842" cy="61" r="1"/><circle cx="605" cy="48" r="1"/></g></svg>'''
def icon(name):return svg(name)
def action(key,label):return f'<a class="small" href="rrvisual://action/{key}">{icon(key)}{escape(label)}</a>'
def dashboard(colors, name='Home', links=(), wallpaper='', private=False):
    bg,fg,panel,hover=colors
    # Wallpaper is a bounded local data URI from the existing trusted wallpaper reader.
    wall=f'background-image:linear-gradient(120deg,{bg}dd,{bg}ee),url({wallpaper});background-size:cover;background-attachment:fixed;' if wallpaper.startswith(('data:image/png;base64,','data:image/jpeg;base64,')) else ''
    cards=''.join(f'<a class="feature {key}" href="rrvisual://action/{key}">{icon(key)}<strong>{label}</strong><small>{desc}</small><span>›</span></a>' for key,label,desc in [('gaming','Game Hub','Games, stores & streaming'),('anime','Anime Hub','Discover & track anime'),('mail','Relay Mail','Your local mail workspace'),('infinity','Infinity Center','Customize & manage')])
    safe=[]
    for title,url in links:
        p=urlsplit(url)
        if p.scheme=='https' and p.hostname and not p.username and not p.password:
            safe.append(f'<a class="small" href="{escape(url,quote=True)}">{icon(title)}{escape(title)}</a>')
    controls=action('themes','Theme Studio')+action('performance','Performance center')+action('security','Privacy settings')
    if name=='Home':
        content=f'<div class="features">{cards}</div><div class="panels"><section><h2>{icon("Discover")}Discover</h2><p>Gaming and anime destinations</p><div class="links">{"".join(safe)}</div></section><section><h2>{icon("Quick access")}Quick access</h2><div class="links">{action("library","Game library")}{action("watchlist","Anime watchlist")}{action("drafts","Local mail drafts")}{"" if private else action("history","Recent activity")+action("bookmarks","Favorite sites")}</div></section><section><h2>{icon("Infinity Studio")}Infinity Studio</h2><p>Make it yours.</p><div class="links">{controls}</div><p class="muted">System and security details are available in the existing tools.</p></section></div>'
    else:content=f'<section><h2>{icon(name)}{escape(name)} destinations</h2><div class="links">{"".join(safe)}</div><div class="links">{action("library" if name=="Gaming" else "watchlist","Personal collection")}</div></section>'
    return f'''<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; img-src data:; script-src 'none'; base-uri 'none'; form-action 'none'"><title>Retro Relay Online — {escape(name)}</title><style>*{{box-sizing:border-box}}body{{margin:0;padding:18px;background:{bg};color:{fg};font:15px 'Segoe UI',sans-serif;{wall}}}.hero{{position:relative;overflow:hidden;min-height:180px;border:1px solid {hover};border-radius:14px;display:grid;place-items:center;text-align:center;margin-bottom:16px;background:#17182e}}.hero>svg{{position:absolute;width:100%;height:100%;opacity:.65}}.hero div{{position:relative;padding:22px;color:#fff4e1;text-shadow:0 2px 8px #000}}h1{{font-size:clamp(24px,3.4vw,46px);margin:5px}}.eyebrow{{letter-spacing:.25em;color:#f4c989;font-weight:600}}.features{{display:grid;grid-template-columns:repeat(auto-fit,minmax(155px,1fr));gap:12px;margin-bottom:16px}}a{{color:inherit;text-decoration:none}}a:focus-visible{{outline:3px solid #d6a75d}}.feature{{min-height:137px;padding:15px;position:relative;display:flex;flex-direction:column;justify-content:end;border:1px solid {hover};border-radius:12px;background:linear-gradient(145deg,{panel},{bg});overflow:hidden}}.feature svg{{width:39px;height:39px;margin-bottom:12px;color:#efc37d}}.feature.anime svg,.feature.infinity svg{{color:#d7a6ff}}.feature.mail svg{{color:#80e5d3}}.feature strong{{font-size:19px}}.feature small{{opacity:.85;margin-top:5px;padding-right:10px}}.feature span{{position:absolute;right:12px;top:10px;font-size:24px}}.feature:hover,.small:hover{{background:{hover}}}.panels{{display:grid;grid-template-columns:repeat(auto-fit,minmax(215px,1fr));gap:12px}}section{{padding:16px;border:1px solid {hover};border-radius:12px;background:{panel}}}h2{{font-size:19px;margin:0 0 8px}}p{{line-height:1.45}}.links{{display:flex;flex-wrap:wrap;gap:7px}}.small{{display:inline-flex;align-items:center;gap:7px;padding:9px 11px;border-radius:7px;background:{bg};border:1px solid {hover}}}.small svg,h2 svg{{width:22px;height:22px;flex:none;vertical-align:middle}}h2 svg{{margin-right:8px}}.muted{{font-size:12px;opacity:.8}}footer{{font-size:12px;opacity:.8;padding:18px 2px}}@media(max-width:650px){{body{{padding:10px}}.hero{{min-height:145px}}}}</style></head><body><header class="hero">{ART}<div><div class="eyebrow">INFINITY EDITION · 200.0</div><h1>Retro Relay Online</h1><p>Gaming · Anime · Mail · Web</p></div></header>{content}<footer>{'Private tab · History and bookmarks hidden' if private else 'Infinity visual add-on · Version 200.0 unchanged'}</footer></body></html>'''
