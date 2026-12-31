"""Install removable-drive file-management support into the verified desktop."""
from pathlib import Path
import shutil

root = Path('desktop')
for name in ('removable_file_access.py', 'test_removable_file_access.py'):
    shutil.copyfile(Path('refresh') / name, root / name)

def patch(file, old, new):
    path = root / file
    text = path.read_text()
    assert text.count(old) == 1, (file, old, text.count(old))
    updated = text.replace(old, new)
    compile(updated, str(path), 'exec')
    path.write_text(updated)

patch('model.py', '        self.fixed_volumes = {}',
      '        self.fixed_volumes = {}\n        self.removable_volumes = {}')
patch('model.py', '    def writable_folder(self, path):', '''    def removable_volume(self, path):
        from removable_file_access import mounted_volume
        return mounted_volume(self.removable_volumes, path)

    def data_volume(self, path):
        return self.removable_volume(path) or self.fixed_volume(path)

    def delete_removable(self, path):
        # Called only after the UI obtains explicit permanent-delete consent.
        path = self.editable_file(path)
        if not self.removable_volume(path):
            raise ValueError('This removable drive is no longer mounted.')
        if path.is_dir():
            shutil.rmtree(path)
        else:
            path.unlink()

    def writable_folder(self, path):''')
patch('model.py', '        path = Path(path).resolve()\n        if path == self.appimages:',
      """        from removable_file_access import claimed
        original = Path(os.path.abspath(path))
        path = original.resolve()
        if claimed(self.removable_volumes, original) and (path != original or not self.removable_volume(path)):
            raise ValueError('This removable drive or folder has changed.')
        if path == self.appimages:""")
patch('model.py', '        if self.fixed_volume(path) is None:',
      '''        if self.removable_volume(path):
            if not self.writable_volume_path(path) or not path.is_dir():
                raise ValueError('This removable drive or folder is read only.')
            return path
        if self.fixed_volume(path) is None:''')
patch('model.py', '        mount = self.fixed_volume(path)\n        return bool',
      '''        if self.removable_volume(path):
            from removable_file_access import writable
            return writable(self.removable_volumes, path)
        mount = self.fixed_volume(path)
        return bool''')
patch('model.py', '        mount = self.fixed_volume(original.parent)',
      '''        from removable_file_access import claimed, safe_item
        if claimed(self.removable_volumes, original):
            resolved = safe_item(self.removable_volumes, original)
            if not self.writable_volume_path(resolved.parent):
                raise ValueError('This removable drive or folder is read only.')
            return resolved
        mount = self.fixed_volume(original.parent)''')
patch('model.py', '        if self.fixed_volume(path):', '        if self.data_volume(path):')
patch('model.py', '        if self.fixed_volume(path) or self.fixed_volume(parent):',
      '        if self.data_volume(path) or self.data_volume(parent):')
patch('model.py', "        if not name.strip() or name in ('.','..')", "        if not name.strip() or name.strip() in ('.','..')")
patch('removable_drives.py', '            if not ok:return\n            try:disks=json.loads(text)',
      '''            if not ok:
                if self.d.disk.removable_volumes:
                    self.d.disk.removable_volumes = {}
                    self.d.disk_changed.emit()
                return
            try:disks=json.loads(text)''')
patch('removable_drives.py', "            if disks!=self.disks:",
      '''            from removable_file_access import registrations
            volumes = registrations(disks)
            changed = volumes != self.d.disk.removable_volumes
            self.d.disk.removable_volumes = volumes
            if disks!=self.disks:''')
patch('removable_drives.py',
      '        self.job.done.connect(finish)\nclass RemovableDrives',
      '            if changed:self.d.disk_changed.emit()\n        self.job.done.connect(finish)\nclass RemovableDrives')
patch('removable_drives.py', 'Open browses the volume read only.',
      'Open allows normal file management on writable media. Delete requires confirmation and is permanent on removable drives.')
