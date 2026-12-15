"""Conservative navigation checks; not a reputation or malware scanner."""
from urllib.parse import urlsplit
import ipaddress

def assess(url):
    try:
        p=urlsplit(url); host=p.hostname or ''; port=p.port
    except ValueError: return ('block','Malformed address')
    if p.scheme in ('about','data'): return ('allow','Internal page')
    if p.scheme not in ('https','http') or not host or p.username is not None or p.password is not None:
        return ('block','Unsupported scheme or embedded credentials')
    if p.scheme=='http': return ('warn','Unencrypted HTTP connection')
    if any(label.startswith('xn--') for label in host.lower().split('.')) or not host.isascii():
        return ('warn','Internationalized hostname; verify the spelling')
    try: ipaddress.ip_address(host)
    except ValueError: return ('allow','No basic warning detected')
    return ('warn','IP address instead of a domain name')
