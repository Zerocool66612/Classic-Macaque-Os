"""Apply 0.55.29 to the verified and refreshed 0.55.28 runtime payload."""
from pathlib import Path
import shutil
import sys

HERE = Path(__file__).resolve().parent
root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path('desktop')


def edit(s, old, new):
    assert s.count(old) == 1, f'Expected one anchor: {old[:140]!r}'
    return s.replace(old, new, 1)


def drawers(s):
    assert 'MACAQUE_CENTERED_DRAWER_TABS_05528' in s
    s=edit(s, 'from PySide6.QtWidgets import QTabBar,QMenu', '''from PySide6.QtWidgets import QTabBar,QFileDialog
from menu_compat import Menu as QMenu
from PySide6.QtCore import QSize
from pathlib import Path
from drawer_preferences import (preferred_drawer_size, fit_drawer_size,
    valid_drawer_size, saved_drawer_entries, MAX_SAVED_DRAWERS)''')
    s=edit(s, 'self.bar.setExpanding(True);', 'self.bar.setExpanding(True);self.bar.setAcceptDrops(True);self.bar.installEventFilter(self);')
    s=edit(s, '''        if event.type() in (QEvent.Resize,QEvent.Show):QTimer.singleShot(0,self.layout)
        return False''', '''        if obj is self.bar and event.type() in (QEvent.DragEnter,QEvent.DragMove,QEvent.Drop):
            paths=self.folder_drop_paths(event.mimeData())
            if paths and self.d.state.get('desktop_tabs_enabled',True):
                # Pin a folder shortcut, never move or copy its contents.
                event.setDropAction(Qt.CopyAction)
                event.accept()
                if event.type()==QEvent.Drop:
                    for path in paths:self.pin_folder(path)
                return True
            event.ignore()
            return True
        if event.type() in (QEvent.Resize,QEvent.Show):QTimer.singleShot(0,self.layout)
        return False

    @staticmethod
    def folder_drop_paths(mime):
        paths=[]
        if mime.hasUrls():
            for url in mime.urls():
                if not url.isLocalFile():continue
                path=Path(url.toLocalFile())
                if path.is_dir() and path not in paths:paths.append(path)
        return paths

    def pin_folder(self,path=None):
        if not self.d.state.get('desktop_tabs_enabled',True):return
        if path is None:
            selected=QFileDialog.getExistingDirectory(self.bar,'Add Folder Tab',str(Path.home()))
            if not selected:return
            path=Path(selected)
        if not Path(path).is_dir():return
        from applications import Finder
        for w in self.records:
            if (isValid(w) and isinstance(w.content,Finder)
                    and Path(w.content.path).resolve()==Path(path).resolve()
                    and w.property('workspace')==self.d.workspace):
                self.bar.setCurrentIndex(self.index(w))
                return
        w=self.d.open_finder(path)
        if w is not None and isValid(w):
            self.attach(w)

    def default_size(self,fraction=(0.78,0.72)):
        viewport=self.d.area.viewport()
        return QSize(*preferred_drawer_size(viewport.width(),max(1,viewport.height()-30),fraction))

    def capture_size(self,w):
        record=self.records[w]
        if record['open'] and 'last_size' in record and w.size()!=record['last_size']:
            record['drawer_size']=w.size()
            record['last_size']=w.size()
            return True
        return False

    def resize_drawer(self,w,fraction):
        if w not in self.records:return
        record=self.records[w]
        record['drawer_size']=self.default_size(fraction)
        record.pop('last_size',None)
        self.open(w)
        self.save()''')
    s=edit(s, '    def attach(self,w,geometry=None):', '    def attach(self,w,geometry=None,drawer_size=None):')
    s=edit(s, "'drawer_size':w.size()", "'drawer_size':QSize(*drawer_size) if drawer_size else self.default_size()")
    s=edit(s, "        self.records[w]['open']=False;w.hide();self.layout()", "        self.capture_size(w);self.records[w]['open']=False;w.hide();self.layout();self.save()")
    s=edit(s, "            if other is not w and isValid(other) and other.property('workspace')==space:record['open']=False;other.hide()", """            if other is not w and isValid(other) and other.property('workspace')==space:
                self.capture_size(other);record['open']=False;other.hide()""")
    s=edit(s, 'self.d.area.setActiveSubWindow(w);w.content.setFocus()', 'self.d.area.setActiveSubWindow(w);w.content.setFocus();self.save()')
    s=edit(s, 'viewport=self.d.area.viewport();visible=[]', 'viewport=self.d.area.viewport();visible=[];size_changed=False')
    s=edit(s, "            if w.isMinimized():record['open']=False", "            size_changed=self.capture_size(w) or size_changed\n            if w.isMinimized():record['open']=False")
    s=edit(s, '        if not visible:self.bar.hide();return', '        if size_changed:self.save()\n        if not visible:self.bar.hide();return')
    s=edit(s, "            'QTabBar::tab:selected {font-weight:bold;}')", """            'QTabBar::tab:selected {font-weight:bold;border-bottom:2px solid '+c['text']+';} '
            'QTabBar QToolButton {background:'+c['title']+';color:'+c['text']+';border:1px solid '+c['stripe']+';}')""")
    s=edit(s, '''            if 'last_size' in record and w.size()!=record['last_size']:record['drawer_size']=w.size()
            size=record['drawer_size'];width=max(280,min(size.width(),viewport.width()));height_w=max(200,min(size.height(),max(200,y)))
            i=self.index(w);tab=self.bar.tabRect(i);x=max(0,min(left+tab.center().x()-width//2,viewport.width()-width));w.resize(width,height_w) if self.d.area.native else w.setGeometry(x,max(0,y-height_w),width,height_w);record['last_size']=w.size()''', '''            size=record['drawer_size']
            width,height_w=fit_drawer_size((size.width(),size.height()),viewport.width(),y)
            x=max(0,(viewport.width()-width)//2)
            if self.d.area.native:
                if w.size()!=QSize(width,height_w):w.resize(width,height_w)
            else:
                target=QRect(x,max(0,y-height_w),width,height_w)
                if w.geometry()!=target:w.setGeometry(target)
            record['last_size']=w.size()''')
    s=edit(s, '''                if item and item not in entries:entries.append(item)
        self.d.state['bottom_drawer_tabs']=entries
        self.d.persist()''', '''                if item:
                    size=self.records[w].get('drawer_size')
                    if size is not None:item['drawer_size']=[size.width(),size.height()]
                    entries.append(item)
        entries=saved_drawer_entries(entries)
        if self.d.state.get('bottom_drawer_tabs')!=entries:
            self.d.state['bottom_drawer_tabs']=entries
            self.d.persist()''')
    s=edit(s, 'for item in entries[:30]:', 'for item in entries[:MAX_SAVED_DRAWERS]:')
    s=edit(s, '                    self.attach(w)', "                    self.attach(w,drawer_size=valid_drawer_size(item.get('drawer_size')))")
    s=edit(s, '        self.save();self.shutting_down=True', '''        for w in self.records:
            if isValid(w):self.capture_size(w)
        self.save();self.shutting_down=True''')
    s=edit(s, "        menu.addAction('Detach as Normal Window',lambda:self.detach(w));", """        sizes=menu.addMenu('Drawer Size')
        for label,fraction in [('Compact',(0.52,0.48)),('Large',(0.78,0.72)),('Maximum',(0.98,0.98))]:
            sizes.addAction(label,lambda checked=False,f=fraction:self.resize_drawer(w,f))
        menu.addAction('Add Folder Tab…',lambda:self.pin_folder())
        menu.addAction('Detach as Normal Window',lambda:self.detach(w));""")
    return s


