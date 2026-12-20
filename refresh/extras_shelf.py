"""Catalog UI; account-local tools and separately packaged games."""
from PySide6.QtCore import Qt,QSize,QTimer
from PySide6.QtGui import QDesktopServices
from PySide6.QtCore import QUrl
from PySide6.QtWidgets import *
from . import APPS, categories, badge, installed, register, launch, BASE
from .catalog_data import GAMES, package_name, release_url

class Shelf(QWidget):
    def __init__(self,d):
        super().__init__();self.d=d
        layout=QVBoxLayout(self)
        title=QLabel('Macaque Extras');title.setStyleSheet('font-size:20px;font-weight:bold');layout.addWidget(title)
        top=QHBoxLayout();layout.addLayout(top)
        self.search=QLineEdit();self.search.setPlaceholderText('Search games and tools…');self.search.setClearButtonEnabled(True);top.addWidget(self.search,1)
        self.filter=QComboBox();self.filter.addItems(['All categories','Games','Installed','Included tools']+[cat for cat in categories if cat!='Games']);top.addWidget(self.filter)
        self.view=QComboBox();self.view.addItems(['Grid','List']);top.addWidget(self.view)
        refresh=QPushButton('Refresh');refresh.clicked.connect(self.refresh);top.addWidget(refresh)
        self.count=QLabel();layout.addWidget(self.count)
        self.list=QListWidget();self.list.setWordWrap(True);layout.addWidget(self.list,1)
        self.details=QLabel();self.details.setWordWrap(True);self.details.setTextFormat(Qt.PlainText);layout.addWidget(self.details)
        row=QHBoxLayout();layout.addLayout(row)
        for name,label,fn in [('allbtn','Install included tools…',self.all),('source','Source credits',self.credits),('toggle','Install',self.change),('open','Open',self.start)]:
            b=QPushButton(label);setattr(self,name,b);row.addWidget(b);b.clicked.connect(fn)
        self.search.textChanged.connect(self.refresh);self.filter.currentIndexChanged.connect(self.refresh)
        self.view.currentIndexChanged.connect(self.change_view)
        self.list.currentItemChanged.connect(self.select);self.list.itemDoubleClicked.connect(self.start)
        self.timer=QTimer(self);self.timer.setInterval(2500);self.timer.timeout.connect(self.check_installed)
        self.change_view()

    def key(self):
        item=self.list.currentItem()
        return item.data(Qt.UserRole) if item else None

    def change_view(self,*args):
        grid=self.view.currentIndex()==0
        self.list.setViewMode(QListView.IconMode if grid else QListView.ListMode)
        self.list.setMovement(QListView.Static)
        self.list.setResizeMode(QListView.Adjust)
        self.list.setWrapping(grid)
        self.list.setIconSize(QSize(64,64) if grid else QSize(40,40))
        self.list.setGridSize(QSize(184,122) if grid else QSize())
        self.list.setSpacing(4)
        self.refresh()

    def snapshot(self):return {k:installed(k) for k in APPS}

    def check_installed(self):
        if self.snapshot()!=getattr(self,'last_snapshot',{}):self.refresh()

    def showEvent(self,event):
        super().showEvent(event)
        self.refresh();self.timer.start()

    def hideEvent(self,event):
        self.timer.stop();super().hideEvent(event)

    def refresh(self,*args):
        key=self.key()
        self.last_snapshot=self.snapshot()
        cat=self.filter.currentText()
        query=self.search.text().strip().casefold()
        grid=self.view.currentIndex()==0
        self.list.blockSignals(True)
        self.list.clear()
        idx=0
        try:
            for k in [*GAMES,*(k for k in APPS if k not in GAMES)]:
                a=APPS[k];on=self.last_snapshot[k]
                if query not in ' '.join(a[:4]).casefold():continue
                if cat=='Installed' and not on:continue
                if cat=='Included tools' and k in GAMES:continue
                if cat in categories and a[1]!=cat:continue
                if key==k:idx=self.list.count()
                status='Installed' if on else 'Separate download' if k in GAMES else 'Included · not installed'
                label=f'{a[0]}\n{status}' if grid else f'{a[0]}    ·    {a[1]}    ·    {status}\n{a[2]}'
                item=QListWidgetItem(badge(k),label);item.setData(Qt.UserRole,k)
                item.setToolTip(a[2]);self.list.addItem(item)
            if self.list.count():self.list.setCurrentRow(idx)
        finally:self.list.blockSignals(False)
        count=sum(self.last_snapshot.values())
        self.count.setText(f'{self.list.count()} shown  ·  {len(APPS)} available  ·  {count} installed')
        self.select()

    def select(self,*args):
        key=self.key();on=bool(key and installed(key))
        self.toggle.setEnabled(bool(key));self.open.setEnabled(on)
        self.toggle.setText('Remove' if on else 'Install')
        if not key:
            self.details.setText('No matching apps. Try a different search or category.');return
        a=APPS[key]
        if key in GAMES:
            self.toggle.setText('Release / update…' if on else 'Get game…')
            self.details.setText(f'{a[0]} · Published version {GAMES[key]["version"]}\n{a[2]}\n{package_name(key)} · Separate Debian download; release includes a SHA256 checksum.')
        else:
            self.details.setText(f'{a[0]} · {a[3]}\n{a[2]}\nIncluded offline tool. Install adds it to the Applications → Macaque Extras menu for this user.')

    def change(self):
        key=self.key()
        if not key:return
        if key in GAMES:
            url=release_url(key)
            try:
                browser=self.d.launch('Macaque Web')
                if browser is not None and getattr(browser.content,'available',False):
                    browser.content.load(url);return
            except (AttributeError,RuntimeError):pass
            if not QDesktopServices.openUrl(QUrl(url)):
                self.d.error('Open this official download page in your browser: '+url)
            return
        if installed(key) and QMessageBox.question(self,'Remove app','Remove '+APPS[key][0]+' from your account? Saved documents remain.')!=QMessageBox.Yes:return
        try:register(key,not installed(key))
        except OSError as ex:self.d.error(str(ex))
        self.refresh()

    def all(self):
        if QMessageBox.question(self,'Install included tools',f'Add all {len(APPS)-len(GAMES)} included tools to your account? Games are separate downloads.',QMessageBox.Yes|QMessageBox.No,QMessageBox.No)!=QMessageBox.Yes:return
        try:
            for key in APPS:
                if key not in GAMES:register(key,True)
        except OSError as ex:self.d.error(str(ex))
        self.refresh()

    def credits(self):self.d.text_window('Source credits',(BASE/'CREDITS.txt').read_text(),(660,480))

    def start(self,*args):
        key=self.key()
        if key and installed(key):launch(self.d,key)
        elif key in GAMES:self.change()
