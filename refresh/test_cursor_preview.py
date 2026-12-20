"""Offscreen regression for independent pointer and busy cursor preferences."""
import os
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
from unittest.mock import patch
from pathlib import Path
from PySide6.QtCore import Qt,QUrl,QObject,Signal
from PySide6.QtWidgets import QApplication,QWidget
from mouse_tools import MousePreferences,BUSY_STYLES,busy_cursor_frame
from desktop import Desktop
from browser_app import Browser
from file_transfers import TransferCenter,Transfer

app=QApplication.instance() or QApplication([])
class Owner(QWidget):
    apply_mouse=Desktop.apply_mouse
    def __init__(self):
        super().__init__()
        self.state={'mouse_style':'System Default','busy_style':'Classic Wristwatch'}
        self.saved=0
    def persist(self):self.saved+=1

d=Owner();d.apply_mouse()
assert hasattr(d,'beachball_animator'), 'Busy cursor must work with default pointer'
anim=d.beachball_animator;anim.timer.stop()
assert app.property('macaqueBusyStyle')=='Classic Wristwatch'
panel=MousePreferences(d);panel.show();app.processEvents()
assert panel.busy_sample.timer.isActive()
for style in BUSY_STYLES:
    panel.busy.setCurrentText(style)
    panel.busy_sample.tick()
    assert d.state['busy_style']==style
    assert panel.busy_sample.cursor().shape()==Qt.BitmapCursor
    assert not panel.busy_sample.pixmap().isNull()
    assert busy_cursor_frame(24,style).pixmap().toImage()!=busy_cursor_frame(96,style).pixmap().toImage()
    app.setOverrideCursor(Qt.WaitCursor)
    anim.tick()
    assert anim.active
    assert app.overrideCursor().pixmap().toImage()==busy_cursor_frame(anim.angle,style).pixmap().toImage()
    app.restoreOverrideCursor()
    anim.tick()
    assert not anim.active
panel.pointer.setCurrentText('Classic Arrow')
assert panel.pointer_sample.cursor().shape()==Qt.BitmapCursor
assert d.cursor().shape()==Qt.BitmapCursor and d.state['busy_style']==BUSY_STYLES[-1]
panel.pointer.setCurrentText('System Default')
assert panel.pointer_sample.cursor().shape()==Qt.ArrowCursor
assert d.beachball_animator is anim
panel.hide();app.processEvents();assert not panel.busy_sample.timer.isActive()

# Real browser widget without starting Chromium: active tab changes and
# success/failure/stop signals clear only that tab's busy state.
with patch('browser_app.os.geteuid',return_value=0):
    browser=Browser(d)
class PageWidget(QWidget):
    def url(self):return QUrl('https://example.org/')
a=PageWidget();b=PageWidget()
browser.tabs.addTab(a,'A');browser.tabs.addTab(b,'B')
browser.show();app.processEvents()
browser.tabs.setCurrentWidget(a)
browser.set_page_busy(a,True)
assert browser.busy_preview.isVisible()
browser.tabs.setCurrentWidget(b)
assert browser.busy_preview.isHidden()
browser.set_page_busy(b,True)
assert browser.busy_preview.isVisible()
browser.set_page_busy(b,False)
assert browser.busy_preview.isHidden()
browser.tabs.setCurrentWidget(a)
assert browser.busy_preview.isVisible()
browser.set_page_busy(a,False)
assert browser.busy_preview.isHidden()
browser.close()

class Transfers(QObject):
    changed=Signal()
    def __init__(self):
        super().__init__()
        self.jobs=[]
transfers=Transfers()
center=TransferCenter(transfers);center.show();app.processEvents()
assert center.busy_preview.isHidden()
job=Transfer((Path('/tmp/example'),),Path('/tmp/destination'),True)
transfers.jobs.append(job);job.status='Copying';transfers.changed.emit()
assert center.busy_preview.isVisible()
job.status='Finished';transfers.changed.emit()
assert center.busy_preview.isHidden()
center.close();panel.close();d.close()
print('PASS: all three animated busy cursors, independent pointer settings, cursor restoration, browser activity and transfer activity.')
