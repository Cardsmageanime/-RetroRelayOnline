"""Windows packaging entry for Infinity Classic Gold, version unchanged."""
import sys
from pathlib import Path
from visual_launcher import run


def main():
    try:
        run()
    except Exception as exc:
        # Windowed executables lack a console; report startup failure visibly.
        if sys.platform == 'win32':
            import ctypes
            ctypes.windll.user32.MessageBoxW(None, str(exc), 'Retro Relay Online — startup error', 0x10)
        else:
            print(str(exc), file=sys.stderr)
        raise SystemExit(1)


if __name__ == '__main__':
    main()
