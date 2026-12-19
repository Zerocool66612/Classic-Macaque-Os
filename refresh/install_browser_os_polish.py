"""Apply 0.55.26 changes to the verified, refreshed desktop payload."""
from pathlib import Path
import re, shutil, sys
root=Path(sys.argv[1]) if len(sys.argv)>1 else Path('desktop')
assets=Path(__file__).resolve().parent
def replace(s,old,new):
    if s.count(old)!=1:raise ValueError('Expected one occurrence: '+old)
    return s.replace(old,new,1)
def edit(name,fn):
    p=root/name
    s=fn(p.read_text())
    if p.suffix=='.py':compile(s,str(p),'exec')
    p.write_text(s)

def browser(s):
    s,n=re.subn(r"    def __init__\(self,d(,reason='normal launch')?\):",lambda m:m[0][:-2]+",private=False):",s,count=1)
    assert n==1
    s=replace(s,'self.d=d;self.profile=None','self.d=d;self.private=bool(private);self.profile=None;self._native_fs=None;self._site_fullscreen_view=None')
    s=replace(s,'row.addWidget(new)','row.addWidget(new);full=QPushButton("Full Screen");full.setToolTip("Full screen (F11)");full.clicked.connect(self.toggle_browser_fullscreen);row.addWidget(full)')
    s=replace(s,'self.tabs.tabCloseRequested.connect(self.close_tab)','self.tabs.tabCloseRequested.connect(self.close_user_tab)')
    s=replace(s,"        history=QPushButton('History');","""        private_button=QPushButton('Private Window')
        private_button.setToolTip('Open a separate private session (Ctrl+Shift+N)')
        private_button.clicked.connect(self.open_private_window)
        footer.addWidget(private_button)
        if self.private:
            self.app_name='Macaque Web — Private'
            row.addWidget(QLabel('PRIVATE'))
        history=QPushButton('History');""")
    s=replace(s,'footer.addWidget(download)','footer.addWidget(download)\n        for button in (history,bookmarks,add):button.setEnabled(not self.private)')
    a=s.index("            if not getattr(d,'web_profile',None):")
    z=s.index('            self.profile.downloadRequested.connect',a)
    s=s[:a]+"""            if self.private:
                self.profile=QWebEngineProfile(self)
                if not self.profile.isOffTheRecord():
                    raise RuntimeError('Private profile was not created.')
            else:
"""+''.join('    '+line if line.strip() else line for line in s[a:z].splitlines(keepends=True))+s[z:]
    s=replace(s,"d.state.get('web_tabs',[])[:20]","([] if self.private else d.state.get('web_tabs',[])[:20])")
    s=replace(s,"        if ok and view.url().scheme()","        if not self.private and ok and view.url().scheme()")
    s=replace(s,'    def history(self):\n',"""    def history(self):
        if self.private:return self.status.setText('Private browsing history is not saved.')
""")
    for name in ('clear_history','bookmark','bookmarks'):
        s=replace(s,f'    def {name}(self):\n',f"    def {name}(self):\n        if self.private:return self.status.setText('Not available in Private mode.')\n")
    s=replace(s,"        self.d.state['web_tabs']=urls[:20]\n        self.d.persist()","        if not self.private:\n            self.d.state['web_tabs']=urls[:20]\n            self.d.persist()")
    s=replace(s,"self.status.setText('Ready · website logins and cookies are saved on this computer.')","self.status.setText('Private mode · browsing data is temporary; downloaded files remain.' if self.private else 'Ready · website logins and cookies are saved on this computer.')")
    s=replace(s,'QWebEngineSettings.FullScreenSupportEnabled,False','QWebEngineSettings.FullScreenSupportEnabled,True')
    s=replace(s,"        if hasattr(page,'permissionRequested'):","        page.fullScreenRequested.connect(lambda request,v=view:self.web_fullscreen_request(v,request))\n        if hasattr(page,'permissionRequested'):")
    s=replace(s,'    def can_close(self):\n','    def can_close(self):\n        self.leave_browser_fullscreen()\n')
    s=replace(s,'    def close_tab(self,index):\n        view=self.tabs.widget(index)','    def close_tab(self,index):\n        view=self.tabs.widget(index)\n        if view is self._site_fullscreen_view and view is not None:self.leave_browser_fullscreen()')
    s=replace(s,'    def new_tab(self,url=None,replace54=None):\n        if not self.available:return','    def new_tab(self,url=None,replace54=None):\n        if not self.available:return\n        if self._native_fs:self.leave_browser_fullscreen()')
    s=replace(s,'    def attach(self,window):self.window=window',"""    def attach(self,window):
        self.window=window
        from PySide6.QtGui import QShortcut,QKeySequence
        self._web_shortcuts=[]
        def bind(key,callback):
            shortcut=QShortcut(QKeySequence(key),self)
            shortcut.setContext(Qt.WidgetWithChildrenShortcut)
            shortcut.activated.connect(callback)
            self._web_shortcuts.append(shortcut)
            return shortcut
        if getattr(getattr(self.d,'area',None),'native',True):
            bind('F11',self.toggle_browser_fullscreen)
        self._fs_escape=bind('Esc',self.leave_browser_fullscreen)
        self._fs_escape.setEnabled(False)
        bind('Ctrl+L',self.focus_address)
        bind('Ctrl+T',self.new_tab)
        bind('Ctrl+R',lambda:self.navigate_action('reload'))
        bind('Ctrl+Shift+N',self.open_private_window)

    def focus_address(self):
        self.leave_browser_fullscreen()
        self.address.setFocus();self.address.selectAll()

    def open_private_window(self):
        self.leave_browser_fullscreen()
        self.d.window('Macaque Web — Private',Browser(self.d,private=True),(1050,690))

    def close_user_tab(self,index):
        self.close_tab(index)
        if self.available and not self.tabs.count():self.new_tab()

    def toggle_browser_fullscreen(self):
        if self._native_fs:self.leave_browser_fullscreen()
        else:self.enter_browser_fullscreen()

    def enter_browser_fullscreen(self):
        view=self.tabs.currentWidget()
        if not self.window or not self.available or view is None or not hasattr(view,'page'):return False
        if self._native_fs:return True
        w=self.window
        # Use the native Wayland top-level window without reparenting the page.
        # An embedded MDI preview cannot itself request compositor fullscreen.
        if not w.isWindow():
            self.status.setText('Browser fullscreen requires the native desktop session.')
            return False
        saved=[];hidden=[]
        def hide(layout):
            for i in range(layout.count()):
                item=layout.itemAt(i);v=item.widget()
                if v is self or v is self.tabs:continue
                if v is not None:
                    hidden.append((v,v.isHidden()));v.hide()
                elif item.layout():hide(item.layout())
        for layout in (self.layout(),w.widget().layout()):
            saved.append((layout,layout.contentsMargins(),layout.spacing()))
            hide(layout);layout.setContentsMargins(0,0,0,0);layout.setSpacing(0)
        self._native_fs=(w.isMaximized(),saved,hidden,self.tabs.tabBar().isHidden())
        self.tabs.tabBar().hide()
        self._fs_escape.setEnabled(True)
        w.showFullScreen()
        view.setFocus()
        return True

    def leave_browser_fullscreen(self,notify_site=True):
        saved=self._native_fs
        if not saved:return
        self._native_fs=None
        site=self._site_fullscreen_view
        self._site_fullscreen_view=None
        maximized,layouts,hidden,tab_hidden=saved
        self._fs_escape.setEnabled(False)
        for layout,margins,spacing in layouts:
            layout.setContentsMargins(margins);layout.setSpacing(spacing)
        for widget,was_hidden in hidden:widget.setVisible(not was_hidden)
        self.tabs.tabBar().setVisible(not tab_hidden)
        (self.window.showMaximized if maximized else self.window.showNormal)()
        if notify_site and site is not None:site.page().triggerAction(self.Page.WebAction.ExitFullScreen)
        view=self.tabs.currentWidget()
        if view:view.setFocus()

    def web_fullscreen_request(self,view,request):
        if request.toggleOn():
            if view is self.tabs.currentWidget() and self.enter_browser_fullscreen():
                self._site_fullscreen_view=view;request.accept()
            else:request.reject()
        else:
            request.accept()
            if view is self._site_fullscreen_view:self.leave_browser_fullscreen(False)
""")
    # Fullscreen changes initiated by the compositor (e.g. external window shortcuts).
    s=replace(s,'        self._web_shortcuts=[]','        self._web_shortcuts=[]\n        window.installEventFilter(self)')
    s=replace(s,'    def focus_address(self):','''    def eventFilter(self,obj,event):
        from PySide6.QtCore import QEvent
        if obj is self.window and event.type()==QEvent.WindowStateChange and self._native_fs and not obj.isFullScreen():
            QTimer.singleShot(0,self.restore_external_fullscreen)
        return super().eventFilter(obj,event)

    def restore_external_fullscreen(self):
        if self._native_fs and self.window is not None and not self.window.isFullScreen():self.leave_browser_fullscreen()

    def focus_address(self):''')
    # Browser downloads that start during a game need visible controls.
    s=replace(s,'    def request_download(self,request):\n','    def request_download(self,request):\n        self.leave_browser_fullscreen()\n')
    return s

