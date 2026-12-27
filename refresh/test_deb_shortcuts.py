"""Regression for protected Applications, symlink and collision handling."""
import json, sys, tempfile
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch
import deb_installer as installer

suffix = '.macaque-launcher'
info = {'package': 'macaque-shot', 'version': '0.1.0'}
items = {'org.macaque.Shot.desktop': {'name': 'Macaque Shot'}}
with tempfile.TemporaryDirectory() as temp:
    root = Path(temp)/'Macaque HD'
    root.mkdir()
    folder = root/'Applications'
    folder.mkdir()
    d = Mock()
    d.disk.root = root
    d.disk.writable_folder.side_effect = ValueError('This system item is protected.')
    with patch.dict(sys.modules, {'linux_apps': SimpleNamespace(SUFFIX=suffix)}), \
         patch.object(installer, 'installed_package', return_value=True), \
         patch.object(installer, 'owned_launchers', return_value=items):
        assert installer.register_shortcuts(d, info) == 1
        shortcut = folder/('Macaque Shot'+suffix)
        assert json.loads(shortcut.read_text()) == {'id': next(iter(items))}
        assert installer.register_shortcuts(d, info) == 1
        assert len(list(folder.iterdir())) == 1
        d.disk.writable_folder.assert_not_called()
        shortcut.unlink()
        outside = Path(temp)/'outside.txt'
        outside.write_text('untouched')
        shortcut.symlink_to(outside)
        assert installer.register_shortcuts(d, info) == 1
        assert shortcut.is_symlink() and outside.read_text() == 'untouched'
        assert (folder/('Macaque Shot (2)'+suffix)).is_file()
        shortcut.unlink()
        shortcut.write_text('unrelated')
        assert installer.register_shortcuts(d, info) == 1
        assert shortcut.read_text() == 'unrelated'
        folder.rename(root/'old')
        redirect = Path(temp)/'redirect'
        redirect.mkdir()
        folder.symlink_to(redirect, target_is_directory=True)
        try:
            installer.register_shortcuts(d, info)
            raise AssertionError('redirect accepted')
        except ValueError:
            pass
        assert not list(redirect.iterdir())
    with patch.dict(sys.modules, {'linux_apps': SimpleNamespace(SUFFIX=suffix)}), \
         patch.object(installer, 'installed_package', return_value=False):
        try:
            installer.register_shortcuts(d, info)
            raise AssertionError('unverified package accepted')
        except ValueError:
            pass
print('PASS: protected Applications shortcut creation, duplicate and symlink checks, package verification')
