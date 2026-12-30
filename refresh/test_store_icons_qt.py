"""Offline icon lookup checks with real Qt pixmaps and a fake Flatpak cache."""
import os
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QPixmap, QColor, QIcon
from PySide6.QtCore import QSize
import store_icons as icons
from macaque_extras import APPS
from appimage_catalog import CATALOG

app=QApplication.instance() or QApplication([])
def usable(icon):
    assert not icon.isNull() and not icon.pixmap(QSize(48,48)).isNull()

for key, entry in APPS.items():
    usable(icons.extra_icon(key,entry[0]))
for key, entry in CATALOG.items():
    usable(icons.appimage_icon(key,entry[0]))
with TemporaryDirectory() as temp,patch.object(QIcon,'fromTheme',return_value=QIcon()):
    root=Path(temp)
    with patch.object(icons,'flatpak_roots',return_value=(root,)):
        leaf=root/'appstream/flathub/x86_64/active/icons/128x128'
        leaf.mkdir(parents=True)
        pm=QPixmap(128,128);pm.fill(QColor('#e4194b'))
        assert pm.save(str(leaf/'org.example.App.png'))
        icon=icons.flathub_icon('org.example.App','Example')
        usable(icon)
        assert icon.pixmap(48,48).toImage().pixelColor(24,24)==QColor('#e4194b')
        (leaf/'org.example.Broken.png').write_bytes(b'invalid')
        for appid in ('org.example.Broken','org.example.Missing','../invalid'):
            usable(icons.flathub_icon(appid,'Missing'))
        assert not list(icons.candidates('../invalid'))
        for key in CATALOG:
            usable(icons.appimage_icon(key,CATALOG[key][0]))
print('PASS: all store icon pixmaps, cached Flatpak artwork, corrupt artwork and offline fallbacks.')
