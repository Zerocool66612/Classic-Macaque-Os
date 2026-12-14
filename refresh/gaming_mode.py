"""Steam game detection. Only retain a PID while its game marker is present."""
import os
from pathlib import Path
import subprocess

def game(p):
    try:
        if p.stat().st_uid != os.getuid(): return False
        if (p/'comm').read_text().strip().lower() in {
            'steam','steamwebhelper','steamservice','steam-runtime-s','gameoverlayui',
            'wineserver','wineserver64','services.exe','explorer.exe','winedevice.exe',
            'plugplay.exe','rpcss.exe','svchost.exe','conhost.exe','steam.exe'}: return False
        with (p/'environ').open('rb') as stream:
            for item in stream.read(262144).split(b'\0'):
                key,_,value=item.partition(b'=')
                if key in (b'SteamGameId', b'STEAM_COMPAT_APP_ID') and value.isdigit() and value.strip(b'0') and value != b'753':
                    return True
    except OSError: pass
    return False

def detect(previous=None,root=Path('/proc')):
    if previous and game(previous): return previous
    try:return next((p for p in root.iterdir() if p.name.isdigit() and game(p)),None)
    except OSError:return None

def flag():
    return Path(os.environ.get('XDG_CONFIG_HOME') or Path.home()/'.config')/'macaque/gaming-disabled'

def set_enabled(on):
    f=flag()
    if on:f.unlink(missing_ok=True)
    else:
        f.parent.mkdir(parents=True,exist_ok=True)
        f.touch()

def inhibit():
    try:
        return subprocess.Popen(['systemd-inhibit','--what=idle','--who=Macaque Gaming Mode',
            '--why=Steam game running','--mode=block','/bin/cat'],stdin=subprocess.PIPE,stdout=subprocess.DEVNULL)
    except OSError:return None

def release(proc):
    if proc:
        proc.stdin.close()
        try:proc.wait(timeout=2)
        except subprocess.TimeoutExpired:proc.terminate()
