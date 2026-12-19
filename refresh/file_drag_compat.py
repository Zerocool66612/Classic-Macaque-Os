"""Standard local file drags; asynchronous destinations never promise a move."""
import json
from pathlib import Path

MIME = 'application/x-macaque-files'


def paths_from(mime):
    # Standard file URLs come first. Never interpret web URLs or arbitrary text
    # as local paths, and never silently import only part of a mixed selection.
    try:
        if mime.hasUrls():
            urls = mime.urls()
            if not urls or any(not u.isLocalFile() or u.host().lower() not in ('', 'localhost') for u in urls):
                return []
            values = [u.toLocalFile() for u in urls]
        elif mime.hasFormat(MIME):
            values = json.loads(bytes(mime.data(MIME)))
        else:
            return []
        if not isinstance(values, list) or not all(isinstance(p, str) and p.startswith('/') and '\0' not in p for p in values):
            return []
        return list(dict.fromkeys(Path(p) for p in values))
    except (ValueError, TypeError, UnicodeError):
        return []


def internal_drag(event):
    mime = event.mimeData()
    # Preserve private-format compatibility with older Macaque drag producers.
    return mime.hasFormat(MIME) and (not mime.hasUrls() or event.source() is not None)


def accept_drop(event):
    from PySide6.QtCore import Qt
    # Copy is acknowledged for URI drags. The Macaque transfer queue, not the
    # source application, owns any requested internal move.
    if event.possibleActions() & Qt.CopyAction:
        event.setDropAction(Qt.CopyAction)
        event.accept()
        return True
    if internal_drag(event):
        event.acceptProposedAction()
        return True
    event.ignore()
    return False


def copy_drop(event, disk, paths, target):
    from PySide6.QtCore import Qt
    if not internal_drag(event) or event.modifiers() & Qt.ControlModifier:
        return True
    # Normal Home folders allow copy import/export, not delete or move.
    try:
        disk.writable_folder(target)
        for path in paths:
            disk.editable_file(path)
    except (OSError, ValueError):
        return True
    return False


def transfer_drop(event, desktop, paths, target):
    if not accept_drop(event):
        return False
    if not desktop.transfer_paths(paths, target, copy_drop(event, desktop.disk, paths, target)):
        event.ignore()
        return False
    return True


def visible_home_path(disk, path):
    """An explicitly selected user-visible Home path, outside app internals."""
    original = Path(path)
    home = Path.home().resolve()
    resolved = original.resolve()
    for candidate in (original.absolute(), resolved):
        if not candidate.is_relative_to(home):
            raise ValueError('Choose a file in your Home folder or a mounted Macaque drive.')
        if any(part.startswith('.') for part in candidate.relative_to(home).parts):
            raise ValueError('Hidden system and application data are protected.')
    if resolved.is_relative_to(disk.base) or disk.is_system_path(original):
        raise ValueError('This system item is protected.')
    return resolved


def copy_source(disk, path):
    original = Path(path)
    try:
        result = disk.editable_file(original)
    except (OSError, ValueError):
        result = visible_home_path(disk, original)
        if result == Path.home().resolve():
            raise ValueError('Select individual files or folders, not your entire Home directory.')
    if original.is_symlink() or not (result.is_file() or result.is_dir()) or not result.exists():
        raise ValueError('Choose an existing regular file or folder.')
    return result


def transfer_folder(disk, path):
    import os
    try:
        result = disk.writable_folder(path)
    except (OSError, ValueError):
        result = visible_home_path(disk, path)
    if not result.is_dir() or not os.access(result, os.W_OK | os.X_OK):
        raise ValueError('Choose a writable destination folder.')
    return result


def can_drop(disk, path):
    try:
        transfer_folder(disk, path)
        return True
    except (ValueError, OSError):
        return False
