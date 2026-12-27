"""Persistent fixed data-volume icons; removable media retain their own controls."""
import json
import os
import subprocess
from pathlib import Path

FILESYSTEMS = {'ext4','ext3','ext2','btrfs','xfs','ntfs','exfat','vfat'}


def volume_identity(uuid, device):
    if uuid and device:
        return (str(uuid), os.path.realpath(device))
    return None


def fixed_icon_volumes(data):
    """Exclude removable parents and deduplicate identical block-device nodes."""
    seen = set()
    result = []

    def visit(items, removable=False):
        for item in items:
            external = removable or item.get('tran') == 'usb' or bool(item.get('rm'))
            if external:
                # The removable monitor provides the icon and safe eject menu.
                continue
            identity = volume_identity(item.get('uuid'), item.get('name'))
            mounts = item.get('mountpoints') or []
            if (identity and item.get('fstype') in FILESYSTEMS
                    and not any(m and (m == '/' or m.startswith('/boot')) for m in mounts)
                    and identity not in seen):
                seen.add(identity)
                result.append(item)
            visit(item.get('children') or [], external)

    visit(data.get('blockdevices') or [])
    return result


def volumes():
    try:
        data = json.loads(subprocess.check_output(
            ['lsblk','-J','-p','-o','NAME,TYPE,TRAN,RM,FSTYPE,LABEL,UUID,MOUNTPOINTS'],
            timeout=3))
        return fixed_icon_volumes(data)
    except (OSError, ValueError, subprocess.SubprocessError):
        return []


def mounted_identities(disks):
    """Match the monitor's mount records to persistent icon device identities."""
    return {mount: volume_identity(volume.get('uuid'), volume.get('device'))
            for disk in disks for volume in disk['volumes']
            for mount in volume.get('mounts', []) if mount}


def already_represented(desktop, mount):
    persistent = getattr(desktop, '_persistent_volume_ids', set())
    identities = getattr(getattr(desktop, 'removable', None), 'fixed_volume_identities', {})
    identity = identities.get(mount)
    return identity is not None and identity in persistent


def open_volume(d, uuid, device):
    from PySide6.QtCore import QProcess
    from PySide6.QtWidgets import QMessageBox
    identity = volume_identity(uuid, device)

    def current():
        return next((v for v in volumes() if volume_identity(v['uuid'], v['name']) == identity), None)

    v = current()
    if not v:
        return
    mounts = [m for m in (v.get('mountpoints') or []) if m]
    if mounts:
        d.open_finder(Path(mounts[0]))
        return
    proc = QProcess(d)

    def done(code, status):
        item = current()
        mounts = [m for m in ((item or {}).get('mountpoints') or []) if m]
        if mounts:
            d.open_finder(Path(mounts[0]))
            monitor = getattr(d, 'removable', None)
            if monitor:
                monitor.refresh_fixed()
        else:
            QMessageBox.warning(d, 'Mount volume',
                bytes(proc.readAllStandardError()).decode(errors='replace') or 'Unable to mount volume.')
        proc.deleteLater()

    proc.finished.connect(done)
    proc.start('/usr/bin/udisksctl', ['mount', '-b', v['name']])


def volume_entries(d):
    items = volumes()
    d._persistent_volume_ids = {volume_identity(v['uuid'], v['name']) for v in items}
    # Keep the existing familiar icon label and position. Disambiguate identical
    # labels only when needed; never use the label to identify a partition.
    entries = []
    labels = set()
    for v in items:
        label = v.get('label') or v['uuid']
        title = label
        index = 2
        while title in labels:
            title = f'{label} ({index})'
            index += 1
        labels.add(title)
        entries.append((title, 'disk',
            lambda uuid=v['uuid'], device=v['name']: open_volume(d, uuid, device)))
    return entries
