"""Offscreen regression: prompt scope, cancellation, recovery, static Qt APIs."""
import os
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
from pathlib import Path
from tempfile import TemporaryDirectory
from PySide6.QtCore import Qt,QTimer
from PySide6.QtWidgets import (QApplication,QMainWindow,QWidget,QPushButton,QVBoxLayout,
    QDialog,QMessageBox,QFileDialog,QInputDialog,QMenu)
from prompt_windows import install

app=QApplication.instance() or QApplication([])
class Area:
    def __init__(self):self.windows=[]
    def subWindowList(self):return self.windows
class Desktop(QMainWindow):
    def __init__(self):
        super().__init__();self.area=Area()
    def activate_window(self,w):w.showNormal();w.activateWindow()

d=Desktop()
d.show()
a=QWidget();a.setWindowTitle('Owner')
a.content=QWidget(a);a.content.show()
b=QWidget();b.setWindowTitle('Unrelated')
b.content=QPushButton('Other app',b);b.content.show()
d.area.windows=[a,b]
a.show();b.show();app.processEvents()
manager=install(d)
errors=[]
def during(fn):
    def check():
        try:fn()
        except BaseException as ex:
            errors.append(ex)
            for row in manager.records():row['dialog'].reject()
    QTimer.singleShot(0,check)
def checked():
    if errors:raise errors.pop(0)
def last():
    return manager.records()[-1]['dialog']

def root_prompt():
    box=last()
    assert box.windowModality()==Qt.NonModal
    assert app.activeModalWidget() is None and d.isEnabled() and b.isEnabled()
    menu=QMenu();manager.menu(menu)
    assert any('Prompt: Root question' in ac.text() for ac in menu.actions())
    box.hide()
    manager.recover()
    assert box.isVisible()
    # Duplicate root prompt cannot authorize another action.
    assert QMessageBox.question(d,'Duplicate','Proceed?')!=QMessageBox.Yes
    assert len(manager.records())==1
    box.button(QMessageBox.No).click()
d.activateWindow();app.processEvents()
during(root_prompt)
assert QMessageBox.question(d,'Root question','Proceed?')==QMessageBox.No
checked();assert not manager.records()

def native_prompt():
    box=last()
    assert box.parentWidget() is a and box.windowModality()==Qt.WindowModal
    assert box.defaultButton()==box.button(QMessageBox.No)
    assert manager.for_owner(a) and not manager.for_owner(b)
    assert b.isEnabled() and d.isEnabled()
    clicked=[]
    b.content.clicked.connect(lambda:clicked.append(True))
    b.content.click()
    assert clicked
    assert manager.raise_for(a)
    box.button(QMessageBox.Yes).click()
during(native_prompt)
assert QMessageBox.question(a.content,'Native question','Proceed?')==QMessageBox.Yes
checked();assert not manager.records()

# Explicit exec retains the real button/result and never grants acceptance
# on Escape or title-bar close.
box=QMessageBox(QMessageBox.Question,'Explicit confirmation','Proceed?',QMessageBox.Yes|QMessageBox.No,a)
box.setDefaultButton(QMessageBox.No)
during(lambda:last().button(QMessageBox.No).click())
assert box.exec()==QMessageBox.No
checked();box.deleteLater()

def enter_text():
    dialog=last();assert isinstance(dialog,QInputDialog)
    dialog.setTextValue('new name');dialog.accept()
during(enter_text)
assert QInputDialog.getText(a,'Rename','Name:')==('new name',True)
checked()
with TemporaryDirectory() as t:
    path=Path(t)/'test.txt';path.write_text('test')
    def select_file():
        dialog=last();assert isinstance(dialog,QFileDialog)
        dialog.selectFile(str(path));dialog.accept()
    during(select_file)
    assert QFileDialog.getOpenFileName(a,'Open',t,'Text (*.txt)')[0]==str(path)
    checked()
# Embedded app scope is limited to its content; desktop and another app
# remain enabled. Content is restored even on rejection.
embedded=QWidget(d);embedded.content=QWidget(embedded);embedded.show();embedded.content.show()
d.area.windows.append(embedded)
def embedded_prompt():
    dialog=last()
    assert dialog.windowModality()==Qt.NonModal
    assert not embedded.content.isEnabled() and d.isEnabled() and b.isEnabled()
    dialog.reject()
during(embedded_prompt)
assert QMessageBox.question(embedded.content,'Embedded confirmation','Proceed?')!=QMessageBox.Yes
checked();assert embedded.content.isEnabled() and not manager.records()
manager.uninstall();a.close();b.close();d.close()
print('PASS: root and app-modal scope, unrelated apps, duplicate cancellation, recovery menu, hidden dialog restoration, input/file pickers and embedded-owner release.')
