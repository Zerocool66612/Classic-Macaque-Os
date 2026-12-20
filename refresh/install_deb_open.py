"""Overlay package opening on the verified desktop before packaging."""
from pathlib import Path
import shutil
root=Path('desktop')
def patch(path, old, new):
    p=root/path
    s=p.read_text()
    assert s.count(old)==1, (path,old,s.count(old))
    p.write_text(s.replace(old,new))
shutil.copyfile('refresh/deb_installer.py',root/'deb_installer.py')
shutil.copyfile('refresh/test_deb_installer.py',root/'test_deb_installer.py')
patch('desktop.py', "            if path.suffix.lower() == '.appimage':", """            if path.suffix.lower() == '.deb':
                from deb_installer import open_package
                return open_package(self, path)
            if path.suffix.lower() == '.appimage':""")
patch('context_actions.py', "            action('Open',lambda:[(opener or self.open_item)(p) for p in paths])", """            action('Open',lambda:[(opener or self.open_item)(p) for p in paths])
            if len(paths)==1 and paths[0].is_file() and paths[0].suffix.lower()=='.deb':
                from deb_installer import open_package
                action('Install Package…',lambda:open_package(self,paths[0]))""")
