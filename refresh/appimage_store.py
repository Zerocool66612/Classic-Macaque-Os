"""Software Center catalog for installing official AppImages without root."""
from pathlib import Path
import os
import tempfile
from PySide6.QtCore import Qt, QThread, Signal, QUrl
from PySide6.QtGui import QDesktopServices, QIcon
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLineEdit,
    QCheckBox, QListWidget, QListWidgetItem, QLabel, QPushButton, QMessageBox,
    QProgressBar)
from appimage_catalog import CATALOG, filename, source_page, resolve, download
from appimage_install import install_image, validate_image

class CatalogJob(QThread):
    progress = Signal(int)
    message = Signal(str)
    def __init__(self, parent, key, target, replacing):
        super().__init__(parent)
        self.key, self.target, self.replacing = key, target, replacing
        self.error = ''
        self.version = ''
    def run(self):
        try:
            target = self.target
            if target.resolve()!=target or not target.is_dir():
                raise ValueError('The Applications/AppImages folder has been redirected.')
            folder_stat=target.stat()
            dest=target/filename(self.key)
            previous=None
            if self.replacing:
                if dest.is_symlink():
                    raise ValueError('Cannot replace a redirected AppImage.')
                validate_image(dest)
                previous=dest.stat()
            elif os.path.lexists(dest):
                raise ValueError('An AppImage with this name already exists.')
            self.message.emit('Checking the latest stable publisher release…')
            asset=resolve(self.key)
            with tempfile.TemporaryDirectory(prefix='.catalog-download-',dir=target) as temp:
                source=Path(temp)/filename(self.key)
                self.message.emit('Downloading '+CATALOG[self.key][0]+' '+asset[3]+'…')
                self.version=download(asset,source,self.progress.emit)
                if target.resolve()!=target or not os.path.samestat(folder_stat,target.stat()):
                    raise ValueError('The Applications folder changed during download.')
                if previous and (dest.is_symlink() or not os.path.samestat(previous,dest.stat())):
                    raise ValueError('The installed AppImage changed during download.')
                self.message.emit('Verified SHA256. Installing in Applications…')
                install_image(source,target,lambda p:self.progress.emit(95+p*5//100),
                              replacement=dest if self.replacing else None)
        except Exception as error:
            self.error=str(error) or type(error).__name__

class AppImageStore(QWidget):
    def __init__(self,desktop):
        super().__init__()
        self.d=desktop
        self.job=None
        v=QVBoxLayout(self)
        top=QHBoxLayout();v.addLayout(top)
        self.query=QLineEdit()
        self.query.setPlaceholderText('Search AppImages…')
        self.query.setClearButtonEnabled(True)
        top.addWidget(self.query,1)
        self.installed_only=QCheckBox('Installed only');top.addWidget(self.installed_only)
        self.items=QListWidget();v.addWidget(self.items,1)
        self.details=QLabel();self.details.setWordWrap(True);self.details.setTextFormat(Qt.PlainText);v.addWidget(self.details)
        self.status=QLabel('Official publisher downloads · Installed for your account only.')
        self.status.setWordWrap(True);self.status.setTextFormat(Qt.PlainText);v.addWidget(self.status)
        self.progress=QProgressBar();self.progress.hide();v.addWidget(self.progress)
        row=QHBoxLayout();v.addLayout(row)
        for attr,label,callback in (
            ('install_button','Install',self.install),('launch_button','Open App',self.launch),
            ('remove_button','Remove…',self.remove),('source_button','Publisher page',self.source),
            ('library_button','AppImage Library',lambda:self.d.launch('AppImage Library'))):
            button=QPushButton(label);setattr(self,attr,button);row.addWidget(button);button.clicked.connect(callback)
        self.query.textChanged.connect(self.refresh);self.installed_only.toggled.connect(self.refresh)
        self.items.currentItemChanged.connect(self.select)
        self.items.itemActivated.connect(lambda item:self.launch() if self.installed(self.key()) else self.install())
        desktop.disk_changed.connect(self.refresh)
        self.refresh()
    def key(self):
        item=self.items.currentItem()
        return item.data(Qt.UserRole) if item else None
    def path(self,key):
        return self.d.disk.appimages/filename(key)
    def installed(self,key):
        if not key:return False
        path=self.path(key)
        return path.parent.resolve()==path.parent and path.is_file() and not path.is_symlink()
    def refresh(self,*args):
        old=self.key();q=self.query.text().strip().casefold()
        self.items.blockSignals(True);self.items.clear()
        selection=0
        for key,(name,desc,repo) in sorted(CATALOG.items(),key=lambda pair:pair[1][0].casefold()):
            on=self.installed(key)
            if (self.installed_only.isChecked() and not on) or q not in (name+' '+desc).casefold():
                continue
            item=QListWidgetItem(QIcon.fromTheme(key),name+'  ·  '+('Installed' if on else desc))
            item.setData(Qt.UserRole,key)
            if key==old:selection=self.items.count()
            self.items.addItem(item)
        if self.items.count():self.items.setCurrentRow(selection)
        self.items.blockSignals(False);self.select()
    def select(self,*args):
        key=self.key();on=self.installed(key);idle=self.job is None
        self.install_button.setEnabled(bool(key) and idle)
        self.install_button.setText('Update / Reinstall…' if on else 'Install…')
        self.launch_button.setEnabled(on and idle);self.remove_button.setEnabled(on and idle)
        self.source_button.setEnabled(bool(key))
        self.details.setText(CATALOG[key][0]+' — '+CATALOG[key][1]+'\n'+source_page(key) if key
                             else 'No matching catalog applications.')
    def confirm(self,title,body):
        return QMessageBox.question(self,title,body,QMessageBox.Yes|QMessageBox.No,QMessageBox.No)==QMessageBox.Yes
    def install(self):
        key=self.key()
        if not key or self.job:return
        replacing=self.installed(key)
        if not self.confirm('Update / reinstall' if replacing else 'Install AppImage',
                            ('Replace the installed copy of ' if replacing else 'Download and install ')+CATALOG[key][0]+
                            '?\n\nSource: '+source_page(key)+'\nAppImages run with your user permissions. No administrator access is required.'):
            return
        try:
            target=self.d.disk.writable_folder(self.d.disk.appimages)
            if target!=self.d.disk.appimages:
                raise ValueError('The AppImages folder has been redirected.')
        except (OSError,ValueError) as error:
            self.status.setText(str(error));return
        self.job=CatalogJob(self,key,target,replacing)
        self.job.progress.connect(self.progress.setValue)
        self.job.message.connect(self.status.setText)
        self.job.finished.connect(self.finished)
        self.progress.setValue(0);self.progress.show();self.select();self.job.start()
    def finished(self):
        job,self.job=self.job,None
        self.progress.hide()
        self.status.setText(job.error or 'Installed '+CATALOG[job.key][0]+' '+job.version+' in Applications → AppImages.')
        job.deleteLater();self.d.disk_changed.emit();self.refresh()
    def source(self):
        if self.key() and not QDesktopServices.openUrl(QUrl(source_page(self.key()))):
            self.status.setText('Open this address in your browser: '+source_page(self.key()))
    def launch(self):
        if not self.job and self.installed(self.key()):
            self.d.open_document(self.path(self.key()))
    def remove(self):
        key=self.key()
        if not self.job and self.installed(key) and self.confirm('Remove AppImage','Move '+CATALOG[key][0]+' to Trash? Documents and app settings remain.'):
            self.d.trash_paths([self.path(key)]);self.refresh()
    def can_close(self):
        if self.job:
            self.status.setText('Wait for the current AppImage operation to finish.')
            return False
        return True
