"""Open local Debian packages explicitly, without treating them as documents."""
import os
import json
import re
import stat
import subprocess
from pathlib import Path

def inspect_package(path):
    path = Path(path)
    if path.suffix.lower() != '.deb' or not path.is_file():
        raise ValueError('Choose an existing Debian package (.deb).')
    path = path.resolve(strict=True)
    # APT identifies local archives by their suffix. Refuse renamed/non-deb targets.
    if path.suffix.lower() != '.deb':
        raise ValueError('The package target must have a .deb extension.')
    try:
        result = subprocess.run(
            ['/usr/bin/dpkg-deb', '--show', '--showformat=${Package}\\n${Version}\\n${Architecture}\\n', str(path)],
            check=True, capture_output=True, text=True, timeout=20)
    except (OSError, subprocess.SubprocessError, UnicodeError) as exc:
        raise ValueError('This file is not a readable Debian package.') from exc
    fields = result.stdout.splitlines()
    if (len(fields) != 3 or not re.fullmatch(r'[a-z0-9][a-z0-9+.-]+', fields[0])
            or not re.fullmatch(r'[0-9][A-Za-z0-9.+:~\-]*', fields[1])
            or not re.fullmatch(r'[a-z0-9][a-z0-9-]*', fields[2])):
        raise ValueError('Invalid Debian package metadata.')
    return dict(path=path, package=fields[0], version=fields[1], architecture=fields[2])

def install_command(path):
    # Absolute path, separate argv, no shell, no unattended install or removals.
    return ['/usr/bin/sudo', '--', '/usr/bin/apt-get', '--no-remove', 'install', str(path)]

def installed_session():
    from maintenance import installed_target
    return os.environ.get('MACAQUE_PREVIEW_SESSION') != '1' and installed_target()

def confirm(desktop, info):
    from PySide6.QtCore import Qt
    from PySide6.QtWidgets import QMessageBox
    from classic_dialogs import decorate
    message = (
        'Package: '+info['package']+'\nVersion: '+info['version']+
        '\nArchitecture: '+info['architecture']+'\nFile: '+str(info['path'])+
        '\n\nInstall software only from sources you trust. Debian packages may run code as administrator. '
        'Administrator authentication and APT will open in an installation window.')
    box = QMessageBox(QMessageBox.Question, 'Install Debian Package', message,
                      QMessageBox.Yes | QMessageBox.No, desktop)
    box.setTextFormat(Qt.PlainText)
    box.button(QMessageBox.Yes).setText('Install…')
    box.setDefaultButton(QMessageBox.No)
    decorate(box, desktop)
    return box.exec() == QMessageBox.Yes

def start_terminal(desktop, info):
    from terminal_app import Terminal
    for window in desktop.area.subWindowList():
        panel = window.content
        if getattr(panel, '_deb_install', False) and getattr(panel, 'process', None) is not None and panel.process.poll() is None:
            desktop.activate_window(window)
            raise ValueError('An installation is already running. Finish it before installing another package.')
    panel = Terminal(desktop, command=install_command(info['path']))
    panel._deb_install = True
    window = desktop.window('Install Package · '+info['package'], panel, (840, 520))
    panel.view.setFocus()
    return window

def begin_install(desktop, path):
    # Reinspect on drop: the source might have changed since the window opened.
    try:
        info = inspect_package(path)
        if not installed_session():
            raise ValueError('Package installation requires an installed Macaque system, not the live USB or standalone preview.')
        if info['package'] == 'macaque-classic':
            # Keep version checks, checksum/snapshot, rollback and history in the updater.
            panel = desktop.launch('Software Update').content
            panel.run({'action':'inspect','path':str(info['path'])}, panel.offer_install)
            return
        if confirm(desktop, info):
            return start_terminal(desktop, info)
    except (OSError, ValueError) as exc:
        desktop.error(exc)


def open_package(desktop, path):
    try:
        info = inspect_package(path)
        if not installed_session():
            raise ValueError('Package installation requires an installed Macaque system, not the live USB or standalone preview.')
        from deb_drag_ui import show_installer
        return show_installer(desktop, info)
    except (OSError, ValueError) as exc:
        desktop.error(exc)

def installed_package(info):
    result = subprocess.run(['/usr/bin/dpkg-query','-W','-f=${Status}\n${Version}\n',info['package']],
                            capture_output=True,text=True,timeout=15)
    return result.returncode == 0 and result.stdout.splitlines() == ['install ok installed',info['version']]

def owned_launchers(info):
    """Return only discoverable launchers owned by the verified installed package."""
    from linux_apps import entries
    result = subprocess.run(['/usr/bin/dpkg-query','-L',info['package']],check=True,capture_output=True,text=True,timeout=15)
    owned = {Path(line).resolve() for line in result.stdout.splitlines()
             if line.startswith('/usr/share/applications/') and line.endswith('.desktop')}
    return {key:item for key,item in entries().items()
            if Path(item['path']).resolve() in owned}

def _existing_shortcut(directory_fd, filename, key):
    """Read only a small regular file, without following a link or blocking."""
    try:
        fd = os.open(filename, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK,
                     dir_fd=directory_fd)
        with os.fdopen(fd, 'r', encoding='utf-8') as stream:
            details = os.fstat(stream.fileno())
            return (stat.S_ISREG(details.st_mode) and details.st_size <= 4096
                    and json.loads(stream.read(4097)).get('id') == key)
    except (OSError, ValueError, AttributeError):
        return False

def register_shortcuts(desktop, info):
    """Only the installer may create package-owned launchers in Applications.

    Never make the protected folder generally writable through Finder operations.
    Open the real managed directory without following symlinks; use exclusive,
    relative file creation so pre-existing items cannot be replaced.
    """
    from linux_apps import SUFFIX
    if not installed_package(info):
        raise ValueError('The package installation could not be verified.')
    folder = Path(desktop.disk.root).resolve() / 'Applications'
    if folder.is_symlink() or not folder.is_dir():
        raise ValueError('Applications has been redirected or is unavailable.')
    items = owned_launchers(info)
    count = 0
    directory_fd = os.open(folder, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        for key, item in items.items():
            name = ''.join(c for c in item['name'] if c not in '/\\' and ord(c)>=32).strip('. ')[:100] or 'Application'
            # Respect Linux's byte-based filename limit with room for suffixes.
            name = name.encode('utf-8')[:200].decode('utf-8', errors='ignore').rstrip('. ') or 'Application'
            for index in range(100):
                filename = name + (f' ({index+1})' if index else '') + SUFFIX
                try:
                    fd = os.open(filename, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
                                 0o644, dir_fd=directory_fd)
                    with os.fdopen(fd, 'w', encoding='utf-8') as out:
                        json.dump({'id': key}, out)
                    count += 1
                    break
                except FileExistsError:
                    if _existing_shortcut(directory_fd, filename, key):
                        count += 1
                        break
        return count
    finally:
        os.close(directory_fd)
