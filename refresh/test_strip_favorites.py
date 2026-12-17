import tempfile
from pathlib import Path
from unittest.mock import patch
from PySide6.QtCore import QSettings
from PySide6.QtWidgets import QApplication
from strip_favorites import FavoritePicker,add_favorite,catalog,favorite_ids,choices
app=QApplication.instance() or QApplication([])
with tempfile.TemporaryDirectory() as tmp:
    s=QSettings(str(Path(tmp)/'favorites.ini'),QSettings.IniFormat)
    s.setValue('appViewerFavorites',['macaque:files'])
    installed={'steam.desktop':{'name':'Steam','icon':'steam','path':'/usr/share/applications/steam.desktop'}}
    with patch('strip_favorites.settings',return_value=s),patch('strip_favorites.linux_apps.entries',return_value=installed):
        items=choices()
        assert 'macaque:files' in items and 'linux:steam.desktop' in items
        p=FavoritePicker(None);p.search.setText('Steam')
        assert p.list.count()==1 and p.add.isEnabled()
        p.save()
        assert favorite_ids(s)==['macaque:files','linux:steam.desktop']
        assert p.list.count()==0
        assert not add_favorite(s,'linux:steam.desktop',items)
        assert not add_favorite(s,'missing',items)
        again=QSettings(s.fileName(),QSettings.IniFormat)
        assert 'linux:steam.desktop' in favorite_ids(again)
        assert catalog(again)['linux:steam.desktop']['target']=='steam.desktop'
print('PASS: Control Strip favorite picker, installed app IDs, deduplication and persistence')
