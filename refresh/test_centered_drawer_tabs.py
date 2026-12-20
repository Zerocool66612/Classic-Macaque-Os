"""Qt regression for the real centered drawer bar and a moving Control Strip."""
import os
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
from PySide6.QtCore import Qt,QRect
from PySide6.QtWidgets import QApplication,QMainWindow,QMdiArea,QMdiSubWindow,QWidget,QToolButton
from PySide6.QtTest import QTest
from desktop_tabs import DesktopTabs,centered_drawer_geometry
app=QApplication.instance() or QApplication([])

class FakeDesktop(QMainWindow):
    def __init__(self):
        super().__init__()
        self.state={'text_size':13};self.workspace=0
        self.area=QMdiArea(self);self.area.native=False;self.setCentralWidget(self.area)
        self.strip=QWidget(self.area.viewport());self.strip.resize(24,34)
    def colors(self):return {'title':'#ddd','text':'#222','stripe':'#777'}
    def switch_workspace(self,space):self.workspace=space;self.desktop_tabs.layout()
    def persist(self):pass
    def make_window(self,name):
        w=QMdiSubWindow();w.content=QWidget();w.setWidget(w.content)
        w.shaded=False;w.setWindowTitle(name);w.resize(300,240);w.setProperty('workspace',0)
        self.area.addSubWindow(w);w.show();return w
class TestTabs(DesktopTabs):
    def save(self):pass

d=FakeDesktop();d.resize(1024,680);d.show();app.processEvents()
tabs=d.desktop_tabs=TestTabs(d)
viewport=d.area.viewport()
d.strip.move(0,viewport.height()-34);d.strip.show()
def check_geometry():
    count=sum(tabs.bar.isTabVisible(i) for i in range(tabs.bar.count()))
    if count==0:
        assert not tabs.bar.isVisible();return
    x,y,w,h,tw=centered_drawer_geometry(viewport.width(),viewport.height(),d.state['text_size'],count)
    assert tabs.bar.geometry()==QRect(x,y,w,h), (tabs.bar.geometry(),(x,y,w,h))
    assert tabs.bar.geometry().bottom()==viewport.height()-1
    assert abs(2*x+w-viewport.width())<=1
    assert tabs.bar.isVisible()
first=d.make_window('Macaque Text');tabs.attach(first);check_geometry()
one=QRect(tabs.bar.geometry())
tabs.open(first);check_geometry()
drawer=QRect(first.geometry())
# Simulate collapsed, expanded, hidden, relocated and maximum-height strips.
for width,height,x,y,shown in ((24,34,0,viewport.height()-34,True),
    (780,34,0,viewport.height()-34,True),
    (780,56,0,viewport.height()-56,True),
    (24,34,400,viewport.height()-34,True),
    (420,40,400,200,True),(420,40,0,0,False)):
    d.strip.setGeometry(x,y,width,height);d.strip.setVisible(shown)
    tabs.layout();QTest.qWait(10);check_geometry()
    assert tabs.bar.geometry()==one and first.geometry()==drawer
# Overlap deliberately: the strip remains accessible and only the z-order changes.
d.strip.setGeometry(one.x(),one.y(),one.width(),one.height());d.strip.show()
tabs.layout();assert viewport.childAt(one.center()) is d.strip
assert tabs.bar.geometry()==one
d.strip.hide();tabs.layout();assert viewport.childAt(one.center()) is tabs.bar
# Adding/removing tabs expands/contracts symmetrically and won't change the baseline.
others=[]
for i in range(2,9):
    w=d.make_window('Window '+str(i)+' with a long document title');others.append(w);tabs.attach(w);check_geometry()
    assert tabs.bar.y()==one.y() and tabs.bar.width()>=one.width()
assert tabs.bar.width()>one.width()
# On a smaller desktop tabs compress, and when the minimum widths no longer fit,
# Qt's native scroll controls are available instead of clipping.
d.resize(450,430);QTest.qWait(25);tabs.layout();check_geometry()
for i in range(9,21):
    w=d.make_window('Window '+str(i));others.append(w);tabs.attach(w);check_geometry()
app.processEvents();assert tabs.bar.usesScrollButtons()
assert any(b.isVisible() for b in tabs.bar.findChildren(QToolButton)), 'overflow scroll buttons not visible'
# Workspace changes must size the row for only the active workspace.
for w in others:w.setProperty('workspace',1)
tabs.layout();check_geometry();assert tabs.bar.isTabVisible(tabs.index(first))
assert tabs.bar.width()==centered_drawer_geometry(viewport.width(),viewport.height(),13,1)[2]
d.switch_workspace(1);check_geometry()
d.switch_workspace(0);check_geometry()
# Removing other tabs and collapsing a live drawer should preserve its original state.
for w in others:tabs.detach(w)
check_geometry();tabs.collapse(first);assert not first.isVisible()
tabs.detach(first);check_geometry();tabs.shutdown();d.close()
print('PASS: flush-centered tabs, independent strip geometry, overlap stacking, responsive widths, overflow, workspaces and live drawer behavior.')
