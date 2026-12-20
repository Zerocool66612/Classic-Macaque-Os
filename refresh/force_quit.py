"""User-session process picker; never signals by name, group, or as root."""
import os
import signal
import sys
from dataclasses import dataclass
from pathlib import Path

PROTECTED = {
    'systemd', 'init', 'labwc', 'xwayland', 'xorg', 'greetd', 'gtklock',
    'swaylock', 'swayidle', 'lxpolkit', 'polkitd', 'polkit-gnome-authentication-agent-1',
    'dbus-daemon', 'dbus-broker', 'dbus-broker-launch', 'pipewire', 'pipewire-pulse',
    'wireplumber', 'rtkit-daemon', 'blueman-applet', 'xdg-desktop-portal',
    'xdg-desktop-portal-wlr', 'xdg-desktop-portal-gtk', 'macaque-session',
    'macaque-lock', 'macaque-login', 'macaque-action', 'macaque-dock',
    'classic-control-strip', 'desktop.py', 'wayland_session.py',
    'force_quit.py', 'wayland_power.py', 'volume_restore.py', 'macaque-desktop',
    'macaque-portraits.py', 'macaque-boot-theme', 'macaque-recovery', 'macaque-updater',
    'wineserver', 'wineserver64', 'services.exe', 'explorer.exe',
    'winedevice.exe', 'plugplay.exe', 'rpcss.exe'
}

@dataclass(frozen=True)
class App:
    pid: int
    started: int
    name: str
    executable: str

def basename(value):
    return value.replace('\\', '/').rsplit('/', 1)[-1]

def proc_stat(path):
    fields = (path / 'stat').read_text().rsplit(')', 1)[1].split()
    return fields[0], int(fields[1]), int(fields[19])

def ancestors(root=Path('/proc')):
    found = set()
    pid = os.getpid()
    while pid > 0 and pid not in found:
        found.add(pid)
        try:
            _, pid, _ = proc_stat(root / str(pid))
        except (OSError, ValueError, IndexError):
            break
    return found

def inspect(pid, *, root=Path('/proc'), env=None, uid=None, excluded=None):
    if env is None:
        env = os.environ
    if uid is None:
        uid = os.getuid()
    if excluded is None:
        excluded = ancestors(root)
    if uid == 0 or pid <= 1 or pid in excluded:
        return None
    p = root / str(pid)
    try:
        # Check real, effective and saved UIDs, including privileged helpers.
        status = (p / 'status').read_text()
        ids = next(x.split()[1:] for x in status.splitlines() if x.startswith('Uid:'))
        if len(ids) != 4 or any(int(x) != uid for x in ids):
            return None
        state, _, started = proc_stat(p)
        if state in ('Z', 'X', 'x'):
            return None
        exe = os.readlink(p / 'exe')
        args = [os.fsdecode(x) for x in (p / 'cmdline').read_bytes().split(b'\0') if x]
        comm = (p / 'comm').read_text().strip()
        if not args:
            return None
        names = {basename(x).lower() for x in (exe, comm, *args[:2])}
        if names & PROTECTED or any(n.startswith(('xdg-desktop-portal', 'polkit-', 'macaque-login', 'macaque-lock')) for n in names):
            return None
        if any('/opt/macaque-classic/' in x or '/usr/local/libexec/macaque-' in x for x in (exe, *args)):
            return None
        proc_env = dict(x.split(b'=', 1) for x in (p / 'environ').read_bytes().split(b'\0') if b'=' in x)
        def matches(key):
            return bool(env.get(key)) and proc_env.get(key.encode()) == os.fsencode(env[key])
        if not (matches('DISPLAY') or (matches('WAYLAND_DISPLAY') and matches('XDG_RUNTIME_DIR'))):
            return None
        # Prefer the Windows executable name or script versus its interpreter.
        name = basename(args[0])
        if len(args) > 1 and basename(args[0]).startswith(('python', 'bash', 'sh', 'wine')) and not args[1].startswith('-'):
            name = basename(args[1])
        name = ''.join(c for c in name if c.isprintable())[:160] or comm
        if proc_stat(p)[2] != started:
            return None
        return App(pid, started, name, exe)
    except (OSError, ValueError, IndexError, StopIteration):
        return None

def applications():
    root = Path('/proc')
    excluded = ancestors(root)
    apps = [inspect(int(p.name), excluded=excluded) for p in root.iterdir() if p.name.isdecimal()]
    return sorted((a for a in apps if a), key=lambda a: (a.name.casefold(), a.pid))