patch('desktop.py', '        moved = 0\n        failures = []\n        handled = set()\n        paths=list(paths)',
      '''        moved = 0
        deleted = 0
        failures = []
        handled = set()
        paths=list(paths)
        # Never silently turn a Trash request into irreversible deletion.
        removable = [p for p in paths if self.disk.removable_volume(Path(p).parent)]
        approved = {p: self.disk.removable_volumes[str(self.disk.removable_volume(Path(p).parent))]
                    for p in removable if self.disk.removable_volume(Path(p).parent)}
        if removable:
            names = ', '.join(Path(p).name for p in removable[:5])
            if len(removable) > 5: names += ', …'
            question = ('Permanently delete %d selected item(s) from removable media?\\n\\n%s\\n\\n'
                        'These items cannot be recovered from Macaque Trash.' % (len(removable), names))
            if QMessageBox.question(self, 'Delete from removable drive?', question,
                                    QMessageBox.Yes|QMessageBox.No, QMessageBox.No) != QMessageBox.Yes:
                return''')
patch('desktop.py', '                if self.disk.fixed_volume(path):\n                    result =',
      '''                if self.disk.removable_volume(path):
                    current = self.disk.removable_volumes.get(str(self.disk.removable_volume(path)))
                    if entry not in approved or current != approved[entry]:
                        raise ValueError('Drive changed. Select the item and confirm deletion again.')
                    self.disk.delete_removable(path)
                    deleted += 1
                    continue
                if self.disk.fixed_volume(path):
                    result =''')
patch('desktop.py', '        if moved or failures:\n', '        if moved or deleted or failures:\n')
patch('desktop.py', "        if failures:\n            self.error('Some items could not be moved to Trash.",
      "        if deleted:self.notify('Deleted from removable drive', f'{deleted} item(s).', sound=False)\n        if failures:\n            self.error('Some items could not be removed.")
patch('removable_backend.py', "'size':n.get('size',0),'mounts':mounts,",
      "'size':n.get('size',0),'fstype':n.get('fstype',''),'mounts':mounts,")
patch('desktop.py', "    def volume_menu(self, volume, button, pos, open_volume, fixed=False):",
      """    def volume_properties(self, volume):
        from removable_file_access import volume_details
        details = volume_details(self.disk, volume, self.format_bytes)
        return self.text_window('Properties — '+volume['name'], details, (460, 360))

    def volume_menu(self, volume, button, pos, open_volume, fixed=False):""")
patch('desktop.py', "        menu.addAction('Open', open_volume)\n        if not fixed:",
      "        menu.addAction('Open', open_volume)\n        menu.addAction('Properties…', lambda: self.volume_properties(volume))\n        if not fixed:")
patch('desktop.py', "        button.setToolTip('Open in Macaque Files' if fixed else",
      """        if volume['mounts'] and self.folder_writable(Path(volume['mounts'][0])):
            button.setProperty('dropTarget', volume['mounts'][0])
        button.setToolTip('Open in Macaque Files' if fixed else""")
patch('context_actions.py', "            action('Move to Trash',lambda:self.trash_paths(paths),mutable);menu.addSeparator()",
      """            label = 'Delete Permanently…' if any(self.disk.removable_volume(p.parent) for p in paths) else 'Move to Trash'
            action(label,lambda:self.trash_paths(paths),mutable);menu.addSeparator()""")
patch('applications.py', '        seen = set()\n        for title, path in roots:',
      '''        roots += [(record[0], Path(mount)) for mount, record in self.d.disk.removable_volumes.items()
                  if self.d.disk.removable_volume(mount) == Path(mount)]
        seen = set()
        for title, path in roots:''')
patch('applications.py', "            location_status = 'Mounted drive · writable' if self.writable else",
      """            location_status = ('Removable drive · writable' if self.writable else 'Removable drive · read only') if self.d.disk.removable_volume(self.path) else 'Mounted drive · writable' if self.writable else""")
# Existing cross-device moves fail EXDEV. For drag/drop only, copy by default
# between removable media and Macaque HD (or between two different volumes).
patch('file_drag_compat.py', '    # Normal Home folders allow copy import/export, not delete or move.',
      '''    target_volume = disk.data_volume(target)
    if any(disk.data_volume(p) != target_volume for p in paths):
        return True
    # Normal Home folders allow copy import/export, not delete or move.''')
# Allow copy-out from read-only removable media without granting write access.
patch('file_drag_compat.py', '        result = visible_home_path(disk, original)\n        if result == Path.home().resolve():',
      '''        if disk.removable_volume(original.parent):
            from removable_file_access import safe_item
            result = safe_item(disk.removable_volumes, original)
            if disk.is_system_path(original):
                raise ValueError('This system item is protected.')
        else:
            result = visible_home_path(disk, original)
        if result == Path.home().resolve():''')
print('Removable file management installed.')
