"""Open local Debian packages explicitly, without treating them as documents."""
import os
import re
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
            return window
    panel = Terminal(desktop, command=install_command(info['path']))
    panel._deb_install = True
    window = desktop.window('Install Package · '+info['package'], panel, (840, 520))
    panel.view.setFocus()
    return window

def open_package(desktop, path):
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
