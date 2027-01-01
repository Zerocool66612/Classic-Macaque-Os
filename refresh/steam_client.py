"""Match only the ordinary native Steam client entry, not games or wrapper apps."""
import configparser
import shlex
import shutil
from pathlib import Path

NATIVE_COMMANDS={'steam','/usr/games/steam','/usr/bin/steam','/usr/local/bin/steam'}
NATIVE_PATHS=NATIVE_COMMANDS-{'steam'}

def native_client(item,path,env):
    """Return the installed Steam executable for an ordinary click on its icon."""
    if path is not None or item.get('id')!='steam.desktop':
        return None
    entry=Path(item.get('path',''))
    if entry.name!='steam.desktop':
        return None
    if any(part.casefold() in ('flatpak','snap') for part in (*entry.parts,*entry.resolve().parts)):
        return None
    try:
        parser=configparser.ConfigParser(interpolation=None,strict=False)
        with entry.open(encoding='utf-8') as stream:
            parser.read_file(stream)
        section=parser['Desktop Entry']
        if section.get('Path') or section.getboolean('DBusActivatable',False):
            return None
        command=shlex.split(section['Exec'])
    except (OSError,ValueError,KeyError,configparser.Error):
        return None
    if not command or command[0] not in NATIVE_COMMANDS or command[1:] not in ([],['%U'],['%u']):
        return None
    # Debian uses /usr/games, which is not always on a GUI session PATH.
    search=env.get('PATH','')+':/usr/games:/usr/local/bin:/usr/bin'
    program=shutil.which(command[0],path=search)
    return program if program in NATIVE_PATHS else None
