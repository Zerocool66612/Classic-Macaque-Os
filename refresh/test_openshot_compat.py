"""Exercise the actual patched dispatcher and its native-OpenShot-only profile."""
from pathlib import Path
import ast,tempfile
from textwrap import indent
from unittest.mock import patch
from linux_app_compat import openshot_target

source=Path(__file__).with_name('linux_apps.py').read_text()
launch=next(node for node in ast.parse(source).body if isinstance(node,ast.FunctionDef) and node.name=='launch')
idx=next(i for i,node in enumerate(launch.body) if isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='openshot' for t in node.targets))
body=ast.unparse(ast.Module(body=launch.body[idx-1:idx+2],type_ignores=[]))
snippet=compile("def simulate(item,env,files,program,game):\n"+indent(body,'    ')+"\n    return program,args,env['QT_QPA_PLATFORM']",'<actual launch dispatcher>','exec')
scope={'Path':Path}
exec(snippet,scope)
def dispatch(item,files,game=None):
    return scope['simulate'](item,{'PATH':'/usr/bin','QT_QPA_PLATFORM':'wayland'},files,'/usr/bin/gio',game)

with tempfile.TemporaryDirectory() as tmp:
    root=Path(tmp)
    native=root/'org.openshot.OpenShot.desktop'
    native.write_text('[Desktop Entry]\nName=OpenShot Video Editor\nExec=openshot-qt %F\n')
    installed={'path':str(native)}
    other=root/'another.desktop'
    other.write_text('[Desktop Entry]\nName=Other\nExec=other %F\n')
    exported=root/'flatpak'/'org.openshot.OpenShot.desktop'
    exported.parent.mkdir()
    exported.write_text('[Desktop Entry]\nExec=flatpak run --command=openshot-qt org.openshot.OpenShot\n')
    with patch('linux_app_compat.shutil.which',return_value='/usr/bin/openshot-qt'):
        assert dispatch(installed,[])==('/usr/bin/openshot-qt',[],'xcb')
        assert dispatch(installed,['/tmp/project.osp'])==('/usr/bin/openshot-qt',['/tmp/project.osp'],'xcb')
        assert dispatch({'path':str(other)},[])==('/usr/bin/gio',['launch',str(other)],'wayland')
        assert dispatch({'path':str(exported)},[])==('/usr/bin/gio',['launch',str(exported)],'wayland')
        assert dispatch({'path':str(other)},[],('steam',['steam://rungameid/123']))==('steam',['steam://rungameid/123'],'wayland')
    shot=root/'org.macaque.Shot.desktop'
    shot.write_text('[Desktop Entry]\nName=Macaque Shot\nExec=macaque-shot %F\n')
    shot_item={'path':str(shot)}
    with patch('linux_app_compat.shutil.which',side_effect=lambda name,**kwargs:'/usr/bin/'+name):
        assert dispatch(shot_item,[])==('/usr/bin/macaque-shot',[],'xcb')
        assert dispatch(shot_item,['/tmp/video project.osp'])==('/usr/bin/macaque-shot',['/tmp/video project.osp'],'xcb')
        assert dispatch(installed,[])==('/usr/bin/openshot-qt',[],'xcb')
        shot.write_text('[Desktop Entry]\nExec=/usr/bin/macaque-shot %F\n')
        assert dispatch(shot_item,[])==('/usr/bin/macaque-shot',[],'xcb')
        shot.write_text('[Desktop Entry]\nExec=env macaque-shot %F\n')
        assert dispatch(shot_item,[])==('/usr/bin/gio',['launch',str(shot)],'wayland')
        shot.write_text('[Desktop Entry]\nExec=macaque-shot --unknown %F\n')
        assert dispatch(shot_item,[])==('/usr/bin/gio',['launch',str(shot)],'wayland')
        shot.write_text('[Desktop Entry]\nExec=macaque-shot %F\n')
    with patch('linux_app_compat.shutil.which',return_value=None):
        assert openshot_target(shot_item,{'PATH':'/usr/bin'},[]) is None
        assert openshot_target(installed,{'PATH':'/usr/bin'},[]) is None
print('PASS: native OpenShot and Macaque Shot use XWayland, file arguments survive, Steam and other launch paths are unchanged')
