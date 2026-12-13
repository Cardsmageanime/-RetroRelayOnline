"""Process integration for original applications; no shell execution."""
import json
import os
import subprocess
from pathlib import Path
from urllib.request import build_opener, ProxyHandler
from urllib.error import URLError
import socket

MAIL_URL = 'http://127.0.0.1:8899/'

class Components:
    def __init__(self, root):
        self.root = Path(root)
        self.specs = json.loads((self.root / 'sources.json').read_text(encoding='utf-8-sig'))
        self.processes = {}

    def running(self, name):
        p = self.processes.get(name)
        return p is not None and p.poll() is None

    def start(self, name):
        if self.running(name):
            return
        spec = self.specs[name]
        folder = Path(spec['folder'])
        command = spec['command']
        if not folder.is_dir() or not Path(command[0]).is_file():
            raise FileNotFoundError(f'{name}: configured application missing')
        env = os.environ.copy()
        if name == 'mail':
            with socket.socket() as sock:
                if sock.connect_ex(('127.0.0.1', 8899)) == 0:
                    raise RuntimeError('Mail port 8899 is occupied. Stop the other service first.')
            env.update(RR_HOST='127.0.0.1', RR_PORT='8899')
        with (self.root / (name + '.log')).open('a', encoding='utf-8') as log:
            self.processes[name] = subprocess.Popen(command, cwd=folder, env=env, stdout=log, stderr=subprocess.STDOUT)

    def mail_ready(self):
        if not self.running('mail'):
            return False
        try:
            with build_opener(ProxyHandler({})).open(MAIL_URL, timeout=0.2) as response:
                return response.status == 200
        except (OSError, URLError):
            return False

    def status(self):
        return '\n'.join(f'{name}: ' + ('running' if self.running(name) else 'not running') for name in self.specs)

    def stop_mail(self):
        if self.running('mail'):
            p = self.processes['mail']
            p.terminate()
            try:
                p.wait(timeout=3)
            except subprocess.TimeoutExpired:
                p.kill()
                p.wait(timeout=3)
