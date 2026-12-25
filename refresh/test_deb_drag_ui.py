"""Offscreen regression test for the actual drag-to-Applications window."""
import os
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
from pathlib import Path
import tempfile
import sys
from types import SimpleNamespace
from PySide6.QtCore import QSettings
settings_dir=tempfile.TemporaryDirectory()
os.environ['XDG_CONFIG_HOME']=settings_dir.name
from unittest.mock import Mock,patch
from PySide6.QtCore import QMimeData
from PySide6.QtWidgets import QApplication
from appimage_install import APPIMAGE_MIME
from deb_drag_ui import DebPackageInstaller
import deb_installer as backend
app=QApplication.instance() or QApplication([])
info={'path':Path('/tmp/test.deb'),'package':'test-app','version':'1.0','architecture':'all'}
for mode in ('classic','light','dark'):
    desktop=Mock()
    desktop.state={'mode':mode}
    from theme import stylesheet
    app.setStyleSheet(stylesheet(mode,'#a9d7ff'))
    panel=DebPackageInstaller(desktop,info)
    assert not panel.auto_close.isChecked()
    panel.resize(490,330)
    panel.show();app.processEvents()
    assert panel.folder.isVisible() and panel.image.isVisible()
    assert panel.install_button.isEnabled()
    mime=QMimeData();mime.setData(APPIMAGE_MIME,b'1')
    wrong=Mock();wrong.source.return_value=object();wrong.mimeData.return_value=mime
    event=Mock();event.source.return_value=panel.image;event.mimeData.return_value=mime
    with patch.object(backend,'inspect_package',return_value=info),patch.object(backend,'begin_install',return_value=None) as install:
        panel.folder.dropEvent(wrong)
        install.assert_not_called()
        panel.folder.dragEnterEvent(event);event.acceptProposedAction.assert_called()
        panel.folder.dropEvent(event)
        install.assert_called_once_with(desktop,info['path'])
        assert panel.install_button.isEnabled()
        panel.install_button.click()
        assert install.call_count==2
    fake=Mock();fake.process.poll.return_value=0
    with patch.object(backend,'inspect_package',return_value=info),patch.object(backend,'begin_install',return_value=Mock(content=fake)),patch.object(backend,'installed_package',return_value=True),patch.object(backend,'register_shortcuts',return_value=1),patch.object(backend,'owned_launchers',return_value={'test.desktop':{'name':'Test'}}):
        panel.install_button.click()
        assert not panel.can_close()
        panel.check_install()
        assert panel.completed and panel.can_close()
        assert panel.install_button.isHidden() and not panel.success.isHidden()
        assert not panel.open_button.isHidden() and panel.close_button.isEnabled()
        assert not panel.auto_close_timer.isActive()
        launch=Mock()
        with patch.dict(sys.modules,{'linux_apps':SimpleNamespace(launch=launch)}):
            panel.open_button.click()
            launch.assert_called_once_with(desktop,'test.desktop')
        desktop.disk_changed.emit.assert_called_once()
    panel.close()
# The optional setting persists; a real failure never auto-closes.
desktop=Mock()
panel=DebPackageInstaller(desktop,info)
panel.auto_close.setChecked(True)
panel.close()
panel=DebPackageInstaller(desktop,info)
assert panel.auto_close.isChecked()
terminal=Mock()
terminal.content.process.poll.return_value=1
with patch.object(backend,'inspect_package',return_value=info),patch.object(backend,'begin_install',return_value=terminal),patch.object(backend,'installed_package',return_value=True):
    panel.install()
    assert not panel.can_close()
    panel.check_install()
    assert not panel.completed and panel.success.isHidden() and panel.install_button.isEnabled()
    assert not panel.auto_close_timer.isActive()
    terminal.close.assert_not_called()
terminal.content.process.poll.return_value=0
with patch.object(backend,'inspect_package',return_value=info),patch.object(backend,'begin_install',return_value=terminal),patch.object(backend,'installed_package',return_value=True),patch.object(backend,'register_shortcuts',return_value=0),patch.object(backend,'owned_launchers',return_value={}):
    panel.install()
    panel.check_install()
    assert panel.completed and panel.auto_close_timer.isActive()
    assert panel.open_button.isHidden()
    panel.host_window=Mock()
    panel.close_installer()
    terminal.close.assert_called_once()
    panel.host_window.close.assert_called_once()
panel.close()
# A shortcut warning remains visible even with auto-close enabled.
panel=DebPackageInstaller(desktop,info)
terminal=Mock()
terminal.content.process.poll.return_value=0
with patch.object(backend,'inspect_package',return_value=info),patch.object(backend,'begin_install',return_value=terminal),patch.object(backend,'installed_package',return_value=True),patch.object(backend,'register_shortcuts',side_effect=ValueError('fixture warning')),patch.object(backend,'owned_launchers',return_value={}):
    panel.install()
    panel.check_install()
    assert panel.completed and not panel.auto_close_timer.isActive()
    assert 'fixture warning' in panel.status.text()
    terminal.close.assert_not_called()
panel.close()
settings_dir.cleanup()
print('PASS: Debian installer drag, rejected unrelated drag, button fallback and successful status in Classic/Light/Dark')
