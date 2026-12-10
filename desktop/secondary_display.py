"""Secondary Wayland surfaces; keep one shared desktop state."""
from PySide6.QtCore import Qt, QTimer, QSize
from PySide6.QtGui import QGuiApplication, QPalette, QBrush
from PySide6.QtWidgets import QWidget, QVBoxLayout, QToolButton, QLabel, QMenu

class SecondaryIcon(QToolButton):
    def mouseDoubleClickEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.open_callback()
            event.accept()
        else:
            super().mouseDoubleClickEvent(event)

class SecondaryDisplays:
    def __init__(self, desktop):
        self.desktop = desktop
        self.surfaces = {}
        self.detached = []
        app = QGuiApplication.instance()
        app.screenAdded.connect(self.schedule)
        app.screenRemoved.connect(self.schedule)
        app.primaryScreenChanged.connect(self.schedule)
        self.schedule()
        self.sync_timer = QTimer(desktop)
        self.sync_timer.timeout.connect(self.sync_surfaces)
        self.sync_timer.start(1000)

    def schedule(self, *_):
        QTimer.singleShot(250, self.refresh)

    def refresh(self):
        app = QGuiApplication.instance()
        handle = self.desktop.windowHandle()
        primary = handle.screen() if handle else app.primaryScreen()
        wanted = {s.name(): s for s in app.screens() if s != primary}
        for name in list(self.surfaces):
            if name not in wanted:
                self.surfaces.pop(name).close()
        for name, screen in wanted.items():
            if name in self.surfaces:
                continue
            panel = QWidget(None, Qt.Window | Qt.FramelessWindowHint)
            panel.setWindowTitle("Macaque Secondary Desktop")
            panel.setAttribute(Qt.WA_DeleteOnClose)
            panel.setAutoFillBackground(True)
            palette = panel.palette()
            palette.setBrush(QPalette.Window, self.desktop.area.background())
            panel.setPalette(palette)
            panel.icon_signature = None
            panel.icons = []
            panel.winId()
            panel.windowHandle().setScreen(screen)
            panel.showFullScreen()
            self.surfaces[name] = panel
        self.sync_surfaces()

    def sync_surfaces(self):
        sources = self.desktop.icons + self.desktop.desktop_extras
        signature = tuple((b.text(), b.icon().cacheKey(), b.property("iconKey")) for b in sources)
        for panel in self.surfaces.values():
            palette = panel.palette()
            palette.setBrush(QPalette.Window, self.desktop.area.background())
            panel.setPalette(palette)
            if panel.icon_signature == signature:
                continue
            panel.icon_signature = signature
            for button in panel.icons:
                button.hide()
                button.deleteLater()
            panel.icons = []
            for i, source in enumerate(sources):
                button = SecondaryIcon(panel)
                button.setCheckable(True)
                button.clicked.connect(lambda checked=False,b=button,p=panel: self.select_icon(b,p))
                button.setText(source.text())
                button.setIcon(source.icon())
                button.setIconSize(QSize(48,48))
                button.setToolButtonStyle(Qt.ToolButtonTextUnderIcon)
                button.setFixedSize(128,86)
                button.setStyleSheet(source.styleSheet())
                callback = source.property("desktopCallback")
                if callable(callback):
                    button.open_callback = lambda fn=callback, p=panel: self.open_on(fn,p.windowHandle().screen())
                else:
                    button.open_callback = lambda: None
                rows = max(1,(panel.height()-24)//90)
                button.move(max(0,panel.width()-140-(i//rows)*132),16+(i%rows)*90)
                button.show()
                panel.icons.append(button)

    def select_icon(self, button, panel):
        for other in panel.icons:
            other.setChecked(other is button)

    def open_on(self, callback, screen):
        window = callback()
        if window is None:
            window = self.desktop.area.activeSubWindow()
        if window is None or not hasattr(window, "content"):
            return
        if self.desktop.area.native:
            window.raise_()
            window.activateWindow()
            return
        self.transfer(window, screen)

    def transfer(self, window, screen):
        if self.desktop.area.native:
            return
        if window is None or screen is None or window not in self.desktop.area.subWindowList():
            return
        if window.property('desktop_tabbed'):
            self.desktop.desktop_tabs.detach(window,keep_geometry=True)
        if window.isMaximized():window.showNormal()
        # Keep the MDI wrapper alive, including its close/save logic.
        self.desktop.area.removeSubWindow(window)
        window.setParent(None)
        window.setWindowFlags(Qt.Window | Qt.FramelessWindowHint)
        window.winId()
        window.windowHandle().setScreen(screen)
        window.show()
        self.detached.append(window)
        window.destroyed.connect(lambda *_: self.prune())

    def prune(self):
        from shiboken6 import isValid
        self.detached[:] = [w for w in self.detached if isValid(w)]

    def move_active(self):
        app = QGuiApplication.instance()
        primary = self.desktop.windowHandle().screen()
        target = next((s for s in app.screens() if s != primary), None)
        if target is not None:
            self.open_on(self.desktop.area.activeSubWindow, target)
