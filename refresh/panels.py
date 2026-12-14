"""Independent Wayland surfaces for the existing menu and Control Strip."""
import ctypes
from pathlib import Path
from PySide6.QtCore import Qt, QEvent, QTimer, QVariantAnimation, QEasingCurve, QProcess
from PySide6.QtWidgets import QApplication, QWidget, QLabel, QComboBox, QFormLayout, QPushButton
from shiboken6 import getCppPointer, isValid

MODES=('Always','On Desktop Only','In Full Screen Only','Never')
def automatic(mode,full):
    return mode=='Always' or mode==('In Full Screen Only' if full else 'On Desktop Only')

def settings(d):
    page=QWidget()
    form=QFormLayout(page)
    title=QLabel('Automatically hide and show')
    form.addRow(title)
    for label,key,default in [('Menu bar','menu_hide','In Full Screen Only'),('Control Strip','strip_fullscreen','Never')]:
        box=QComboBox()
        box.addItems(MODES if key=='menu_hide' else ['Never','In Full Screen Only'])
        box.setCurrentText(d.state.get(key,default))
        box.currentTextChanged.connect(lambda value,k=key:d.set_preference(k,value))
        form.addRow(label,box)
    reset=QPushButton('Move Control Strip to bottom-left')
    def restore():
        if d.strip is not None and isValid(d.strip):
            d.strip.setProperty('resetPanelPosition',True)
    reset.clicked.connect(restore)
    reset.setEnabled(bool(getattr(d,'panels',None)))
    form.addRow(reset)
    help_text=QLabel('Move to the top edge to reveal a hidden menu bar. Drag the Control Strip handle and release to place it. The strip stays where you put it, even when the menu bar hides.')
    help_text.setWordWrap(True)
    form.addRow(help_text)
    if not getattr(d,'panels',None):
        form.addRow(QLabel('Panel layering requires a native Macaque Wayland session.'))
    return page

def ptr(widget):return getCppPointer(widget)[0]

class Panel(QWidget):
    def __init__(self,d,bridge,top):
        super().__init__(None,Qt.Window|Qt.FramelessWindowHint|Qt.WindowDoesNotAcceptFocus)
        self.d=d
        self.bridge=bridge
        self.top=top
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setAttribute(Qt.WA_ShowWithoutActivating)
        self.setAttribute(Qt.WA_QuitOnClose,False)
        self.setWindowTitle('Macaque Menu Bar' if top else 'Macaque Control Strip')
        self.setFixedSize(2,2)
        if not bridge.panel_attach(ptr(self),ptr(d.screen()),top):
            raise RuntimeError('LayerShellQt did not create a panel surface')
        self.canvas=QWidget(self)
        self.canvas.setObjectName('panelCanvas')
        self.canvas.show()
        self.auto=False
        self.opened=True
        self.progress=1.
        self.last=None
        self.item=None
        self.anim=QVariantAnimation(self)
        self.anim.setEasingCurve(QEasingCurve.OutCubic)
        self.anim.valueChanged.connect(self.frame)
        self.hide_timer=QTimer(self)
        self.hide_timer.setSingleShot(True)
        self.hide_timer.timeout.connect(self.dismiss)
        self.reveal=QTimer(self)
        self.reveal.setSingleShot(True)
        self.reveal.timeout.connect(lambda:self.slide(True) if self.underMouse() else None)

    def enterEvent(self,e):
        self.hide_timer.stop()
        if not self.opened:self.reveal.start(80)
        super().enterEvent(e)

    def leaveEvent(self,e):
        self.reveal.stop()
        if self.auto:self.hide_timer.start(340)
        super().leaveEvent(e)

    def dismiss(self):
        if not self.auto or self.underMouse():return
        if QApplication.activePopupWidget() or QApplication.mouseButtons()!=Qt.NoButton:
            self.hide_timer.start(180)
            return
        self.slide(False)

    def slide(self,show):
        if self.opened==show:return
        self.opened=show
        self.anim.stop()
        if self.d.state.get('reduce_motion'):
            self.frame(float(show))
            return
        self.anim.setStartValue(self.progress)
        self.anim.setEndValue(float(show))
        self.anim.setDuration(165)
        self.anim.start()

    def frame(self,value):
        self.progress=float(value)
        self.layout_panel()

    def eventFilter(self,obj,event):
        if obj is self.item and (event.type() in (QEvent.Resize,QEvent.Move) or
                (event.type()==QEvent.DynamicPropertyChange and bytes(event.propertyName())==b'panelOffset')):
            self.layout_panel()
        return False

    def refresh(self,full):
        item=self.d.top_bar if self.top else self.d.strip
        if item is None or not isValid(item):
            self.hide()
            return
        screen=self.d.screen()
        if self.screen()!=screen:self.windowHandle().setScreen(screen)
        size=screen.geometry().size()
        if item is not self.item:
            self.item=item
            if self.top:
                self.d.layout.removeWidget(item)
                item.setParent(self.canvas)
            item.installEventFilter(self)
            item.show()
        if self.top:
            self.canvas.resize(size.width(),item.height())
            item.resize(size.width(),item.height())
        else:
            self.canvas.resize(size)
        mode=self.d.state.get('menu_hide','In Full Screen Only') if self.top else self.d.state.get('strip_fullscreen','Never')
        auto=self.top and automatic(mode,full)
        if self.auto!=auto:
            self.auto=auto
            if auto:self.hide_timer.start(100 if full else 600)
            else:
                self.hide_timer.stop()
                self.slide(True)
        self.overlay=self.top or mode=='Never'
        self.layout_panel()
        saver=getattr(self.d,'saver',None)
        allowed=self.d.isVisible() and not self.d.isMinimized() and not (saver and isValid(saver) and saver.isVisible())
        if self.isVisible()!=allowed:self.setVisible(allowed)
        if self.auto and self.opened and not self.underMouse() and not self.hide_timer.isActive():self.hide_timer.start(340)

    def layout_panel(self):
        w=self.item
        if not w or not isValid(w):return
        height=w.height()
        shown=max(2,round(height*self.progress))
        left=bottom=0
        if not self.top:
            offset=w.property('panelOffset')
            if offset is not None:
                left=max(0,min(offset.x(),self.canvas.width()-w.width()))
                bottom=max(0,min(offset.y(),self.canvas.height()-height-self.d.top_bar.height()))
        zone=height if self.top and not self.auto else -1
        geometry=(left,bottom,zone,getattr(self,'overlay',True))
        if geometry!=self.last:
            self.bridge.panel_place(ptr(self),*geometry)
            self.last=geometry
        self.setFixedSize(w.width(),shown)
        if self.top:self.canvas.move(0,shown-height)
        else:self.canvas.move(0,0)
        if self.canvas.isHidden() and self.progress>0:self.canvas.show()
        if not self.progress:self.canvas.hide()

