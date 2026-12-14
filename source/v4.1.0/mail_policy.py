"""Restrict the mail workspace to its isolated loopback origin."""
from urllib.parse import urlsplit

def mail_allowed(url):
    try:
        p = urlsplit(url)
        return p.scheme == 'http' and p.hostname == '127.0.0.1' and p.port == 8899 and p.username is None and p.password is None
    except ValueError:
        return False
