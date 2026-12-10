"""Secondary Wayland surfaces; keep one shared desktop state."""
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QGuiApplication, QPalette, QBrush
from PySide6.QtWidgets import QWidget, QVBoxLayout, QPushButton, QLabel, QMenu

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
            panel = QWidget(None, Qt.Window | Qt.FramelessWindowHint | Qt.WindowStaysOnBottomHint)
            panel.setWindowTitle("Macaque Secondary Desktop")
            panel.setAttribute(Qt.WA_DeleteOnClose)
            panel.setAutoFillBackground(True)
            palette = panel.palette()
            palette.setBrush(QPalette.Window, self.desktop.area.background())
            panel.setPalette(palette)
            layout = QVBoxLayout(panel)
            layout.setAlignment(Qt.AlignTop | Qt.AlignLeft)
            for label, callback in [
                ("Macaque HD", lambda: self.desktop.open_finder(self.desktop.disk.root)),
                ("Applications", lambda: self.desktop.launch("Applications")),
                ("Terminal", self.desktop.launch_terminal)]:
                button = QPushButton(label)
                button.clicked.connect(lambda checked=False, fn=callback, s=screen: self.open_on(fn, s))
                layout.addWidget(button)
            panel.winId()
            panel.windowHandle().setScreen(screen)
            panel.showFullScreen()
            self.surfaces[name] = panel

    def open_on(self, callback, screen):
        window = callback()
        if window is None:
            window = self.desktop.area.activeSubWindow()
        if window is None or not hasattr(window, "content"):
            return
        # Keep the MDI wrapper alive, including its close/save logic.
        self.desktop.area.removeSubWindow(window)
        window.setParent(None)
        window.setWindowFlags(Qt.Window | Qt.FramelessWindowHint)
        window.winId()
        window.windowHandle().setScreen(screen)
        window.show()
        self.detached.append(window)

    def move_active(self):
        app = QGuiApplication.instance()
        primary = self.desktop.windowHandle().screen()
        target = next((s for s in app.screens() if s != primary), None)
        if target is not None:
            self.open_on(self.desktop.area.activeSubWindow, target)
