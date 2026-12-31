"""Paint the reserved menu strip without moving windows or covering fullscreen apps."""
from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap, QPainter, QBrush, QColor
from PySide6.QtWidgets import QWidget
from shiboken6 import getCppPointer, isValid
from wallpapers import NAMES, render

def full_art(d, name, size):
    key=(name,size.width(),size.height())
    old=getattr(d,'_panel_full_art',None)
    if old and old[0]==key:
        return old[1]
    pm=QPixmap.fromImage(render(name))
    if pm.size()!=size:
        pm=pm.scaled(size,Qt.KeepAspectRatioByExpanding,Qt.SmoothTransformation)
        pm=pm.copy((pm.width()-size.width())//2,(pm.height()-size.height())//2,size.width(),size.height())
    d._panel_full_art=(key,pm)
    return pm

def viewport_art(d,name,size):
    """Crop the desktop from the same output-sized image as the background strip."""
    screen=d.screen()
    panels=getattr(d,'panels',None)
    if not screen or not panels or not getattr(panels.menu,'backdrop',None):
        return full_art(d,name,size)
    full=screen.geometry().size()
    if size.width()>full.width() or size.height()>full.height():
        return full_art(d,name,size)
    pm=full_art(d,name,full)
    last=panels.menu.last
    reserved=max(0,last[2]) if last else d.top_bar.height()
    y=min(reserved,max(0,full.height()-size.height()))
    x=max(0,(full.width()-size.width())//2)
    return pm.copy(x,y,size.width(),size.height())

class WallpaperStrip(QWidget):
    """Input-transparent layer-shell backdrop beneath the existing panel."""
    def __init__(self,d,bridge):
        super().__init__(None,Qt.Window|Qt.FramelessWindowHint|Qt.WindowDoesNotAcceptFocus|Qt.WindowTransparentForInput)
        self.d=d
        self.setAttribute(Qt.WA_ShowWithoutActivating)
        self.setAttribute(Qt.WA_QuitOnClose,False)
        self.setAttribute(Qt.WA_TransparentForMouseEvents)
        self.setAttribute(Qt.WA_OpaquePaintEvent)
        self.setWindowTitle('Macaque Wallpaper Backdrop')
        self.pixmap=None
        self.brush=QBrush(QColor('#344966'))
        self.key=None
        screen=d.screen()
        self.setFixedSize(max(1,screen.geometry().width()),max(1,d.top_bar.height()))
        if not bridge.wallpaper_attach(getCppPointer(self)[0],getCppPointer(screen)[0]):
            raise RuntimeError('LayerShellQt did not create the wallpaper backdrop')

    def refresh(self,screen,height,allowed):
        if not isValid(self.d) or not screen:return
        if self.screen()!=screen:self.windowHandle().setScreen(screen)
        size=screen.geometry().size()
        height=max(1,min(height,size.height()))
        if self.width()!=size.width() or self.height()!=height:
            self.setFixedSize(size.width(),height)
        name=self.d.state.get('wallpaper')
        if name in NAMES:
            key=(name,size.width(),size.height())
            if key!=self.key:
                self.pixmap=full_art(self.d,name,size)
                self.key=key
                self.update()
        else:
            # Solid colors and patterns are already supplied by the desktop.
            brush=self.d.area.background()
            if self.key is not None or self.brush!=brush:
                self.brush=brush
                self.pixmap=None
                self.key=None
                self.update()
        if self.isVisible()!=allowed:self.setVisible(allowed)

    def paintEvent(self,event):
        painter=QPainter(self)
        if self.pixmap is not None:
            painter.drawPixmap(0,0,self.pixmap)
        else:
            painter.setBrushOrigin(0,self.height())
            painter.fillRect(self.rect(),self.brush)
        painter.end()
