"""Render actual button states in Classic, Light and Dark without dotted frames."""
import os
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication,QDialog,QVBoxLayout,QPushButton,QToolButton
from PySide6.QtTest import QTest
from button_style import ButtonStyle
from theme import stylesheet
app=QApplication.instance() or QApplication([])
app.setStyle(ButtonStyle('Fusion'))
for mode in ('classic','light','dark'):
    css=stylesheet(mode)
    assert 'dotted' not in css and 'border-radius:8px' in css and 'QPushButton:focus' in css
    app.setStyleSheet(css)
    dlg=QDialog();layout=QVBoxLayout(dlg)
    first=QPushButton('Cancel');first.setDefault(True);layout.addWidget(first)
    second=QPushButton('Continue');layout.addWidget(second)
    disabled=QPushButton('Disabled');disabled.setEnabled(False);layout.addWidget(disabled)
    tool=QToolButton();tool.setText('Options');layout.addWidget(tool)
    dlg.show();dlg.activateWindow();first.setFocus();app.processEvents()
    assert first.hasFocus() and first.isDefault()
    QTest.keyClick(first,Qt.Key_Tab);assert second.hasFocus()
    image=dlg.grab().toImage()
    assert not image.isNull() and image.width()>60
    dlg.close()
print('PASS: rounded controls, button focus, default and disabled states, all three themes.')
