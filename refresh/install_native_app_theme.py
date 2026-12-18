"""Install the native GTK/Qt theme bridge into the package-derived desktop."""
from pathlib import Path
import ast
import shutil

def replace(path, old, new):
    p = Path(path)
    text = p.read_text()
    assert text.count(old) == 1, (path, old, text.count(old))
    p.write_text(text.replace(old, new, 1))

replace('desktop/linux_apps.py',
        "    program=shutil.which('gio',path=env['PATH'])",
        "    from native_app_theme import launch_environment\n"
        "    env=launch_environment(d.state,key,item,env)\n"
        "    program=shutil.which('gio',path=env['PATH'])")
replace('desktop/theme.py',
        "    check('linux','Also apply GTK styling to Linux menu apps launched via gio',False)",
        "    check('native_theme','Match installed Linux apps to the desktop (GTK and Qt)',True)\n"
        "    check('linux','Apply additional GTK widget styling to Linux menu apps',False)")
replace('desktop/theme.py',
        "Match Macaque desktop theme for AppImages",
        "Match Macaque desktop theme for external applications")
shutil.copyfile('refresh/native_app_theme.py','desktop/native_app_theme.py')
shutil.copyfile('refresh/test_native_app_theme.py','desktop/test_native_app_theme.py')
p = Path('iso/packages.txt')
packages = ['qt5-gtk-platformtheme', 'qt6-gtk-platformtheme']
p.write_text(p.read_text()+'\n# GTK platform integration for installed Qt applications\n'+'\n'.join(x for x in packages if x not in p.read_text().splitlines())+'\n')
p = Path('build-desktop-deb.py')
s = p.read_text()
assert s.count('dependencies=') == 1
p.write_text(s.replace('dependencies=', 'dependencies='+repr(packages)+'+', 1))
replace('iso/0100-macaque.hook.chroot',
        'python3 test_openshot_compat.py',
        'python3 test_openshot_compat.py\nQT_QPA_PLATFORM=offscreen MACAQUE_SILENT=1 python3 test_native_app_theme.py')
for path in ('desktop/linux_apps.py','desktop/theme.py','desktop/native_app_theme.py','desktop/test_native_app_theme.py','build-desktop-deb.py'):
    ast.parse(Path(path).read_text())
print('Prepared native Linux GTK/Qt theme bridge; OpenShot XWayland dispatch preserved.')
