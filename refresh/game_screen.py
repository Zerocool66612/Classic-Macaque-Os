"""One fullscreen request per identified Steam game, without changing display modes."""
import os
from pathlib import Path
import subprocess
import time
import gaming_mode

def marker():
    from session_control import socket_path
    return Path(socket_path()+'.gaming')

def active():
    try:return abs(time.time()-marker().stat().st_mtime)<5
    except (OSError,ValueError):return False

def opt_out():
    return gaming_mode.flag().with_name('game-fullscreen-disabled')

def enable(on):
    file=opt_out()
    if on:file.unlink(missing_ok=True)
    else:
        file.parent.mkdir(parents=True,exist_ok=True)
        file.touch()

def app_id(proc):
    try:
        with (proc/'environ').open('rb') as f:raw=f.read(262144)
    except OSError:return None
    ids={}
    for pair in raw.split(b'\0'):
        k,_,v=pair.partition(b'=')
        if k in (b'SteamAppId',b'STEAM_COMPAT_APP_ID',b'SteamGameId') and v.isdigit() and len(v)<=10 and 0<int(v)<2**32 and int(v)!=753:
            ids[k]=str(int(v))
    for k in (b'SteamAppId',b'STEAM_COMPAT_APP_ID',b'SteamGameId'):
        if k in ids:return 'steam_app_'+ids[k]

def matches(action,app,*states):
    try:
        return subprocess.run(['wlrctl','toplevel',action,'app_id:'+app,*['state:'+v for v in states]],
            timeout=1,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode==0
    except (OSError,subprocess.TimeoutExpired):return False

class Session:
    def __init__(self):
        self.done=set()
        self.last=None
        self.focused=0
    def update(self,proc):
        try:
            if proc:marker().touch(mode=0o600)
            else:marker().unlink(missing_ok=True)
        except (ValueError,OSError):pass
        if not proc:
            self.done.clear()
            self.last=None
            self.focused=0
            return
        if opt_out().exists():return
        app=app_id(proc)
        if not app or app in self.done:return
        if not matches('find',app,'active'):
            self.focused=0
            return
        if self.last!=app:
            self.last=app
            self.focused=0
        self.focused+=1
        if matches('find',app,'active','fullscreen'):
            self.done.add(app)
        elif self.focused>=3 and matches('fullscreen',app,'active','unfullscreen'):
            self.done.add(app)
