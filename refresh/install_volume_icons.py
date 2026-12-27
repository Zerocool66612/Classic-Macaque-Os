"""Keep one desktop icon for each already-discovered fixed data volume."""
from pathlib import Path
import shutil

root = Path('desktop')
shutil.copyfile('refresh/desktop_volumes.py', root/'desktop_volumes.py')
def patch(file, old, new):
    path = root/file
    text = path.read_text()
    assert text.count(old) == 1, (file, old, text.count(old))
    updated = text.replace(old, new)
    compile(updated, str(path), 'exec')
    path.write_text(updated)

patch('removable_drives.py',
      '            if volumes != self.d.disk.fixed_volumes:',
      '''            from desktop_volumes import mounted_identities
            identities = mounted_identities(disks)
            changed = identities != getattr(self, 'fixed_volume_identities', {})
            self.fixed_volume_identities = identities
            if changed or volumes != self.d.disk.fixed_volumes:''')
patch('desktop.py',
      '''        for mount, (name, _) in self.disk.fixed_volumes.items():
            if self.disk.fixed_volume(mount) == Path(mount):
                self.add_volume_icon('fixed:' + mount, {'name': name, 'mounts': [mount]}, fixed=True)''',
      '''        from desktop_volumes import already_represented
        for mount, (name, _) in self.disk.fixed_volumes.items():
            if self.disk.fixed_volume(mount) == Path(mount) and not already_represented(self, mount):
                self.add_volume_icon('fixed:' + mount, {'name': name, 'mounts': [mount]}, fixed=True)''')
