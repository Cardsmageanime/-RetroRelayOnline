"""Horizon local discovery, message export and workspace summaries."""
from email.message import EmailMessage
from email import policy
from pathlib import Path
from urllib.parse import urlencode
from fusion import clean

DISCOVERY = {
    'Steam': ('https://store.steampowered.com/search/?', 'term'),
    'itch.io': ('https://itch.io/search?', 'q'),
    'AniList': ('https://anilist.co/search/anime?', 'search'),
    'MyAnimeList': ('https://myanimelist.net/anime.php?', 'q'),
}
FITS = {'Cover': 'cover', 'Contain': 'contain', 'Tile': 'auto'}


def discovery_url(platform, query):
    if platform not in DISCOVERY:
        raise ValueError('Unknown discovery platform')
    base, key = DISCOVERY[platform]
    return base + urlencode({key: clean(query, 200, True)})


def wallpaper_css(fit):
    if fit not in FITS:
        raise ValueError('Unknown wallpaper fit')
    repeat = 'repeat' if fit == 'Tile' else 'no-repeat'
    return f'background-size:{FITS[fit]};background-repeat:{repeat};background-position:center;'


def message_bytes(recipient, subject, body):
    recipient = clean(recipient, 320, True)
    subject = clean(subject, 200)
    clean(body, 20000)
    if any(ord(c) < 32 or ord(c) == 127 for c in recipient + subject):
        raise ValueError('Invalid message header')
    msg = EmailMessage(policy=policy.SMTP)
    msg['To'] = recipient
    msg['Subject'] = subject
    msg.set_content(body)
    return msg.as_bytes()


def export_message(path, recipient, subject, body):
    path = Path(path)
    if path.suffix.lower() != '.eml':
        raise ValueError('Choose an .eml file')
    data = message_bytes(recipient, subject, body)
    with path.open('xb') as stream:
        stream.write(data)


def update_progress(db, profile, ident, status):
    if status not in ('Planned', 'Active', 'Completed'):
        raise ValueError('Invalid progress')
    with db:
        if db.execute('UPDATE fusion_library SET status=? WHERE profile=? AND id=?',
                      (status, profile, ident)).rowcount != 1:
            raise ValueError('Library item not found')


def workspace_counts(db, profile):
    tables = ('fusion_library', 'fusion_drafts', 'fusion_sessions', 'nexus_accounts', 'nexus_files')
    return {table: db.execute(f'SELECT COUNT(*) FROM {table} WHERE profile=?', (profile,)).fetchone()[0]
            for table in tables}
