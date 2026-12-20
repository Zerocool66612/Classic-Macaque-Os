import sys
from pathlib import Path

def launch(desktop):
    from PySide6.QtCore import QProcess
    from PySide6.QtWidgets import QMessageBox
    started, _ = QProcess.startDetached(sys.executable,
        [str(Path(__file__).with_name('force_quit.py')), desktop.state.get('mode', 'classic')])
    if not started:
        QMessageBox.warning(desktop, 'Force Quit Applications', 'Could not start Force Quit.')
