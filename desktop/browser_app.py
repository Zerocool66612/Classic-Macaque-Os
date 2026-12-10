"""Embedded Qt WebEngine browser. Never disables Chromium's sandbox."""
import os,re
from urllib.parse import quote_plus
from pathlib import Path
from PySide6.QtCore import Qt,QUrl,QTimer
from PySide6.QtWidgets import *
from downloads import download_name
HOME='https://www.gimp.org/downloads/'

from menu_compat import Menu as QMenu

def browser_url(text):
    text=text.strip()
    if not text:raise ValueError('Enter a website address.')
    if '://' not in text:text='https://'+text
    url=QUrl(text)
    if not url.isValid() or url.scheme() not in ('https','http') or not url.host() or url.userInfo():raise ValueError('Use an HTTP or HTTPS website address without embedded credentials.')
    return url

class Browser(QWidget):
    app_name='Macaque Web'
    def __init__(self,d):
        super().__init__();self.d=d;self.profile=None;self.window=None;self.available=False;self.pages=[];self.downloads=[];self.download_rows=[];layout=QVBoxLayout(self);row=QHBoxLayout();layout.addLayout(row)
        for text,method in [('Back','back'),('Forward','forward'),('Reload','reload')]:b=QPushButton(text);b.clicked.connect(lambda checked=False,m=method:self.navigate_action(m));row.addWidget(b)
        self.address=QLineEdit();self.address.setPlaceholderText('Search or enter website address…');self.address.returnPressed.connect(self.go);row.addWidget(self.address,1);go=QPushButton('Go');go.clicked.connect(self.go);row.addWidget(go);new=QPushButton('+');new.setToolTip('New tab');new.clicked.connect(lambda:self.new_tab());row.addWidget(new)
        self.tabs=QTabWidget();self.tabs.setTabsClosable(True);self.tabs.setMovable(True);self.tabs.tabCloseRequested.connect(self.close_tab);self.tabs.currentChanged.connect(self.current_changed);layout.addWidget(self.tabs,1);self.status=QLabel();self.status.setWordWrap(True);layout.addWidget(self.status);footer=QHBoxLayout();layout.addLayout(footer)
        for text,url in [('GIMP',HOME),('Flathub','https://flathub.org/'),('Qt documentation','https://doc.qt.io/')]:b=QPushButton(text);b.clicked.connect(lambda checked=False,u=url:self.load(u));footer.addWidget(b)
        history=QPushButton('History');history.clicked.connect(self.history);footer.addWidget(history)
        bookmarks=QPushButton('Bookmarks');bookmarks.clicked.connect(self.bookmarks);footer.addWidget(bookmarks);add=QPushButton('Bookmark page');add.clicked.connect(self.bookmark);footer.addWidget(add);download=QPushButton('Downloads');download.clicked.connect(self.show_downloads);footer.addWidget(download)
        self.download_panel=QGroupBox('Web Downloads');self.download_layout=QVBoxLayout(self.download_panel);self.download_panel.hide();self.download_scroll=QScrollArea();self.download_scroll.setWidgetResizable(True);self.download_scroll.setMaximumHeight(200);self.download_scroll.setWidget(self.download_panel);self.download_scroll.hide();layout.addWidget(self.download_scroll)
        folder=QPushButton('Open Downloads folder');folder.clicked.connect(self.open_download_folder);self.download_layout.addWidget(folder)
        # Refuse insecure execution configurations instead of silently falling back.
        if hasattr(os,'geteuid') and os.geteuid()==0:self.status.setText('Web browsing requires a regular user account. Chromium sandboxing stays enabled.');return
        if os.environ.get('QTWEBENGINE_DISABLE_SANDBOX') or '--no-sandbox' in os.environ.get('QTWEBENGINE_CHROMIUM_FLAGS',''):self.status.setText('Remove the sandbox-disabling WebEngine environment options before browsing.');return
        try:
            from PySide6.QtWebEngineCore import QWebEngineProfile,QWebEnginePage,QWebEngineSettings
            from PySide6.QtWebEngineWidgets import QWebEngineView
            self.View=QWebEngineView;self.Page=QWebEnginePage
            # A named profile persists cookies and local storage across restarts.
            # Share one profile per desktop to avoid competing Chromium stores.
            if not getattr(d,'web_profile',None):
                root=Path(os.environ.get('XDG_DATA_HOME',str(Path.home()/'.local/share')))/'macaque'/'web'
                root.mkdir(parents=True,exist_ok=True,mode=0o700)
                profile=QWebEngineProfile('MacaqueWeb',d)
                profile.setPersistentStoragePath(str(root/'storage'))
                profile.setCachePath(str(root/'cache'))
                profile.setPersistentCookiesPolicy(QWebEngineProfile.PersistentCookiesPolicy.ForcePersistentCookies)
                profile.setHttpCacheType(QWebEngineProfile.HttpCacheType.DiskHttpCache)
                d.web_profile=profile
            self.profile=d.web_profile
            self.profile.downloadRequested.connect(self.request_download)
            self.available=True
            for url in d.state.get('web_tabs',[])[:20]:
                try:self.new_tab(url)
                except ValueError:pass
            if not self.tabs.count():self.new_tab()
            self.status.setText('Ready · website logins and cookies are saved on this computer.')
        except (ImportError,RuntimeError,OSError) as ex:self.status.setText('WebEngine is unavailable: '+str(ex))
    def attach(self,window):self.window=window
    def new_tab(self,url=None):
        if not self.available:return
        from PySide6.QtWebEngineCore import QWebEngineSettings
        browser=self
        class Page(self.Page):
            def acceptNavigationRequest(page,url,kind,main):
                if url.scheme() in ('https','http','data') or url.toString()=='about:blank':return True
                browser.status.setText('This browser opens HTTP/HTTPS pages only.');return False
            def createWindow(page,kind):return None # Site popups cannot escape the desktop.
        view=self.View();page=Page(self.profile,view);view.setPage(page);page.settings().setAttribute(QWebEngineSettings.FullScreenSupportEnabled,False);page.settings().setAttribute(QWebEngineSettings.JavascriptCanOpenWindows,False)
        if hasattr(page,'permissionRequested'):page.permissionRequested.connect(lambda permission:permission.deny())
        else:page.featurePermissionRequested.connect(lambda origin,feature,p=page:p.setFeaturePermission(origin,feature,self.Page.PermissionDeniedByUser))
        page.newWindowRequested.connect(self.new_window_requested)
        page.certificateError.connect(lambda error:error.rejectCertificate());view.urlChanged.connect(lambda value,v=view:self.url_changed(v,value));view.titleChanged.connect(lambda title,v=view:self.title_changed(v,title));view.loadFinished.connect(lambda ok,v=view:self.loaded(v,ok));self.tabs.addTab(view,'New tab');self.tabs.setCurrentWidget(view);self.pages.append(page)
        if url:view.load(browser_url(url))
        else:view.setHtml('<html><body style="font-family:sans-serif;background:#183d40;color:#ecf4e8;padding:40px"><h1>Macaque Web</h1><p>Browse inside your Classic desktop.</p><p>Enter an address above, or choose GIMP or Flathub below.</p></body></html>',QUrl('about:blank'))
        return view
    def load(self,text):
        try:url=browser_url(text)
        except ValueError as ex:self.status.setText(str(ex));return
        if not self.available:return
        if not self.tabs.count():self.new_tab()
        self.tabs.currentWidget().load(url)
    def go(self):
        value=self.address.text().strip()
        if value and '://' not in value and (' ' in value or '.' not in value):value='https://duckduckgo.com/?q='+quote_plus(value)
        self.load(value)
    def navigate_action(self,method):
        if self.tabs.currentWidget():getattr(self.tabs.currentWidget(),method)()
    def url_changed(self,view,url):
        if view is self.tabs.currentWidget():self.address.setText(url.toString())
    def title_changed(self,view,title):
        index=self.tabs.indexOf(view)
        if index>=0:self.tabs.setTabText(index,(title or 'Web')[:24])
    def history(self):
        menu=QMenu(self)
        for item in reversed(self.d.state.get('web_history',[])[-40:]):menu.addAction(item['title'],lambda checked=False,url=item['url']:self.load(url))
        menu.addAction('Clear history',self.clear_history)
        menu.exec(self.mapToGlobal(self.rect().center()))
    def clear_history(self):
        self.d.state['web_history']=[];self.d.persist()
    def loaded(self,view,ok):
        if ok and view.url().scheme() in ('http','https'):
            url=view.url().toString();items=self.d.state.get('web_history',[])
            self.d.state['web_history']=([i for i in items if i['url']!=url]+[{'title':view.title() or view.url().host(),'url':url}])[-200:];self.d.persist()
        if view is self.tabs.currentWidget():self.status.setText('Loaded. Click a download link to save a file. Automatic popups are blocked.' if ok else 'Page could not load. Check the address, network and TLS certificate.')
    def current_changed(self,index):
        view=self.tabs.widget(index)
        if view:self.address.setText(view.url().toString())
    def close_tab(self,index):
        view=self.tabs.widget(index)
        if view:view.stop();self.tabs.removeTab(index);page=view.page();self.pages.remove(page);page.deleteLater();view.deleteLater()
    def new_window_requested(self,request):
        # Follow deliberately clicked target=_blank links inside this browser.
        if not request.isUserInitiated():
            self.status.setText('Automatic popup blocked.');return
        url=request.requestedUrl()
        if url.scheme() not in ('http','https','blob','data'):return
        view=self.new_tab()
        if view:request.openIn(view.page())
    def show_downloads(self):
        visible=not self.download_scroll.isVisible();self.download_scroll.setVisible(visible);self.download_panel.setVisible(visible)
    def open_download_folder(self):
        folder=self.d.disk.root/'Downloads';folder.mkdir(parents=True,exist_ok=True);self.d.open_finder(folder)
    def request_download(self,request):
        try:
            folder=self.d.disk.root/'Downloads';folder.mkdir(parents=True,exist_ok=True)
            name=re.sub(r'[\x00-\x1f<>:"/\\|?*]','_',request.suggestedFileName()).strip('. ')[:160] or download_name(request.url())
            from model import Disk
            default=Disk.unused(folder/name)
            target,_=QFileDialog.getSaveFileName(self,'Save Web Download',str(default),'All files (*)')
            if not target:request.cancel();return
            target=Path(target)
            request.setDownloadDirectory(str(target.parent));request.setDownloadFileName(target.name)
        except (OSError,ValueError) as ex:
            request.cancel();self.status.setText('Cannot save download: '+str(ex));return
        row=QWidget();layout=QHBoxLayout(row);label=QLabel(target.name);label.setWordWrap(True);layout.addWidget(label,1)
        progress=QProgressBar();progress.setRange(0,0);layout.addWidget(progress)
        cancel=QPushButton('Cancel');cancel.clicked.connect(request.cancel);layout.addWidget(cancel)
        reveal=QPushButton('Show in folder');reveal.setEnabled(False);reveal.clicked.connect(lambda:self.d.open_finder(target.parent));layout.addWidget(reveal)
        self.download_layout.addWidget(row);self.download_panel.show();self.download_scroll.show();self.download_rows.append(row)
        # Retain recent results without accumulating unbounded widgets.
        if len(self.download_rows)>20:
            for old in list(self.download_rows):
                if old.property('finished'):
                    self.download_rows.remove(old);old.deleteLater();break
        self.downloads.append(request)
        def update():
            received,total=request.receivedBytes(),request.totalBytes()
            if total>0:progress.setRange(0,100);progress.setValue(min(100,int(received*100/total)))
            label.setText(target.name+f' · {received/1048576:.1f} MB'+(f' / {total/1048576:.1f} MB' if total>0 else ''))
        request.receivedBytesChanged.connect(update);request.totalBytesChanged.connect(update)
        def finished():
            from PySide6.QtWebEngineCore import QWebEngineDownloadRequest as R
            state=request.state()
            if state==R.DownloadInProgress:return
            if state==R.DownloadCompleted:
                progress.setRange(0,100);progress.setValue(100);label.setText(target.name+' · Saved');reveal.setEnabled(True)
                self.d.disk_changed.emit();self.d.play_sound('save');self.status.setText('Saved: '+str(target))
            else:
                progress.setRange(0,100);progress.setValue(0)
                reason='Cancelled' if state==R.DownloadCancelled else 'Failed: '+request.interruptReasonString()
                label.setText(target.name+' · '+reason);self.status.setText(reason)
            row.setProperty('finished',True);cancel.setEnabled(False)
            if request in self.downloads:self.downloads.remove(request)
        request.isFinishedChanged.connect(finished);request.accept();update();self.status.setText('Downloading: '+target.name)
    def bookmark(self):
        view=self.tabs.currentWidget()
        if not view or view.url().scheme() not in ('http','https'):return
        item={'title':view.title() or view.url().host(),'url':view.url().toString()};items=self.d.state.setdefault('web_bookmarks',[])
        if not any(old['url']==item['url'] for old in items):items.append(item);self.d.state['web_bookmarks']=items[-100:];self.d.persist();self.status.setText('Bookmark saved.')
    def bookmarks(self):
        menu=QMenu(self)
        for item in self.d.state.get('web_bookmarks',[]):menu.addAction(item['title'],lambda checked=False,url=item['url']:self.load(url))
        if not menu.actions():menu.addAction('No saved bookmarks').setEnabled(False)
        menu.exec(self.mapToGlobal(self.rect().center()))
    def can_close(self):
        if self.downloads and QMessageBox.question(self,'Downloads in progress','Close Macaque Web and cancel active downloads?',QMessageBox.Yes|QMessageBox.No,QMessageBox.No)!=QMessageBox.Yes:return False
        self.d.state['web_tabs']=[self.tabs.widget(i).url().toString() for i in range(self.tabs.count()) if self.tabs.widget(i).url().scheme() in ('http','https')][:20];self.d.persist()
        for request in list(self.downloads):request.cancel()
        if self.profile:
            try:self.profile.downloadRequested.disconnect(self.request_download)
            except (RuntimeError,TypeError):pass
        while self.tabs.count():self.close_tab(0)
        return True