class Panels:
    def __init__(self,d):
        self.d=d
        self.full=False
        bridge=ctypes.CDLL(str(Path(__file__).parent/'native/libmacaque-panels.so'))
        bridge.panel_attach.argtypes=[ctypes.c_void_p,ctypes.c_void_p,ctypes.c_bool]
        bridge.panel_attach.restype=ctypes.c_bool
        bridge.panel_place.argtypes=[ctypes.c_void_p,ctypes.c_int,ctypes.c_int,ctypes.c_int,ctypes.c_bool]
        bridge.panel_place.restype=None
        self.menu=Panel(d,bridge,True)
        self.strip=Panel(d,bridge,False)
        self.strip.canvas.setProperty('floatingStrip',True)
        self.strip.canvas.resize(d.screen().geometry().size())
        self.query=QProcess(d)
        self.query.setStandardOutputFile(QProcess.nullDevice())
        self.query.setStandardErrorFile(QProcess.nullDevice())
        self.query.finished.connect(self.result)
        self.timer=QTimer(d)
        self.timer.timeout.connect(self.tick)
        self.timer.start(650)
        d.preferences_changed.connect(self.changed)
        QApplication.instance().aboutToQuit.connect(self.stop)
        QTimer.singleShot(0,self.tick)

    def changed(self,key,value):
        if key in ('menu_hide','strip_hide','compact_bar','text_size'):self.update()

    def update(self):
        if not isValid(self.d) or self.d.quitting:return
        self.menu.refresh(self.full)
        self.strip.refresh(self.full)

    def tick(self):
        self.update()
        if self.query.state()==QProcess.NotRunning:
            self.query.start('wlrctl',['toplevel','find' if self.full else 'waitfor','state:fullscreen','state:unminimized'])

    def result(self,code,status):
        full=code==0 and status==QProcess.NormalExit
        if full!=self.full:
            self.full=full
            self.update()

    def stop(self):
        self.timer.stop()
        self.query.blockSignals(True)
        self.menu.hide()
        self.strip.hide()
        if self.query.state()!=QProcess.NotRunning:self.query.kill()

def start(d):
    if not d.area.native or QApplication.platformName()!='wayland':return None
    try:return Panels(d)
    except (OSError,RuntimeError,AttributeError) as exc:
        print('Using embedded panels:',exc)
        return None
