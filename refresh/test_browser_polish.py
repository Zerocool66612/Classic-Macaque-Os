"""Exercise actual browser window widgets without starting Chromium or relaxing the sandbox."""
import os
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
from unittest.mock import Mock,patch
from PySide6.QtCore import Qt,QUrl
from PySide6.QtWidgets import QApplication,QWidget,QLabel,QVBoxLayout,QMdiSubWindow
from browser_app import Browser
app=QApplication.instance() or QApplication([])
class Owner(QWidget):
    def __init__(self):
        super().__init__()
        self.state={'web_tabs':['https://example.org/'], 'web_history':[{'url':'https://example.org/','title':'Normal'}], 'web_bookmarks':[]}
        self.persist=Mock()
d=Owner()
class Profile:
    def __init__(self,*args):self.args=args;self.downloadRequested=Mock()
    def isOffTheRecord(self):return len(self.args)==1
from PySide6.QtWebEngineCore import QWebEnginePage
with patch('browser_app.os.geteuid',return_value=1000),patch('PySide6.QtWebEngineCore.QWebEngineProfile',Profile),patch.object(Browser,'new_tab') as new_tab:
    normal_profile=d.web_profile=object()
    b=Browser(d,private=True)
    assert b.available and b.private and b.profile.args==(b,)
    assert b.profile.isOffTheRecord() and d.web_profile is normal_profile
    new_tab.assert_called_once_with(None)
    original=dict(d.state)
    view=Mock();view.url.return_value=QUrl('https://private.example/');view.title.return_value='Private'
    b.loaded(view,True);b.bookmark();b.clear_history()
    assert b.can_close()
    assert d.state==original and not d.persist.called
    b.deleteLater()
with patch('browser_app.os.geteuid',return_value=0):
    b=Browser(d)
assert not b.available # sandbox refusal stays intact
b.available=True;b.Page=QWebEnginePage
class View(QWidget):
    def __init__(self):
        super().__init__();self._page=Mock()
    def page(self):return self._page
    def url(self):return QUrl('https://example.org/')
view=View();other=View()
b.tabs.addTab(view,'Test')
b.tabs.addTab(other,'Other')
b.tabs.setCurrentWidget(view)
w=QMdiSubWindow();w.setWindowFlags(Qt.Window|Qt.FramelessWindowHint)
panel=QWidget();layout=QVBoxLayout(panel);layout.setContentsMargins(2,2,2,2)
title=QLabel('Macaque Web');layout.addWidget(title);layout.addWidget(b)
w.setWidget(panel);w.resize(800,600);w.show();b.attach(w);app.processEvents()
assert title.isVisible()
margins=layout.contentsMargins()
assert b.enter_browser_fullscreen();app.processEvents()
assert w.isFullScreen() and title.isHidden() and b.tabs.tabBar().isHidden() and b.address.isHidden()
# Address is inside a layout, not reparented; the same live web page remains.
assert b.tabs.currentWidget() is view and b.tabs.count()==2
assert b._fs_escape.isEnabled()
b.leave_browser_fullscreen();app.processEvents()
assert not w.isFullScreen() and title.isVisible() and b.tabs.tabBar().isVisible() and b.address.isVisible()
assert layout.contentsMargins()==margins and not b._fs_escape.isEnabled()
on=Mock();on.toggleOn.return_value=True
b.web_fullscreen_request(other,on);on.reject.assert_called_once();assert not b._native_fs
on.reset_mock();b.web_fullscreen_request(view,on);on.accept.assert_called_once();assert b._site_fullscreen_view is view
off=Mock();off.toggleOn.return_value=False
b.web_fullscreen_request(other,off);assert b._native_fs
b.leave_browser_fullscreen();app.processEvents()
view.page().triggerAction.assert_called_once_with(QWebEnginePage.WebAction.ExitFullScreen)
assert not b._native_fs
b.focus_address();assert b.address.selectedText()==b.address.text()
w.close()
print('PASS: separate private profile and state, sandbox guard, native fullscreen entry/exit, active-page requests and browser controls.')
