"""Apply the scoped OpenShot profile to the package-derived Linux launcher."""
from pathlib import Path
import shutil,ast

p=Path('desktop/linux_apps.py')
s=p.read_text()
anchor="    if not shutil.which('gio'):return d.error('The Linux application launcher (gio) is unavailable.')"
assert s.count(anchor)==1,'Linux app launcher changed; inspect before patching'
s=s.replace(anchor,'''    from linux_app_compat import openshot_command
    command=openshot_command(item)
    if command:
        ok,_=QProcess.startDetached(command[0],command[1:])
        if not ok:d.error('Could not start OpenShot with XWayland.')
        return
'''+anchor)
ast.parse(s);p.write_text(s)
shutil.copyfile('refresh/linux_app_compat.py','desktop/linux_app_compat.py')
shutil.copyfile('refresh/test_openshot_compat.py','desktop/test_openshot_compat.py')
p=Path('iso/0100-macaque.hook.chroot');s=p.read_text()
needle='python3 test_strip_favorites.py'
assert s.count(needle)==1
p.write_text(s.replace(needle,needle+'\nQT_QPA_PLATFORM=offscreen MACAQUE_SILENT=1 python3 test_openshot_compat.py'))
print('Prepared OpenShot-specific XWayland app launcher profile.')