def desktop(s):
    s=replace(s,"                if isinstance(w.content,cls):\n                    if w.shaded:","                if isinstance(w.content,cls) and not (name=='Macaque Web' and getattr(w.content,'private',False)):\n                    if w.shaded:")
    # Preserve the desktop's F11 preview action; native browser handles its own shortcut.
    return s

def dialogs(s):
    a=s.index('def decorate(dialog, desktop):');b=s.index('\ndef question(',a)
    return '''"""Theme Qt dialog contents without overlaying layout-managed widgets."""
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QMessageBox,QFileDialog

def decorate(dialog, desktop):
    """Use native title decorations and let Qt manage dialog geometry."""
    if isinstance(dialog,QFileDialog):dialog.setOption(QFileDialog.DontUseNativeDialog,True)
    if not getattr(dialog,'_macaque_safe_frame',False):
        dialog.setWindowFlag(Qt.FramelessWindowHint,False)
        dialog.setWindowFlag(Qt.WindowTitleHint,True)
        dialog.setWindowFlag(Qt.WindowCloseButtonHint,True)
        dialog._macaque_safe_frame=True
    from theme import stylesheet as theme_stylesheet
    dialog.setStyleSheet(theme_stylesheet(desktop.state.get('mode','classic'),desktop.state.get('accent','#a9d7ff')))
    return dialog
'''+s[b:]

