"""Regression tests: three mode variants, opt-outs and existing launch dispatch."""
from pathlib import Path
import ast
import tempfile
from native_app_theme import launch_environment

with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    env = {'QT_QPA_PLATFORM': 'wayland', 'QT_QPA_PLATFORMTHEME': '', 'PATH': '/usr/bin'}
    def entry(name, command, extra=''):
        file = root / (name+'.desktop')
        file.parent.mkdir(exist_ok=True, parents=True)
        file.write_text('[Desktop Entry]\nExec='+command+'\n'+extra)
        return {'path':str(file)}
    shot = entry('org.openshot.OpenShot', 'openshot-qt %F')
    for mode in ('classic', 'light', 'dark'):
        result = launch_environment({'mode':mode}, 'org.openshot.OpenShot.desktop', shot, env)
        assert result['GTK_THEME'] == 'Macaque '+mode.title()
        assert result['QT_QPA_PLATFORMTHEME'] == 'gtk3'
        assert result['QT_QPA_PLATFORM'] == 'wayland'
        assert 'GTK_THEME' not in env
    # XWayland compatibility and other explicitly chosen platform themes survive.
    xenv = dict(env, QT_QPA_PLATFORM='xcb', QT_QPA_PLATFORMTHEME='custom')
    assert launch_environment({'mode':'dark'}, 'shot', shot, xenv)['QT_QPA_PLATFORM'] == 'xcb'
    assert launch_environment({}, 'shot', shot, xenv)['QT_QPA_PLATFORMTHEME'] == 'custom'
    assert launch_environment({'external544':{'mode':'dark'}}, 'shot', shot, env)['GTK_THEME'] == 'Macaque Dark'
    assert launch_environment({}, 'shot', shot, dict(env, GTK_THEME='Macaque544-light'))['GTK_THEME'] == 'Macaque544-light'
    for cfg in ({'on':False}, {'native_theme':False}, {'apps':{'linux:shot':'original'}}, {'apps':{'linux:shot':'electron'}}):
        assert launch_environment({'external544':cfg}, 'shot', shot, env) == env
    for name,cmd,extra in [
        ('steam', 'steam steam://rungameid/1',''), ('flatpak/org.openshot', 'flatpak run org.openshot.OpenShot',''),
        ('snap', '/snap/bin/shotcut',''), ('wine', 'wine64 app.exe',''), ('appimage','/home/user/Editor.AppImage',''),
        ('wrapper','env CUSTOM=1 openshot-qt',''), ('activated','other','DBusActivatable=true\n')]:
        assert launch_environment({'mode':'dark'},name,entry(name,cmd,extra),env) == env
    assert launch_environment({}, 'missing', {'path':str(root/'missing')}, env) == env

# Check that the installed source actually wires the bridge before native dispatch.
tree = ast.parse(Path(__file__).with_name('linux_apps.py').read_text())
fn = next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='launch')
text = ast.unparse(fn)
assert text.index('launch_environment(d.state, key, item, env)') < text.index('openshot_target(item, env, files)')
assert "env['QT_QPA_PLATFORM'] = 'xcb'" in text
print('PASS: native app theme bridge, mode overrides, opt-outs, sandbox/game exclusions, and OpenShot backend')
