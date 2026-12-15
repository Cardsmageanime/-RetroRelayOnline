"""Offline package consistency checks and non-destructive recovery drills."""
import hashlib
import json
import re
from pathlib import Path

VERSION = '200.0.0'
MANIFEST = 'SOURCE_MANIFEST.json'
MAX_FILE = 16 * 1024 * 1024
MAX_MANIFEST = 128 * 1024


def digest_file(path):
    path = Path(path)
    if path.is_symlink() or not path.is_file():
        raise ValueError('Expected an ordinary source file')
    digest = hashlib.sha256()
    size = 0
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(65536), b''):
            size += len(chunk)
            if size > MAX_FILE:
                raise ValueError('Source file exceeds size limit')
            digest.update(chunk)
    return {'size': size, 'sha256': digest.hexdigest()}


def verify_source(root, expected_names=None):
    """Check package consistency, not authenticity; no file is executed."""
    root = Path(root)
    manifest = root / MANIFEST
    if manifest.is_symlink():
        raise ValueError('Manifest must not be a symbolic link')
    with manifest.open('rb') as stream:
        raw = stream.read(MAX_MANIFEST + 1)
    if len(raw) > MAX_MANIFEST:
        raise ValueError('Manifest too large')
    data = json.loads(raw)
    if not isinstance(data, dict) or set(data) != {'format', 'version', 'files'} or data['format'] != 'rr-source-1' or data['version'] != VERSION:
        raise ValueError('Unsupported source manifest')
    entries = data['files']
    if not isinstance(entries, dict) or not 1 <= len(entries) <= 500:
        raise ValueError('Invalid source file list')
    if expected_names is not None and set(entries) != set(expected_names):
        raise ValueError('Source file list mismatch')
    for name, metadata in entries.items():
        if (name != '.gitattributes' and not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]{0,100}', name)) or name == MANIFEST or '..' in name:
            raise ValueError('Invalid source filename')
        if not isinstance(metadata, dict) or set(metadata) != {'size', 'sha256'} or type(metadata['size']) is not int or not 0 <= metadata['size'] <= MAX_FILE or not isinstance(metadata['sha256'], str) or not re.fullmatch(r'[0-9a-f]{64}', metadata['sha256']):
            raise ValueError('Invalid source metadata')
        if digest_file(root / name) != metadata:
            raise ValueError('Source mismatch: ' + name)
    return len(entries)


def recovery_drill(path, password):
    from genesis import decode_database_backup
    return len(decode_database_backup(path, password))


def health_summary(db):
    """Aggregate counts only; never expose titles, addresses or credentials."""
    result = {'Database quick check': 'OK' if db.execute('PRAGMA quick_check(1)').fetchone() == ('ok',) else 'FAILED',
              'Foreign key check': 'OK' if db.execute('PRAGMA foreign_key_check').fetchone() is None else 'FAILED'}
    tables = {row[0] for row in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    for label, table in [('Workspaces', 'profiles'), ('Library entries', 'fusion_library'), ('Local drafts', 'fusion_drafts'), ('Tasks', 'quantum_tasks')]:
        result[label] = db.execute(f'SELECT COUNT(*) FROM {table}').fetchone()[0] if table in tables else 'Unavailable'
    return result


if __name__ == '__main__':
    import sys
    try:
        print(f'Source consistency verified: {verify_source(Path(__file__).resolve().parent, sys.argv[1:] or None)} files')
    except (OSError, ValueError, RecursionError) as exc:
        print(f'Source verification failed: {exc}', file=sys.stderr)
        sys.exit(1)