def decorations(s):
    return replace(s,"    node(theme, 'name').text = family","""    from native_decoration_assets import build
    try:family=build(family,state)
    except (OSError,ValueError):pass # Preserve the existing compositor theme if theme storage is unavailable.
    node(theme, 'name').text = family""")

edit('browser_app.py',browser)
edit('desktop.py',desktop)
edit('classic_dialogs.py',dialogs)
edit('decoration_settings.py',decorations)
edit('desktop_tabs.py',lambda s:replace(s,'        from applications import Finder\n        from pathlib import Path\n        if isinstance(w.content,Finder):','        if getattr(w.content,\'private\',False):return None\n        from applications import Finder\n        from pathlib import Path\n        if isinstance(w.content,Finder):'))
def window_test(s):
    s=replace(s,"{'XDG_CONFIG_HOME':config}","{'XDG_CONFIG_HOME':config,'XDG_DATA_HOME':config}")
    return replace(s,"('Macaque Platinum' if style=='Classic' else 'Macaque Traffic')","('Macaque Native Classic Classic' if style=='Classic' else 'Macaque Native Traffic Classic')")
edit('test_window_controls.py',window_test)
if (root/'test_appearance_05519.py').exists():
    edit('test_appearance_05519.py',lambda s:replace(s,'        assert dialog.windowFlags() & Qt.FramelessWindowHint\n        assert dialog._macaque_title_bar.width()==dialog.width()','        assert not (dialog.windowFlags() & Qt.FramelessWindowHint)\n        assert dialog.findChild(QLabel).isVisible()') if '        assert dialog._macaque_title_bar.width()' in s else replace(s,'    assert dialog.windowFlags() & Qt.FramelessWindowHint\n    assert dialog._macaque_title_bar.width()==dialog.width()','    assert not (dialog.windowFlags() & Qt.FramelessWindowHint)\n    assert dialog.findChild(QLabel).isVisible()'))
edit('run_checks.py',lambda s:replace(s,"checks=[","checks=['test_browser_polish.py','test_native_decoration_assets.py',"))
for name in ('native_decoration_assets.py','test_browser_polish.py','test_native_decoration_assets.py','test_classic_dialogs.py'):
    shutil.copyfile(assets/name,root/name)
print('Prepared browser and OS polish')
