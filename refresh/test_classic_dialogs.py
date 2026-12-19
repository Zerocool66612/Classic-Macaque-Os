"""Check standard dialogs use normal geometry, with readable, visible content."""
import os
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
from PySide6.QtWidgets import QApplication,QWidget,QMessageBox,QFileDialog,QDialog,QVBoxLayout,QLabel,QProgressBar
from PySide6.QtCore import Qt,QPoint,QRect
from classic_dialogs import decorate
app=QApplication.instance() or QApplication([])
class Desktop(QWidget):pass
d=Desktop()
def visible_inside(dialog,widget):
    app.processEvents()
    assert widget.isVisible(),widget
    assert dialog.rect().contains(QRect(widget.mapTo(dialog,QPoint(0,0)),widget.size())),widget
for mode in ('classic','light','dark'):
    d.state={'mode':mode,'window_buttons':'Classic','window_button_side':'Left'}
    message='End this shell and its running programs?'
    box=QMessageBox(QMessageBox.Question,'Close Terminal',message,QMessageBox.Yes|QMessageBox.No,d)
    box.setDefaultButton(QMessageBox.No)
    decorate(box,d);decorate(box,d);box.show();app.processEvents()
    assert not (box.windowFlags() & Qt.FramelessWindowHint)
    assert not hasattr(box,'_macaque_title_bar')
    label=next(l for l in box.findChildren(QLabel) if l.text()==message)
    visible_inside(box,label)
    for button in box.buttons():visible_inside(box,button)
    assert box.defaultButton()==box.button(QMessageBox.No)
    box.close()
    dialog=QDialog(d);dialog.setWindowTitle('Archive Utility');layout=QVBoxLayout(dialog)
    label=QLabel('Extracting archive');layout.addWidget(label);progress=QProgressBar();layout.addWidget(progress)
    decorate(dialog,d);dialog.show();app.processEvents()
    visible_inside(dialog,label);visible_inside(dialog,progress);dialog.close()
    picker=QFileDialog(d,'Select a package')
    decorate(picker,d);picker.show();app.processEvents()
    assert picker.testOption(QFileDialog.DontUseNativeDialog)
    assert not (picker.windowFlags() & Qt.FramelessWindowHint)
    picker.close()
print('PASS: native Qt dialog borders, visible message text, buttons and progress in all modes.')
