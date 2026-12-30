"""Offscreen smoke test for Games, search, view switch, install and release actions."""
import os,tempfile
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
from pathlib import Path
from unittest.mock import Mock,patch
from PySide6.QtWidgets import QApplication,QWidget,QListView,QMessageBox
from PySide6.QtCore import Qt
import macaque_extras as extras
from macaque_extras.catalog_data import GAMES,release_url
app=QApplication.instance() or QApplication([])
class Owner(QWidget):
    def __init__(self):
        super().__init__();self.launch=Mock();self.error=Mock()
d=Owner()
with tempfile.TemporaryDirectory() as tmp:
    base=Path(tmp)
    with patch.object(extras,'manifest',side_effect=lambda key:base/(key+'.json')),patch.object(extras,'launcher',side_effect=lambda key:base/key):
        shelf=extras.Shelf(d);shelf.resize(900,650);shelf.show();app.processEvents()
        assert shelf.list.count()==24 and shelf.list.viewMode()==QListView.IconMode
        assert all(not shelf.list.item(i).icon().isNull() for i in range(shelf.list.count()))
        assert shelf.list.item(0).data(Qt.UserRole)=='trail'
        shelf.filter.setCurrentText('Games');assert shelf.list.count()==4
        shelf.search.setText('speedway');assert shelf.list.count()==1 and shelf.key()=='speedway'
        assert not shelf.open.isEnabled() and shelf.toggle.text()=='Get game…'
        content=Mock();content.available=True;d.launch.return_value.content=content
        shelf.toggle.click();content.load.assert_called_once_with(release_url('speedway'))
        shelf.view.setCurrentText('List');assert shelf.list.viewMode()==QListView.ListMode and shelf.key()=='speedway'
        # Mimic an external package install; check that the shelf reflects it.
        launcher=base/'speedway';launcher.write_text('test');launcher.chmod(0o755)
        shelf.check_installed();assert shelf.open.isEnabled()
        with patch.object(extras.QProcess,'startDetached',return_value=(True,123)) as start:
            shelf.open.click();start.assert_called_once_with(str(launcher),[])
        shelf.search.clear();shelf.filter.setCurrentText('Included tools');assert shelf.list.count()==20
        with patch.object(QMessageBox,'question',return_value=QMessageBox.Yes):shelf.allbtn.click()
        assert all(extras.installed(k) for k in extras.APPS if k not in GAMES)
        assert not (base/'trail.json').exists() and not (base/'outbreak.json').exists()
        shelf.filter.setCurrentText('Installed');assert shelf.list.count()==21
        # Each new native utility appears in search, installs, and opens as a real Tool.
        from macaque_extras.new_tools import APPS as additions
        d.window=Mock(return_value=None)
        for key, entry in additions.items():
            shelf.search.setText(entry[0]);assert shelf.list.count()==1 and shelf.key()==key
            assert shelf.open.isEnabled()
            shelf.open.click()
            title,tool,size=d.window.call_args.args
            assert title==entry[0] and tool.k==key and tool.go.isEnabled()
            tool.close()
        shelf.search.clear()
        shelf.hide();app.processEvents();assert not shelf.timer.isActive()
        shelf.close()
d.close()
print('PASS: grid and list, four optional games, search, release action, install detection and 20 included tools.')
