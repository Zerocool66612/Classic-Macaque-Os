"""Local store artwork. Never downloads images or returns an empty icon."""
import hashlib
import os
from pathlib import Path
import re
from PySide6.QtCore import Qt
from PySide6.QtGui import QIcon, QPixmap, QPainter, QColor, QFont, QImageReader

ART = Path(__file__).resolve().parent / 'store-icons'
APP_IDS = {
    'gimp':'org.gimp.GIMP', 'audacity':'org.audacityteam.Audacity',
    'freecad':'org.freecad.FreeCAD', 'joplin':'net.cozic.joplin_desktop',
    'musescore':'org.musescore.MuseScore', 'obsidian':'md.obsidian.Obsidian',
    'openshot':'org.openshot.OpenShot', 'shotcut':'org.shotcut.Shotcut',
}
def flatpak_roots():
    return (Path(os.environ.get('XDG_DATA_HOME') or Path.home()/'.local/share')/'flatpak',
            Path('/var/lib/flatpak'))

def valid_id(appid):
    return len(appid)<=200 and bool(re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]*(?:\.[A-Za-z0-9][A-Za-z0-9_-]*){1,15}',appid))

def candidates(appid):
    if not valid_id(appid):
        return
    for root in flatpak_roots():
        try:
            for icons in sorted((root/'appstream/flathub').glob('*/active/icons')):
                for size in ('128x128','256x256','64x64','48x48'):
                    for name in (appid+'.png',appid+'.desktop.png'):
                        yield icons/size/name
            for size in ('128x128','256x256','64x64','48x48','scalable'):
                for ext in ('.png','.svg'):
                    yield root/'exports/share/icons/hicolor'/size/'apps'/(appid+ext)
        except OSError:
            continue

def read_icon(path):
    try:
        if not path.is_file() or path.stat().st_size>2*1024*1024:
            return QIcon()
        reader=QImageReader(str(path))
        size=reader.size()
        if not size.isValid() or min(size.width(),size.height())<1 or max(size.width(),size.height())>2048:
            return QIcon()
        image=reader.read()
        return QIcon(QPixmap.fromImage(image)) if not image.isNull() else QIcon()
    except (OSError,ValueError):
        return QIcon()

def artwork(appid):
    if not valid_id(appid):
        return QIcon()
    themed=QIcon.fromTheme(appid)
    if not themed.isNull():
        return themed
    for path in candidates(appid):
        icon=read_icon(path)
        if not icon.isNull():
            return icon
    return QIcon()

def fallback(key,title=''):
    seed=hashlib.sha256(key.encode('utf-8')).digest()
    pm=QPixmap(128,128);pm.fill(Qt.transparent)
    painter=QPainter(pm);painter.setRenderHint(QPainter.Antialiasing)
    painter.setPen(Qt.NoPen)
    painter.setBrush(QColor('#243039'));painter.drawRoundedRect(7,8,114,114,22,22)
    painter.setBrush(QColor.fromHsv(int.from_bytes(seed[:2],'big')%360,145,155))
    painter.drawRoundedRect(10,10,108,108,19,19)
    words=re.findall(r'[^\W_]+',title or key,re.UNICODE)
    label=(''.join(w[0] for w in words[:2]) if len(words)>1 else (words[0][:2] if words else '?')).upper()[:2]
    font=QFont('DejaVu Sans');font.setBold(True);font.setPixelSize(42)
    painter.setFont(font);painter.setPen(Qt.white)
    painter.drawText(pm.rect(),Qt.AlignCenter,label);painter.end()
    return QIcon(pm)

def extra_icon(key,title=''):
    icon=read_icon(ART/(key+'.png')) if key.isidentifier() else QIcon()
    return fallback(key,title) if icon.isNull() else icon

def flathub_icon(appid,title=''):
    icon=artwork(appid)
    return fallback(appid,title) if icon.isNull() else icon

def appimage_icon(key,title=''):
    icon=artwork(APP_IDS[key]) if key in APP_IDS else QIcon()
    if icon.isNull():
        icon=QIcon.fromTheme(key)
    return extra_icon(key,title) if icon.isNull() else icon
