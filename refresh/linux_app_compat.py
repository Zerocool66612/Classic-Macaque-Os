"""Narrow compatibility profiles for explicitly selected Linux desktop entries."""
import configparser
from pathlib import Path
import shlex,shutil

def openshot_target(item,env,files):
    """Use the native OpenShot or Macaque Shot Qt launcher, not Flatpak/AppImage."""
    path=Path(item.get('path',''))
    if any(part.casefold() in ('flatpak', 'snap') for part in path.parts + path.resolve().parts):
        return None
    if path.name == 'org.macaque.Shot.desktop':
        target = 'macaque-shot'
    elif 'openshot' in path.name.casefold():
        target = 'openshot-qt'
    else:
        return None
    try:
        parser=configparser.ConfigParser(interpolation=None,strict=False)
        parser.read(path,encoding='utf-8')
        command=shlex.split(parser['Desktop Entry'].get('Exec',''))
    except (OSError,ValueError,KeyError,configparser.Error):
        return None
    if target == 'macaque-shot':
        # Only the package's native command and optional file field code.
        # Do not reinterpret arbitrary wrappers or shell commands.
        if not command or command[0] not in ('macaque-shot', '/usr/bin/macaque-shot'):
            return None
        if command[1:] not in ([], ['%F'], ['%f']):
            return None
    elif not any(Path(token).name == target for token in command):
        return None
    executable=shutil.which(target,path=env.get('PATH'))
    if not executable:return None
    return executable,list(files)
