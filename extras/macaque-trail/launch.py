#!/usr/bin/python3
"""Offline Macaque Trail Qt window; the included game never accesses the network."""
import os
import sys
from pathlib import Path
from PySide6.QtCore import Qt,QUrl
from PySide6.QtGui import QIcon,QShortcut,QKeySequence
from PySide6.QtWidgets import QApplication,QMainWindow,QMessageBox
from PySide6.QtWebEngineCore import QWebEngineProfile,QWebEnginePage,QWebEngineSettings,QWebEngineUrlRequestInterceptor
from PySide6.QtWebEngineWidgets import QWebEngineView
ROOT=Path(__file__).resolve().parent
GAME=(ROOT/'game').resolve()
def permitted(url):
    if url.toString()=='about:blank':return True
    if not url.isLocalFile() or url.host():return False
    try:
        path=Path(url.toLocalFile()).resolve()
        return path.is_relative_to(GAME) and path.suffix in {'.html','.js','.css','.png','.webp'}
    except (OSError,ValueError):return False
class LocalRequests(QWebEngineUrlRequestInterceptor):
    def interceptRequest(self,info):
        if not permitted(info.requestUrl()):info.block(True)
class LocalPage(QWebEnginePage):
    def acceptNavigationRequest(self,url,kind,main):return permitted(url)
    def createWindow(self,kind):return None
def main():
    app=QApplication(sys.argv)
    app.setApplicationName('Macaque Trail');app.setOrganizationName('MacaqueOS');app.setDesktopFileName('org.macaque.Trail')
    app.setWindowIcon(QIcon.fromTheme('org.macaque.Trail',QIcon(str(ROOT/'icon.png'))))
    if os.geteuid()==0 or os.environ.get('QTWEBENGINE_DISABLE_SANDBOX') or '--no-sandbox' in os.environ.get('QTWEBENGINE_CHROMIUM_FLAGS',''):
        QMessageBox.warning(None,'Macaque Trail','Start the game as a regular user with Chromium sandboxing enabled.')
        return 1
    data=Path(os.environ.get('XDG_DATA_HOME') or Path.home()/'.local/share')/'MacaqueOS'/'MacaqueTrail'
    data.mkdir(parents=True,exist_ok=True,mode=0o700)
    profile=QWebEngineProfile('MacaqueTrail',app)
    profile.setPersistentStoragePath(str(data/'storage'))
    profile.setCachePath(str(data/'cache'))
    interceptor=LocalRequests(profile);profile.setUrlRequestInterceptor(interceptor)
    profile.setHttpCacheType(QWebEngineProfile.HttpCacheType.MemoryHttpCache)
    profile.setPersistentCookiesPolicy(QWebEngineProfile.PersistentCookiesPolicy.NoPersistentCookies)
    window=QMainWindow();window.setWindowTitle('Macaque Trail')
    view=QWebEngineView(window);page=LocalPage(profile,view);view.setPage(page)
    page.settings().setAttribute(QWebEngineSettings.WebAttribute.LocalStorageEnabled,True)
    page.settings().setAttribute(QWebEngineSettings.WebAttribute.LocalContentCanAccessRemoteUrls,False)
    page.settings().setAttribute(QWebEngineSettings.WebAttribute.LocalContentCanAccessFileUrls,True)
    page.settings().setAttribute(QWebEngineSettings.WebAttribute.JavascriptCanOpenWindows,False)
    if hasattr(page,'permissionRequested'):page.permissionRequested.connect(lambda permission:permission.deny())
    else:page.featurePermissionRequested.connect(lambda origin,feature:page.setFeaturePermission(origin,feature,QWebEnginePage.PermissionPolicy.PermissionDeniedByUser))
    window.setCentralWidget(view);window.setMinimumSize(620,480);window.resize(1360,900)
    previous_maximized=True
    def leave_fullscreen():
        if window.isFullScreen():
            window.showMaximized() if previous_maximized else window.showNormal()
    def toggle_fullscreen():
        nonlocal previous_maximized
        if window.isFullScreen():leave_fullscreen()
        else:
            previous_maximized=window.isMaximized()
            window.showFullScreen()
    full=QShortcut(QKeySequence('F11'),window);full.activated.connect(toggle_fullscreen)
    esc=QShortcut(QKeySequence('Escape'),window);esc.activated.connect(leave_fullscreen)
    # Escape stays available to the web dialog unless native fullscreen is active.
    esc.setEnabled(False)
    from PySide6.QtCore import QEvent,QObject
    class FullscreenFilter(QObject):
        def eventFilter(self,obj,event):
            if event.type()==QEvent.WindowStateChange:esc.setEnabled(window.isFullScreen())
            return False
    monitor=FullscreenFilter(window);window.installEventFilter(monitor)
    view.load(QUrl.fromLocalFile(str(GAME/'index.html')))
    window.showMaximized()
    return app.exec()
if __name__=='__main__':sys.exit(main())
