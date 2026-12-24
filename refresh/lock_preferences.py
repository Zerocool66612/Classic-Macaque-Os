"""Select a secure installed locker for the next lock, never an unlocked mode."""
import os
import tempfile
from pathlib import Path

ENGINES=('gtklock','swaylock')

def path():
    return Path(os.environ.get('XDG_CONFIG_HOME',Path.home()/'.config'))/'macaque'/'lock-engine'

def preferred_engine():
    try:
        value=path().read_text().strip()
    except (OSError,UnicodeError):
        return 'gtklock'
    return value if value in ENGINES else 'gtklock'

def set_engine(value):
    if value not in ENGINES:
        raise ValueError('Unsupported lock screen.')
    target=path()
    target.parent.mkdir(parents=True,exist_ok=True)
    fd,name=tempfile.mkstemp(prefix='.lock-engine-',dir=target.parent)
    try:
        with os.fdopen(fd,'w') as f:
            f.write(value+'\n')
        os.replace(name,target)
    finally:
        try:os.unlink(name)
        except FileNotFoundError:pass
