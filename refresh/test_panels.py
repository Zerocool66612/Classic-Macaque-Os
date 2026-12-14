"""Runs with real Wayland surfaces under the ISO's headless labwc."""
from PySide6.QtCore import Signal,QPoint
from PySide6.QtWidgets import QApplication,QWidget,QVBoxLayout
from PySide6.QtTest import QTest
from types import SimpleNamespace
from panels import automatic,MODES,start,settings
class Desk(QWidget):
    preferences_changed=Signal(str,object)
    def set_preference(self,k,v):
        self.state[k]=v
        self.preferences_changed.emit(k,v)

app=QApplication([])
assert app.platformName()=='wayland'
assert [[automatic(mode,i) for i in (False,True)] for mode in MODES]==[[True,True],[True,False],[False,True],[False,False]]
d=Desk()
d.state={}
d.area=SimpleNamespace(native=True)
d.quitting=False
d.saver=None
d.layout=QVBoxLayout(d)
d.top_bar=QWidget()
d.top_bar.setFixedHeight(27)
d.layout.addWidget(d.top_bar)
d.strip=None
d.show()
d.panels=start(d)
assert d.panels
p=d.panels
p.timer.stop()
from PySide6.QtWidgets import QPushButton
d.strip=QPushButton('Test',p.strip.canvas)
d.strip.setFixedSize(230,30)
d.strip.setProperty('panelOffset',QPoint(35,0))
d.set_preference('menu_hide','Never')
page=settings(d)
QTest.qWait(350)
assert p.menu.windowHandle().isExposed() and p.strip.windowHandle().isExposed()
assert p.menu.height()==27 and p.strip.width()==230
d.set_preference('menu_hide','Always')
p.menu.slide(False)
QTest.qWait(300)
assert p.menu.height()==2
p.menu.slide(True)
QTest.qWait(220)
assert p.menu.height()==27
p.query.blockSignals(True)
d.set_preference('menu_hide','In Full Screen Only')
d.state['strip_hide']='Always'
d.strip.setProperty('panelOffset',QPoint(48,130))
for full in (True,False):
    p.full=full
    p.update()
    QTest.qWait(500)
    assert p.strip.last[:2]==(48,130) and p.strip.height()==30
    assert p.strip.childAt(55,15) is d.strip and not p.strip.auto
    assert p.menu.auto==full
clicked=[]
d.strip.clicked.connect(lambda:clicked.append(True))
d.strip.click()
assert clicked==[True]
d.strip.setFixedSize(115,30)
QTest.qWait(80)
assert p.strip.width()==115
if app.platformName().startswith('wayland'):
    import ctypes,tempfile
    from pathlib import Path
    from PySide6.QtCore import QSettings,Qt
    from shiboken6 import wrapInstance,getCppPointer
    testdir=tempfile.TemporaryDirectory()
    QSettings.setPath(QSettings.NativeFormat,QSettings.UserScope,testdir.name)
    prefs=QSettings('MacaqueOS','ClassicControlStripDesktop')
    prefs.setValue('bottomOffset',130)
    prefs.setValue('leftOffset',48)
    prefs.setValue('dockedToLeft',False)
    prefs.sync()
    lib=ctypes.CDLL(str(Path(__file__).parent/'native/libclassic-strip-embedded.so'))
    lib.classic_strip_create.argtypes=[ctypes.c_void_p]
    lib.classic_strip_create.restype=ctypes.c_void_p
    d.strip.hide()
    d.strip=wrapInstance(lib.classic_strip_create(getCppPointer(p.strip.canvas)[0]),QWidget)
    p.update()
    QTest.qWait(100)
    assert p.strip.last[:2]==(48,130) and p.strip.childAt(12,14) is d.strip
    before=d.strip.width()
    QTest.mouseClick(d.strip,Qt.LeftButton,pos=QPoint(12,14))
    QTest.qWait(80)
    assert d.strip.width()!=before and p.strip.last[:2]==(48,130)
    d.strip.setProperty('resetPanelPosition',True)
    QTest.qWait(80)
    assert p.strip.last[:2]==(0,0) and prefs.value('bottomOffset',type=int)==0
p.stop()
d.close()
print('PASS: Wayland panel mapping, visibility policies, menu animation and strip resize')
