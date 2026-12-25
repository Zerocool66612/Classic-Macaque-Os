"""Use the same internal drag gesture and tiles as the AppImage installer."""
from PySide6.QtCore import QSize, Qt, QTimer, QSettings
from PySide6.QtWidgets import QCheckBox, QHBoxLayout, QLabel, QMenu, QPushButton, QVBoxLayout, QWidget
from appimage_install import ImageTile, ApplicationsTile
from visuals import icon
import os
from pathlib import Path
import subprocess
import deb_installer as backend

def installer_settings():
    config = Path(os.environ.get('XDG_CONFIG_HOME') or Path.home()/'.config')
    return QSettings(str(config/'macaque'/'package-installer.ini'), QSettings.IniFormat)

def show_installer(desktop, info):
    for window in desktop.area.subWindowList():
        if isinstance(window.content, DebPackageInstaller) and window.content.info['path'] == info['path']:
            desktop.activate_window(window)
            return window
    panel = DebPackageInstaller(desktop, info)
    window = desktop.window('Install Debian Package', panel, (540, 390))
    panel.host_window = window
    return window

class DebPackageInstaller(QWidget):
    app_name = 'Debian Package Installer'

    def __init__(self, desktop, info):
        super().__init__()
        self.desktop = desktop
        self.info = info
        self.panel = None
        self.completed = False
        self.host_window = None
        self.install_window = None
        self.completion_clean = False
        self.launchers = {}
        self.settings = installer_settings()
        self.auto_close_timer = QTimer(self)
        self.auto_close_timer.setSingleShot(True)
        self.auto_close_timer.timeout.connect(self.close_installer)
        self.timer = QTimer(self)
        self.timer.setInterval(400)
        self.timer.timeout.connect(self.check_install)
        layout = QVBoxLayout(self)
        label = QLabel('Drag the package onto Applications to install it.')
        label.setWordWrap(True)
        layout.addWidget(label)
        details = QLabel(info['package']+'  ·  '+info['version']+'  ·  '+info['architecture'])
        details.setTextFormat(Qt.PlainText)
        details.setWordWrap(True)
        layout.addWidget(details)
        row = QHBoxLayout()
        self.image = ImageTile(self)
        self.folder = ApplicationsTile(self)
        self.folder.setAcceptDrops(True)
        self.folder.install_requested.connect(self.install)
        self.folder.clicked.connect(self.show_apps)
        self.image.setToolTip(str(info['path']))
        for tile, title, kind in ((self.image, self.image.fontMetrics().elidedText(info['package'],Qt.ElideMiddle,170),'apps'),
                                  (self.folder,'Applications','folder')):
            tile.setText(title)
            tile.setToolButtonStyle(Qt.ToolButtonTextUnderIcon)
            tile.setIcon(icon(kind))
            tile.setIconSize(QSize(52,52))
            tile.setMinimumSize(175,90)
        row.addWidget(self.image,1)
        row.addWidget(QLabel('→'))
        row.addWidget(self.folder,1)
        layout.addLayout(row)
        self.success = QLabel('✓  Installation successful')
        self.success.setStyleSheet('QLabel { color: #2d9e55; font-weight: bold; }')
        self.success.hide()
        layout.addWidget(self.success)
        self.status=QLabel('Administrator authentication and APT handle the installation and dependencies.')
        self.status.setTextFormat(Qt.PlainText)
        self.status.setWordWrap(True)
        layout.addWidget(self.status)
        self.auto_close = QCheckBox('Automatically close after successful installation')
        self.auto_close.setChecked(self.settings.value('autoClose', False, type=bool))
        self.auto_close.toggled.connect(self.save_auto_close)
        layout.addWidget(self.auto_close)
        actions=QHBoxLayout()
        actions.addStretch()
        self.install_button=QPushButton('Install')
        self.install_button.clicked.connect(self.install)
        actions.addWidget(self.install_button)
        self.open_button=QPushButton('Open App')
        self.open_button.clicked.connect(self.open_app)
        self.open_button.hide()
        actions.addWidget(self.open_button)
        self.close_button=QPushButton('Close')
        self.close_button.clicked.connect(self.close_installer)
        actions.addWidget(self.close_button)
        layout.addLayout(actions)

    def save_auto_close(self, checked):
        self.settings.setValue('autoClose', checked)
        self.settings.sync()
        if not checked:
            self.auto_close_timer.stop()
        elif self.completed and self.completion_clean:
            self.auto_close_timer.start(1500)

    def close_installer(self):
        if not self.can_close():
            return
        self.auto_close_timer.stop()
        if self.completion_clean and self.install_window is not None:
            window, self.install_window = self.install_window, None
            try:
                window.close()
            except RuntimeError:
                pass
        if self.host_window is not None:
            self.host_window.close()
        else:
            self.close()

    def open_app(self):
        # Refresh ownership at click time. Never execute an arbitrary package file.
        try:
            if not self.completed or not backend.installed_package(self.info):
                raise ValueError('The installed package is no longer available.')
            from linux_apps import launch
            items = backend.owned_launchers(self.info)
            if not items:
                raise ValueError('No launchable application was found.')
            self.auto_close_timer.stop()
            if len(items) == 1:
                launch(self.desktop, next(iter(items)))
                return
            menu = QMenu(self)
            for key,item in items.items():
                menu.addAction(item['name'], lambda checked=False,k=key: launch(self.desktop,k))
            menu.exec(self.open_button.mapToGlobal(self.open_button.rect().bottomLeft()))
            menu.deleteLater()
        except (OSError,ValueError,subprocess.SubprocessError) as exc:
            self.status.setText(str(exc))

    def show_apps(self):
        self.desktop.open_finder(self.desktop.disk.root/'Applications')

    def enable_install(self, value):
        self.image.setEnabled(value)
        self.install_button.setEnabled(value)
        self.close_button.setEnabled(value)
        self.auto_close.setEnabled(value)

    def install(self):
        if self.panel is not None or self.completed:
            return
        self.enable_install(False)
        try:
            current=backend.inspect_package(self.info['path'])
            if current != self.info:
                raise ValueError('The package changed. Close and reopen it.')
            window=backend.begin_install(self.desktop,self.info['path'])
            if window is None:
                if self.info['package']=='macaque-classic':
                    self.status.setText('Continue in Software Update for desktop updates and rollback.')
                self.enable_install(True)
                return
            self.install_window=window
            self.panel=window.content
            self.status.setText('Installation in progress. Follow the prompts in the installation window.')
            self.timer.start()
        except (OSError,ValueError,subprocess.SubprocessError) as exc:
            self.status.setText(str(exc))
            self.enable_install(True)

    def check_install(self):
        process=getattr(self.panel,'process',None)
        code=process.poll() if process is not None else -1
        if code is None:return
        self.timer.stop()
        self.panel=None
        try:
            if code != 0 or not backend.installed_package(self.info):
                self.status.setText('Installation did not complete. Review the installation window, then try again.')
                self.enable_install(True)
                return
            self.completed=True
            self.success.show()
            self.install_button.hide()
            self.close_button.setEnabled(True)
            self.auto_close.setEnabled(True)
            warnings=[]
            try:
                count=backend.register_shortcuts(self.desktop,self.info)
            except (OSError,ValueError,subprocess.SubprocessError) as exc:
                count=0
                warnings.append('Applications shortcut creation failed: '+str(exc))
            try:
                self.launchers=backend.owned_launchers(self.info)
            except (OSError,ValueError,subprocess.SubprocessError) as exc:
                warnings.append('Application launcher lookup failed: '+str(exc))
            self.open_button.setVisible(bool(self.launchers))
            if warnings:
                self.status.setText('Installed, but '+'. '.join(warnings))
            elif self.launchers:
                self.status.setText('Ready to open. '+('Find the app in Applications.' if count else 'Find the app in All Apps.'))
            else:
                self.status.setText('This package has no launchable application. See its documentation.')
            self.completion_clean=not warnings
            self.desktop.disk_changed.emit()
            if self.completion_clean and self.auto_close.isChecked():
                self.auto_close_timer.start(1500)
        except (OSError,ValueError,subprocess.SubprocessError) as exc:
            self.status.setText(str(exc))
            self.enable_install(True)

    def can_close(self):
        if self.panel is not None:
            self.status.setText('Wait for installation to finish before closing.')
            return False
        return True
