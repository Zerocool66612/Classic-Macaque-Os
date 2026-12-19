"""Downloads links and explicit moves within the user's ordinary Downloads."""
import os
from pathlib import Path

def home_download_roots(disk):
    from file_drag_compat import visible_home_path
    home=Path.home().resolve()
    candidates=[home/'Downloads',home/'downloads']
    alias=disk.root/'Downloads'
    if alias.is_symlink():candidates.append(alias.resolve())
    roots=[]
    for path in candidates:
        try:
            # Do not grant move access to Home itself or to a symlink escaping
            # the user's visible folders.
            p=visible_home_path(disk,path.resolve())
            if p!=home and p.is_dir() and p not in roots:roots.append(p)
        except (OSError,ValueError,RuntimeError):
            continue
    return roots


def normalize_download_alias(disk,path):
    path=Path(path)
    alias=disk.root/'Downloads'
    if not alias.is_symlink() or not path.absolute().is_relative_to(alias):
        return path
    resolved=path.resolve()
    root=alias.resolve()
    if root in home_download_roots(disk) and resolved.is_relative_to(root):
        return resolved
    return path


def in_downloads(disk,path,include_root=False):
    p=Path(path).resolve()
    return any(p.is_relative_to(root) and (include_root or p!=root)
               for root in home_download_roots(disk))


def move_source(disk,path):
    original=Path(path)
    if original.is_symlink():raise ValueError('Choose a regular file or folder to move.')
    path=normalize_download_alias(disk,original)
    try:
        result=disk.editable_file(path)
    except (OSError,ValueError):
        from file_drag_compat import copy_source
        p=copy_source(disk,path)
        if not in_downloads(disk,p) or not os.access(p.parent,os.W_OK|os.X_OK):
            raise ValueError('This source is not available for moving.')
        result=p
    if not result.exists() or not (result.is_file() or result.is_dir()):
        raise ValueError("Choose an existing regular file or folder.")
    return result


def move_folder(disk,path):
    path=normalize_download_alias(disk,path)
    try:
        result=disk.writable_folder(path)
        if not result.is_dir():raise ValueError('Choose a destination folder.')
        return result
    except (OSError,ValueError):
        from file_drag_compat import transfer_folder
        result=transfer_folder(disk,path)
        if not in_downloads(disk,result,True):raise ValueError('This destination supports copying only.')
        return result


def can_copy_paths(disk,paths,cut=False):
    from file_drag_compat import copy_source
    try:
        for p in paths:(move_source if cut else copy_source)(disk,p)
        return bool(paths)
    except (OSError,ValueError,RuntimeError):
        return False
