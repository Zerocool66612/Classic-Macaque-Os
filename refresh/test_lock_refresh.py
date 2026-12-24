"""Use fake lockers only; never lock the CI runner."""
import os
import sys
import tempfile
import subprocess
from pathlib import Path
sys.path.insert(0,str(Path('desktop').resolve()))
from lock_preferences import preferred_engine,set_engine,path

launcher=Path('iso/wayland/macaque-lock').resolve()
with tempfile.TemporaryDirectory() as tmp:
    root=Path(tmp)
    cfg=root/'config'
    os.environ['XDG_CONFIG_HOME']=str(cfg)
    env=dict(os.environ,PATH=tmp,XDG_SESSION_TYPE='wayland',WAYLAND_DISPLAY='wayland-test',XDG_RUNTIME_DIR='')
    for name in ('gtklock','swaylock','logger'):
        p=root/name
        p.write_text('#!/bin/sh\n'+('exit 0\n' if name=='logger' else 'printf "%s\\n" '+name+' "$@"\n'))
        p.chmod(0o755)
    def run():
        return subprocess.check_output(['/bin/sh',str(launcher)],env=env,text=True)
    assert preferred_engine()=='gtklock'
    assert run().startswith('gtklock\n')
    set_engine('swaylock')
    assert preferred_engine()=='swaylock'
    assert run().startswith('swaylock\n')
    (root/'swaylock').unlink()
    assert run().startswith('gtklock\n')
    set_engine('gtklock')
    path().write_text('invalid\n')
    assert preferred_engine()=='gtklock' and run().startswith('gtklock\n')
    try:set_engine('none')
    except ValueError:pass
    else:raise AssertionError('Unsafe option accepted')
    assert path().read_text()=='invalid\n'
    (root/'swaylock').write_text('#!/bin/sh\nprintf "swaylock\\n"\n')
    (root/'swaylock').chmod(0o755)
    (root/'gtklock').unlink()
    assert run().startswith('swaylock\n')
print('PASS: themed and compatibility lockers, preference validation and missing-locker fallback')
