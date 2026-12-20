"""Offscreen regression test for the actual drag-to-Applications window."""
import os
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
from pathlib import Path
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
    with patch.object(backend,'inspect_package',return_value=info),patch.object(backend,'begin_install',return_value=Mock(content=fake)),patch.object(backend,'installed_package',return_value=True),patch.object(backend,'register_shortcuts',return_value=1):
        panel.install_button.click()
        assert not panel.can_close()
        panel.check_install()
        assert panel.completed and panel.can_close()
        assert panel.install_button.text()=='Installed'
        desktop.disk_changed.emit.assert_called_once()
    panel.close()
print('PASS: Debian installer drag, rejected unrelated drag, button fallback and successful status in Classic/Light/Dark')
