"""Apply the scoped OpenShot profile to the package-derived 0.54.15 Linux launcher."""
from pathlib import Path
import shutil,ast

p=Path('desktop/linux_apps.py')
s=p.read_text()
anchor="""    game=None if files else steam_target546(item,env)
    if game:
"""
assert s.count(anchor)==1,'Package-derived launch dispatcher changed; inspect before patching'
s=s.replace(anchor,"""    game=None if files else steam_target546(item,env)
    from linux_app_compat import openshot_target
    openshot=openshot_target(item,env,files)
    if openshot:
        env['QT_QPA_PLATFORM']='xcb'
        program,args=openshot
    elif game:
""")
ast.parse(s);p.write_text(s)
shutil.copyfile('refresh/linux_app_compat.py','desktop/linux_app_compat.py')
shutil.copyfile('refresh/test_openshot_compat.py','desktop/test_openshot_compat.py')
p=Path('iso/0100-macaque.hook.chroot');s=p.read_text()
needle='python3 test_strip_favorites.py'
assert s.count(needle)==1
p.write_text(s.replace(needle,needle+'\nQT_QPA_PLATFORM=offscreen MACAQUE_SILENT=1 python3 test_openshot_compat.py'))
print('Prepared OpenShot-specific XWayland app launcher profile.')