def browser(s):
    s=edit(s, 'from downloads import download_name', '''from downloads import download_name
from web_spellcheck import (LANGUAGES, preferences, apply_spellcheck,
    configure_dictionary_path, available_languages)''')
    s=edit(s, '        self.tabs=QTabWidget();', '''        self.spell_button=QToolButton()
        self.spell_button.setText('Spelling')
        self.spell_button.setToolTip('Website spell check and dictionary language')
        self.spell_button.setPopupMode(QToolButton.InstantPopup)
        self.spell_menu=QMenu(self.spell_button)
        self.spell_menu.aboutToShow.connect(self.refresh_spell_menu)
        self.spell_button.setMenu(self.spell_menu)
        row.addWidget(self.spell_button)
        self.tabs=QTabWidget();''')
    s=edit(s, '            from PySide6.QtWebEngineCore import QWebEngineProfile,QWebEnginePage,QWebEngineSettings', '''            configure_dictionary_path()
            from PySide6.QtWebEngineCore import QWebEngineProfile,QWebEnginePage,QWebEngineSettings''')
    s=edit(s, '            self.profile.downloadRequested.connect(self.request_download)', '''            apply_spellcheck(self.profile,d.state)
            self.profile.downloadRequested.connect(self.request_download)''')
    s=edit(s, '    def attach(self,window):', '''    def refresh_spell_menu(self):
        self.spell_menu.clear()
        enabled,language=preferences(self.d.state)
        installed=available_languages()
        toggle=self.spell_menu.addAction('Check spelling in websites')
        toggle.setCheckable(True);toggle.setChecked(enabled)
        toggle.triggered.connect(lambda checked:self.set_spellcheck(enabled=checked))
        self.spell_menu.addSeparator()
        for code,label in LANGUAGES.items():
            action=self.spell_menu.addAction(label if code in installed else label+' (not installed)')
            action.setCheckable(True);action.setChecked(code==language)
            action.setEnabled(code in installed)
            action.triggered.connect(lambda checked=False,c=code:self.set_spellcheck(language=c))
        if language not in installed:
            missing=self.spell_menu.addAction('Dictionary unavailable — install language package')
            missing.setEnabled(False)

    def set_spellcheck(self,enabled=None,language=None):
        # Spell preferences are desktop-wide, not browsing history. Update all
        # currently open profiles, including off-the-record profiles.
        if enabled is not None:self.d.state['web_spellcheck_enabled']=bool(enabled)
        if language in LANGUAGES:self.d.state['web_spellcheck_language']=language
        profiles=[self.profile,getattr(self.d,'web_profile',None)]
        area=getattr(self.d,'area',None)
        if area is not None:
            for w in area.subWindowList():
                content=getattr(w,'content',None)
                if isinstance(content,Browser):profiles.append(content.profile)
        seen=set()
        for profile in profiles:
            if profile is not None and id(profile) not in seen:
                seen.add(id(profile));apply_spellcheck(profile,self.d.state)
        self.d.persist()

    def attach(self,window):''')
    return s


for name, transform in [('desktop_tabs.py',drawers),('browser_app.py',browser)]:
    path=root/name
    result=transform(path.read_text())
    compile(result,str(path),'exec')
    path.write_text(result)

for name in ('drawer_preferences.py','web_spellcheck.py'):
    shutil.copyfile(HERE/name,root/name)

# Existing browser regression uses a profile double rather than Chromium.
path=root/'test_browser_polish.py'
s=path.read_text()
s=edit(s,"self.args=args;self.downloadRequested=Mock()", "self.args=args;self.downloadRequested=Mock();self.setSpellCheckLanguages=Mock();self.setSpellCheckEnabled=Mock()")
path.write_text(s)
