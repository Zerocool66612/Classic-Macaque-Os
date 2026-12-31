"""Restricted removable-volume formatting via the normal UDisks2 authorization path."""
import re
import os
import stat
from pathlib import Path

FILESYSTEMS = {'vfat': 11, 'exfat': 15, 'ext4': 16}
MEDIA_ROOTS = tuple(map(Path, ('/media', '/run/media', '/mnt')))
KNOWN_FILESYSTEMS = {'vfat','exfat','ext4','ext3','ext2','ntfs','btrfs','xfs','hfs','hfsplus','udf','msdos'}

def media_mount(path):
    p=Path(path)
    return p.is_absolute() and any(root in p.parents for root in MEDIA_ROOTS)

def disk_sequence(identity):
    """Linux changes diskseq when a block device is removed/replaced."""
    if not re.fullmatch(r'[0-9]+:[0-9]+', str(identity)):
        return None
    try:
        value=(Path('/sys/dev/block')/identity/'diskseq').read_text().strip()
        return value if value.isdecimal() else None
    except OSError:
        return None

def format_records(data, sequence=disk_sequence):
    """Fail closed on system mounts, stacked devices, unknown signatures and missing identity."""
    records={}
    for disk in data.get('blockdevices', []):
        if disk.get('type')!='disk' or not (disk.get('tran')=='usb' or disk.get('rm') in (True,1)) or disk.get('ro'):
            continue
        def walk(n):
            yield n
            for child in n.get('children') or []:
                yield from walk(child)
        nodes=list(walk(disk))
        if any(n.get('type') not in ('disk','part') or
               (n.get('fstype') and n['fstype'] not in KNOWN_FILESYSTEMS) or
               any(m and not media_mount(m) for m in n.get('mountpoints') or [])
               for n in nodes):
            continue
        seq=sequence(disk.get('maj:min'))
        if not seq:
            continue
        for node in nodes:
            if node.get('children') or node.get('ro') or not node.get('fstype') in KNOWN_FILESYSTEMS:
                continue
            if not node.get('uuid') or not node.get('size') or not node.get('path'):
                continue
            records[node['path']]={'device':node['path'],'identity':node['maj:min'],'uuid':node['uuid'],
                'size':node['size'],'disk_device':disk['path'],'disk_identity':disk['maj:min'],
                'diskseq':seq,'fstype':node['fstype'],'mounts':[m for m in node.get('mountpoints') or [] if m]}
    return records

def validate_request(payload, records):
    fs=payload.get('filesystem')
    label=payload.get('label','')
    old=records.get(payload.get('device'))
    if (not old or not all(payload.get(key)==old.get(key) for key in
            ('device','identity','uuid','size','disk_device','disk_identity','diskseq','fstype'))):
        raise ValueError('The selected removable volume changed or is protected. Refresh and select it again.')
    if payload.get('confirmation')!='ERASE':
        raise ValueError('Explicit ERASE confirmation is required.')
    if fs not in FILESYSTEMS or not isinstance(label,str):
        raise ValueError('Choose FAT, exFAT or ext4.')
    if fs=='vfat':label=label.upper()
    if len(label)>FILESYSTEMS[fs] or (label and not re.fullmatch(r'[A-Za-z0-9 _-]+',label)):
        raise ValueError('Use a short volume label containing only letters, numbers, spaces, underscores or hyphens.')
    return old,fs,label

def _block(bus, record, allow_mounted=False):
    """Resolve the exact block device using trusted UDisks object properties."""
    import dbus
    name='org.freedesktop.UDisks2'
    manager=dbus.Interface(bus.get_object(name,'/org/freedesktop/UDisks2'),'org.freedesktop.DBus.ObjectManager')
    objects=manager.GetManagedObjects()
    matches=[]
    for path, interfaces in objects.items():
        props=interfaces.get(name+'.Block')
        if not props:continue
        dev=bytes(props['Device']).rstrip(b'\0').decode()
        if dev==record['device']:matches.append((path,props,interfaces))
    if len(matches)!=1:raise ValueError('The exact UDisks device is no longer available.')
    path,props,interfaces=matches[0]
    # A mounted device, a system device or a changed identity must never be formatted.
    major,minor=map(int,record['identity'].split(':'))
    st=os.stat(record['device'])
    if not stat.S_ISBLK(st.st_mode) or st.st_rdev!=os.makedev(major,minor):
        raise ValueError('Selected device identity changed.')
    if (props.get('HintSystem',True) or props.get('ReadOnly',True) or
            str(props.get('IdUUID',''))!=record['uuid'] or str(props.get('IdType',''))!=record['fstype'] or
            int(props.get('DeviceNumber',-1))!=st.st_rdev or int(props.get('Size',-1))!=int(record['size'])):
        raise ValueError('UDisks reports a protected, read-only or changed volume.')
    drive=objects.get(props.get('Drive'),{}).get(name+'.Drive',{})
    if not drive or not (str(drive.get('ConnectionBus',''))=='usb' or drive.get('MediaRemovable',False) or drive.get('Removable',False)):
        raise ValueError('UDisks does not identify this as removable media.')
    if name+'.Filesystem' not in interfaces:
        raise ValueError('The selected volume is no longer a recognized filesystem.')
    fs=interfaces[name+'.Filesystem']
    if (fs.get('MountPoints') and not allow_mounted) or props.get('Configuration'):
        raise ValueError('The volume is mounted or configured as a system disk.')
    if disk_sequence(record['disk_identity'])!=record['diskseq']:
        raise ValueError('The drive was removed or replaced.')
    return dbus.Interface(bus.get_object(name,path),name+'.Block')

def udisks_precheck(record):
    import dbus
    _block(dbus.SystemBus(),record,allow_mounted=True)

def udisks_format(record, fs, label):
    import dbus
    # UDisks uses the logged-in caller and existing polkit authentication.
    block=_block(dbus.SystemBus(),record)
    options=dbus.Dictionary({},signature='sv')
    if label:options['label']=dbus.String(label)
    if fs=='ext4':options['take-ownership']=dbus.Boolean(True)
    options['update-partition-type']=dbus.Boolean(True)
    options['no-block']=dbus.Boolean(False)
    block.Format(fs,options,timeout=600)

def format_media(payload, scan, unmount, formatter=udisks_format, precheck=udisks_precheck):
    record,fs,label=validate_request(payload,scan())
    precheck(record) # also reject UDisks system/configured disks before even unmounting
    if record['mounts']:
        unmount(record['device']) # no force; abort if busy
    latest,_,_=validate_request(payload,scan())
    if latest['mounts']:
        raise ValueError('The volume is still mounted. Close its files and try again.')
    formatter(latest,fs,label)
    return 'Format complete. Mount the volume to use it. The previous filesystem and files were erased.'
