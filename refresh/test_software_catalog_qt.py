"""Offscreen checks for real catalog widgets and install lifecycle; no network."""
import os
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock,patch
from PySide6.QtCore import Signal
from PySide6.QtWidgets import QApplication,QWidget
from appimage_store import AppImageStore,CatalogJob
from appimage_catalog import filename
from finish_panels import FlathubPane

class Owner(QWidget):
    disk_changed=Signal()
    def __init__(self,path):
        super().__init__()
        self.disk=Mock(appimages=path)
        self.disk.writable_folder.return_value=path
        self.launch=Mock()
        self.open_document=Mock()
        self.trash_paths=Mock()

app=QApplication.instance() or QApplication([])
with TemporaryDirectory() as t:
    path=Path(t);d=Owner(path)
    store=AppImageStore(d)
    assert store.items.count()==8
    assert all(not store.items.item(i).icon().isNull() for i in range(store.items.count()))
    store.query.setText('gimp')
    assert store.items.count()==1 and store.key()=='gimp'
    assert store.install_button.isEnabled() and not store.launch_button.isEnabled()
    with patch.object(store,'confirm',return_value=False),patch('appimage_store.CatalogJob') as job:
        store.install();job.assert_not_called()
    image=path/filename('gimp');image.write_bytes(b'test')
    d.disk_changed.emit()
    assert store.launch_button.isEnabled() and store.install_button.text().startswith('Update')
    store.launch();d.open_document.assert_called_once_with(image)
    with patch.object(store,'confirm',return_value=True):
        store.remove();d.trash_paths.assert_called_once_with([image])
    store.query.clear();store.installed_only.setChecked(True);assert store.items.count()==1
    image.unlink();d.disk_changed.emit();assert store.items.count()==0
    store.job=Mock();assert not store.can_close();store.job=None
    # The worker only invokes install_image after successful download.
    key='gimp';job=CatalogJob(store,key,path,False)
    with patch('appimage_store.resolve',return_value=('https://example.org','',5,'v1',None)),patch('appimage_store.download',side_effect=ValueError('checksum mismatch')),patch('appimage_store.install_image') as install:
        job.run();assert 'checksum mismatch' in job.error;install.assert_not_called()
    assert not list(path.iterdir())
    job=CatalogJob(store,key,path,False)
    with patch('appimage_store.resolve',return_value=('https://example.org','',5,'v1',None)),patch('appimage_store.download',return_value='v1'),patch('appimage_store.install_image') as install:
        job.run();assert not job.error;install.assert_called_once()
    # Existing Flathub request sends the explicit related toggle and displays a friendly title.
    flat=FlathubPane(d)
    with patch.object(flat,'request') as request:
        flat.query.setText('gimp');flat.search()
        assert request.call_args.args[0]['related'] is False
        flat.related.setChecked(True)
        assert request.call_args.args[0]['related'] is True
    flat.loaded({'rows':['org.gimp.GIMP\tGIMP\tImage editor']})
    assert flat.selected()=='org.gimp.GIMP' and flat.items.item(0).text()=='GIMP · Image editor'
    assert not flat.items.item(0).icon().isNull()
    store.close();flat.close();d.close()
print('PASS: AppImage catalog search, install confirmation, installed state, launch, removal, failed verification and friendly Flathub result.')
