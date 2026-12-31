"""Validate registered removable mounts against the kernel before file operations."""
import os
import re
from pathlib import Path

MEDIA_ROOTS = tuple(map(Path, ('/media', '/run/media', '/mnt')))

def registrations(disks):
    """Only mount roots from the removable monitor, never arbitrary host folders."""
    return {str(path): (volume['name'], bool(volume['readonly']), volume['identity'])
            for disk in disks for volume in disk['volumes'] for mount in volume['mounts']
            for path in (Path(mount),)
            if path.is_absolute() and path.resolve() == path
            and any(root in path.parents for root in MEDIA_ROOTS)}

def mount_table():
    """Map mountpoint to (major:minor, filesystem root, mount options, super options)."""
    def decode(value):
        return re.sub(r'\\([0-7]{3})', lambda m: chr(int(m[1], 8)), value)
    result = {}
    try:
        for line in Path('/proc/self/mountinfo').read_text().splitlines():
            before, after = line.split(' - ', 1)
            fields, tail = before.split(), after.split()
            result[Path(decode(fields[4]))] = (fields[2], decode(fields[3]),
                                              fields[5].split(','), tail[2].split(','))
    except (OSError, ValueError, IndexError):
        return {}
    return result

def claimed(registry, path):
    lexical = Path(os.path.abspath(path))
    return any(lexical.is_relative_to(Path(mount)) for mount in registry)

def mounted_volume(registry, path, table=None):
    if table is None:
        table = mount_table()
    path = Path(path).resolve()
    # The nearest mount must itself be registered: no bind/nested mount escape.
    for mount in (path, *path.parents):
        if mount not in table:
            continue
        record = registry.get(str(mount))
        if record and table[mount][0] == record[2] and table[mount][1] == '/':
            return mount
        return None
    return None

def writable(registry, path):
    table = mount_table()
    path = Path(path)
    mount = mounted_volume(registry, path, table)
    if not mount or registry[str(mount)][1]:
        return False
    _, _, options, super_options = table[mount]
    return ('rw' in options and 'ro' not in super_options
            and os.access(path, os.W_OK | os.X_OK))

def safe_item(registry, path):
    """Reject mount roots, symlinks/redirects, and trees containing nested mounts."""
    original = Path(os.path.abspath(path))
    resolved = original.resolve()
    table = mount_table()
    mount = mounted_volume(registry, original.parent, table)
    if (not mount or original != resolved or original == mount
            or mounted_volume(registry, original, table) != mount
            or any(original in other.parents for other in table)):
        raise ValueError('This removable drive item is protected or has changed.')
    return resolved


def volume_details(disk, volume, format_bytes):
    """Plain-text properties; never mount, change or write the selected drive."""
    import shutil
    lines = ['Name: ' + str(volume['name']),
             'Device: ' + str(volume.get('device') or 'Unknown'),
             'Filesystem: ' + str(volume.get('fstype') or 'Unknown')]
    mounts = volume.get('mounts') or []
    if mounts:
        mount = Path(mounts[0])
        current = disk.data_volume(mount)
        if current == mount:
            try:
                usage = shutil.disk_usage(mount)
                lines.extend(['Capacity: ' + format_bytes(usage.total),
                              'Used: ' + format_bytes(usage.used),
                              'Available: ' + format_bytes(usage.free),
                              'Access: ' + ('Read and write' if disk.writable_volume_path(mount) else 'Read only')])
            except OSError:
                lines.append('Capacity unavailable (drive may have been removed)')
            lines.append('Mounted at: ' + str(mount))
        else:
            lines.append('Mount no longer available. Refresh the drives.')
    else:
        if volume.get('size'):
            lines.append('Capacity: ' + format_bytes(volume['size']))
        lines.append('Status: Not mounted')
    return '\n'.join(lines)
