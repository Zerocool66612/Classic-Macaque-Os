"""Narrow compatibility profiles for explicitly selected Linux desktop entries."""
import configparser
from pathlib import Path
import shlex,shutil

def openshot_command(item):
    """Use XWayland for the Debian OpenShot Qt launcher, not Flatpak/AppImage."""
    path=Path(item.get('path',''))
    if 'openshot' not in path.name.casefold() or 'flatpak' in path.parts:
        return None
    try:
        parser=configparser.ConfigParser(interpolation=None,strict=False)
        parser.read(path,encoding='utf-8')
        command=shlex.split(parser['Desktop Entry'].get('Exec',''))
    except (OSError,ValueError,KeyError,configparser.Error):
        return None
    if not any(Path(token).name=='openshot-qt' for token in command):
        return None
    executable=shutil.which('openshot-qt')
    if not executable:return None
    return ['/usr/bin/env','QT_QPA_PLATFORM=xcb',executable]
