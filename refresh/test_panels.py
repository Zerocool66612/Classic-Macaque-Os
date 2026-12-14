"""Runs with real Wayland surfaces under the ISO's headless labwc."""
from PySide6.QtCore import Signal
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
d.strip=QWidget(p.strip.canvas)
d.strip.setFixedSize(230,30)
d.strip.move(35,p.strip.canvas.height()-30)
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
d.set_preference('strip_hide','Never')
d.strip.setFixedSize(115,30)
QTest.qWait(80)
assert p.strip.width()==115
p.stop()
d.close()
print('PASS: Wayland panel mapping, visibility policies, menu animation and strip resize')
