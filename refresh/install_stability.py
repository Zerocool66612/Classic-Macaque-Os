"""Apply the 0.56 reliability layer after the verified 0.54.15 payload and earlier refreshes."""
from pathlib import Path
import shutil
import sys
root=Path(sys.argv[1]) if len(sys.argv)>1 else Path('desktop')
here=Path(__file__).resolve().parent

def patch(name,old,new):
    p=root/name;s=p.read_text()
    if s.count(old)!=1:raise ValueError(f'{name}: expected exactly one anchor: {old!r}, got {s.count(old)}')
    s=s.replace(old,new,1);compile(s,str(p),'exec');p.write_text(s)

for name in ('power_request.py','session_supervisor.py','session_helpers.py','test_stability.py'):
    shutil.copyfile(here/name,root/name)
patch('session_actions.py','import os\n','import os,sys\nfrom pathlib import Path\n')
patch('session_actions.py',"    return ['systemctl',action]","    return [sys.executable,str(Path(__file__).with_name('power_request.py')),action]")
patch('test_session_actions.py','import os,tempfile\n','import os,tempfile,sys\n')
# Preserve the existing UI tests' explicit expected command comparisons.
p=root/'test_session_actions.py';s=p.read_text()
for action in ('poweroff','reboot'):
    old="['systemctl','"+action+"']";new="[sys.executable,str(Path(actions.__file__).with_name('power_request.py')),'"+action+"']"
    assert s.count(old)==2,(action,s.count(old));s=s.replace(old,new)
compile(s,str(p),'exec');p.write_text(s)
base_session='''            desktop=subprocess.Popen([sys.executable,str(ROOT/'desktop.py')],env=env,stdout=log,stderr=log);children.append(desktop)
            def stopped(*_):
                if desktop.poll() is None:desktop.terminate()
            signal.signal(signal.SIGTERM,stopped);signal.signal(signal.SIGINT,stopped)
            code=desktop.wait()'''
refined_session=base_session.replace('            def stopped(*_):','            stopping=False\n            def stopped(*_):\n                nonlocal stopping\n                stopping=True').replace('            code=desktop.wait()', '''            code=desktop.wait()
            if code and not stopping and not safe and '--preview' not in sys.argv and code not in (-signal.SIGTERM,-signal.SIGINT,-signal.SIGHUP):
                log.write(b'Desktop exited unexpectedly. Retrying once.\\n')
                desktop=subprocess.Popen([sys.executable,str(ROOT/'desktop.py')],env=env,stdout=log,stderr=log)
                children.append(desktop)
                if stopping:desktop.terminate()
                code=desktop.wait()''')
# The production build already applies refresh/refine.py. Replace its full guarded retry,
# not only the earlier source checkout's shorter block.
source=(root/'wayland_session.py').read_text()
anchor=refined_session if source.count(refined_session)==1 else base_session
patch('wayland_session.py',anchor, '''            from session_supervisor import supervise
            code=supervise([sys.executable,str(ROOT/'desktop.py')],env,log,allow_recovery=not safe and '--preview' not in sys.argv)''')
patch('wayland_session.py',"            if code and shutil.which('foot'):","            if code not in (0,-signal.SIGTERM,-signal.SIGINT,-signal.SIGHUP) and shutil.which('foot'):")
patch('run_checks.py','checks=[',"checks=['test_stability.py',")
old="  'services.txt':command(['systemctl'"
new="""  'power-session.txt':command(['loginctl','show-session','self','-p','Active','-p','State','-p','Remote','-p','Type','-p','Class'])+'\\nReboot authorization: '+command(['/usr/bin/busctl','--system','--timeout=5s','call','org.freedesktop.login1','/org/freedesktop/login1','org.freedesktop.login1.Manager','CanReboot'])+'\\nShutdown authorization: '+command(['/usr/bin/busctl','--system','--timeout=5s','call','org.freedesktop.login1','/org/freedesktop/login1','org.freedesktop.login1.Manager','CanPowerOff']),
"""+old
patch('diagnostics_backend.py',old,new)
print('PASS: power requests, bounded safe desktop relaunch, diagnostics and regression checks integrated.')
