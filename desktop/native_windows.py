"""Shared application registry for native Wayland windows."""
import os
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication, QMdiArea
from shiboken6 import isValid

class DesktopArea(QMdiArea):
    def __init__(self):
        super().__init__()
        self.native = os.environ.get("MACAQUE_WAYLAND_SESSION") == "1" and os.environ.get("MACAQUE_SAFE_SESSION") != "1"
        self.windows = []
        self.active = None
        if self.native:
            QApplication.instance().focusChanged.connect(self.focus_changed)

    def addSubWindow(self, window, flags=Qt.WindowFlags()):
        if not self.native:
            return super().addSubWindow(window, flags)
        window.setParent(None)
        window.setWindowFlags(Qt.Window | Qt.FramelessWindowHint)
        self.windows.append(window)
        window.destroyed.connect(lambda *_: self.prune())
        self.active = window
        return window

    def prune(self):
        self.windows[:] = [w for w in self.windows if isValid(w)]
        if self.active not in self.windows:
            self.active = None
            self.subWindowActivated.emit(None)

    def subWindowList(self, *args):
        if not self.native:
            return super().subWindowList(*args)
        return [w for w in self.windows if isValid(w)]

    def activeSubWindow(self):
        if not self.native:
            return super().activeSubWindow()
        return self.active if self.active is not None and isValid(self.active) else None

    def setActiveSubWindow(self, window):
        if not self.native:
            return super().setActiveSubWindow(window)
        self.active = window
        if window is not None:
            window.raise_()
            window.activateWindow()
        self.subWindowActivated.emit(window)

    def focus_changed(self, old, new):
        if new is None:
            return
        window = new.window()
        if window in self.subWindowList() and window is not self.active:
            self.active = window
            self.subWindowActivated.emit(window)

    def removeSubWindow(self, window):
        if not self.native:
            return super().removeSubWindow(window)
        if window in self.windows:
            self.windows.remove(window)
        self.prune()

    def cascadeSubWindows(self):
        if not self.native:
            return super().cascadeSubWindows()
        for window in self.subWindowList():
            window.showNormal()
            window.raise_()

    def tileSubWindows(self):
        if not self.native:
            return super().tileSubWindows()
        # Wayland does not permit clients to position top-level windows.
        self.cascadeSubWindows()