def stop(app, force=False):
    # Opening the pidfd first makes a PID-reuse race harmless; recheck identity
    # AND protections before sending a signal to that exact process.
    fd = os.pidfd_open(app.pid)
    try:
        if inspect(app.pid) != app:
            raise RuntimeError('The process has exited or changed. Refresh and select it again.')
        signal.pidfd_send_signal(fd, signal.SIGKILL if force else signal.SIGTERM)
    finally:
        os.close(fd)

def main():
    from PySide6.QtCore import Qt, QTimer
    from PySide6.QtWidgets import (QApplication, QDialog, QVBoxLayout, QHBoxLayout,
        QLabel, QLineEdit, QTreeWidget, QTreeWidgetItem, QPushButton, QMessageBox,
        QHeaderView)
    from theme import stylesheet
    app = QApplication(sys.argv[:1])
    app.setApplicationName('Macaque Force Quit')
    app.setDesktopFileName('org.macaque.ForceQuit')
    mode = 'classic'
    try:
        mode = (Path(os.environ.get('XDG_CONFIG_HOME', Path.home()/'.config')) /
                'macaque/appearance-mode').read_text().strip()
    except OSError:
        pass
    if len(sys.argv) == 2 and sys.argv[1] in ('classic', 'light', 'dark'):
        mode = sys.argv[1]
    app.setStyleSheet(stylesheet(mode))
    dialog = QDialog()
    dialog.setWindowTitle('Force Quit Applications')
    dialog.resize(690, 470)
    layout = QVBoxLayout(dialog)
    intro = QLabel('Select an unresponsive application. Try Quit first, or Force Quit if it will not respond. Unsaved work may be lost.')
    intro.setWordWrap(True)
    layout.addWidget(intro)
    search = QLineEdit()
    search.setPlaceholderText('Find an application or PID…')
    layout.addWidget(search)
    listing = QTreeWidget()
    listing.setHeaderLabels(['Application / process', 'PID', 'Executable'])
    listing.setRootIsDecorated(False)
    listing.header().setSectionResizeMode(0, QHeaderView.Stretch)
    listing.header().setSectionResizeMode(1, QHeaderView.ResizeToContents)
    listing.header().setSectionResizeMode(2, QHeaderView.Stretch)
    layout.addWidget(listing)
    status = QLabel()
    status.setWordWrap(True)
    layout.addWidget(status)
    row = QHBoxLayout()
    refresh = QPushButton('Refresh')
    quit_button = QPushButton('Quit')
    force = QPushButton('Force Quit…')
    close = QPushButton('Close')
    for button in (refresh, quit_button, force, close):
        row.addWidget(button)
    layout.addLayout(row)
    entries = []
    def selected():
        item = listing.currentItem()
        return item.data(0, Qt.UserRole) if item is not None else None
    def buttons():
        allowed = selected() is not None
        quit_button.setEnabled(allowed)
        force.setEnabled(allowed)
    def populate():
        previous = selected()
        listing.clear()
        query = search.text().strip().casefold()
        for entry in entries:
            if query and query not in f'{entry.name} {entry.pid} {entry.executable}'.casefold():
                continue
            item = QTreeWidgetItem([entry.name, str(entry.pid), entry.executable])
            item.setData(0, Qt.UserRole, entry)
            listing.addTopLevelItem(item)
            if entry == previous:
                listing.setCurrentItem(item)
        buttons()
    def reload():
        nonlocal entries
        entries = applications()
        populate()
        status.setText(f'{len(entries)} session processes. System services and desktop components are excluded.')
    def request(force_now):
        entry = selected()
        if entry is None:
            return
        action = 'Force Quit' if force_now else 'Quit'
        confirm = QMessageBox(QMessageBox.Question, action,
            f'{action} {entry.name} (PID {entry.pid})?\nUnsaved work may be lost.',
            QMessageBox.Yes | QMessageBox.No, dialog)
        confirm.setTextFormat(Qt.PlainText)
        confirm.setDefaultButton(QMessageBox.No)
        result = confirm.exec()
        if result != QMessageBox.Yes:
            return
        try:
            stop(entry, force_now)
        except (OSError, RuntimeError) as ex:
            QMessageBox.warning(dialog, action, str(ex))
        reload()
        QTimer.singleShot(700, reload)
    listing.currentItemChanged.connect(lambda *_: buttons())
    search.textChanged.connect(lambda *_: populate())
    refresh.clicked.connect(reload)
    quit_button.clicked.connect(lambda: request(False))
    force.clicked.connect(lambda: request(True))
    close.clicked.connect(dialog.reject)
    reload()
    dialog.exec()
    return 0

if __name__ == '__main__':
    sys.exit(main())
