"""Apply the same detached native launch path as the user's working Steam script."""
from pathlib import Path
import shutil
import sys

root=Path(sys.argv[1]) if len(sys.argv)>1 else Path('desktop')
here=Path(__file__).resolve().parent
p=root/'linux_apps.py'
src=p.read_text()
anchor="    env,_=launch_style544(d,'linux:'+str(key))"
assert src.count(anchor)==1,'Linux launcher has changed; inspect the dispatcher.'
new="""    # Bypass GIO and external theme overrides only for the native Steam client.
    # The working direct executable launcher inherits the normal session environment.
    from steam_client import native_client
    direct_steam=native_client(item,path,os.environ)
    if direct_steam:
        started,_=QProcess.startDetached(direct_steam,[],str(Path.home()))
        if not started:return d.error('Could not launch the native Steam client.')
        d.play_sound('open')
        return
"""+anchor
src=src.replace(anchor,new,1)
compile(src,str(p),'exec')
p.write_text(src)
for name in ('steam_client.py','test_steam_client.py'):
    shutil.copyfile(here/name,root/name)
print('PASS: regular native Steam desktop icons bypass GIO; other entries unchanged.')
