"""Secondary Wayland surfaces; keep one shared desktop state."""
from PySide6.QtCore import Qt, QTimer, QSize
from PySide6.QtGui import QGuiApplication, QPalette, QBrush
from PySide6.QtWidgets import QWidget, QVBoxLayout, QToolButton, QLabel, QMenu

from mouse_tools import DesktopIcon

class SecondaryIcon(DesktopIcon):
    def mouseDoubleClickEvent(self, event):
        if event.button() == Qt.LeftButton:
            if not self.d.state.get('single_click',False):
                self.property('desktopCallback')()
            else:
                self.setProperty('suppressSingle',True)
            event.accept()
        else:
            super().mouseDoubleClickEvent(event)

    def mouseReleaseEvent(self,event):
        moved=self.moved
        key=self.property('iconKey')
        positions=self.d.state.setdefault('icon_positions',{})
        old=positions.get(key)
        super().mouseReleaseEvent(event)
        if moved:
            self.d.state.setdefault('secondary_icon_positions',{}).setdefault(self.parentWidget().windowHandle().screen().name(),{})[key]=[self.x(),self.y()]
            if old is None:positions.pop(key,None)
            else:positions[key]=old
            self.d.persist()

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
                button = SecondaryIcon(self.desktop,panel)
                for key in ('iconKey','filePath','dropTarget'):
                    button.setProperty(key,source.property(key))
                button.setText(source.text())
                button.setIcon(source.icon())
                button.setIconSize(QSize(48,48))
                button.setToolButtonStyle(Qt.ToolButtonTextUnderIcon)
                button.setFixedSize(128,86)
                button.setStyleSheet(source.styleSheet())
                callback = source.property("desktopCallback")
                if callable(callback):
                    button.setProperty('desktopCallback',lambda fn=callback,p=panel: self.open_on(fn,p.windowHandle().screen()))
                else:
                    button.setProperty('desktopCallback',lambda: None)
                rows = max(1,(panel.height()-24)//90)
                button.move(max(0,panel.width()-140-(i//rows)*132),16+(i%rows)*90)
                pos=self.desktop.state.get('secondary_icon_positions',{}).get(panel.windowHandle().screen().name(),{}).get(button.property('iconKey'))
                if pos:button.move(max(0,min(panel.width()-button.width(),pos[0])),max(0,min(panel.height()-button.height(),pos[1])))
                button.setContextMenuPolicy(Qt.CustomContextMenu)
                button.customContextMenuRequested.connect(lambda pos,b=button: self.icon_menu(b,pos))
                button.show()
                panel.icons.append(button)

    def icon_menu(self,button,pos):
        from pathlib import Path
        path=button.property('filePath')
        if path:
            self.desktop.file_context_menu([Path(path)],self.desktop.disk.root/'Desktop').exec(button.mapToGlobal(pos))
        else:
            menu=QMenu(button)
            menu.addAction('Open',button.property('desktopCallback'))
            menu.exec(button.mapToGlobal(pos))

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
