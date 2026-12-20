"""Use the same internal drag gesture and tiles as the AppImage installer."""
from PySide6.QtCore import QSize, Qt, QTimer
from PySide6.QtWidgets import QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget
from appimage_install import ImageTile, ApplicationsTile
from visuals import icon
import subprocess
import deb_installer as backend

def show_installer(desktop, info):
    for window in desktop.area.subWindowList():
        if isinstance(window.content, DebPackageInstaller) and window.content.info['path'] == info['path']:
            desktop.activate_window(window)
            return window
    return desktop.window('Install Debian Package', DebPackageInstaller(desktop, info), (490, 330))

class DebPackageInstaller(QWidget):
    app_name = 'Debian Package Installer'

    def __init__(self, desktop, info):
        super().__init__()
        self.desktop = desktop
        self.info = info
        self.panel = None
        self.completed = False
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
        self.status=QLabel('Administrator authentication and APT handle the installation and dependencies.')
        self.status.setTextFormat(Qt.PlainText)
        self.status.setWordWrap(True)
        layout.addWidget(self.status)
        actions=QHBoxLayout()
        actions.addStretch()
        self.install_button=QPushButton('Install')
        self.install_button.clicked.connect(self.install)
        actions.addWidget(self.install_button)
        layout.addLayout(actions)

    def show_apps(self):
        self.desktop.open_finder(self.desktop.disk.root/'Applications')

    def enable_install(self, value):
        self.image.setEnabled(value)
        self.install_button.setEnabled(value)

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
            try:
                count=backend.register_shortcuts(self.desktop,self.info)
                self.status.setText('Installed. '+('Open Applications to launch the app.' if count else 'No application launcher was included; see All Apps or the package documentation.'))
            except (OSError,ValueError,subprocess.SubprocessError) as exc:
                self.status.setText('Installed, but Applications shortcut creation failed: '+str(exc))
            self.desktop.disk_changed.emit()
            self.install_button.setText('Installed')
        except (OSError,ValueError,subprocess.SubprocessError) as exc:
            self.status.setText(str(exc))
            self.enable_install(True)

    def can_close(self):
        if self.panel is not None:
            self.status.setText('Wait for installation to finish before closing.')
            return False
        return True
