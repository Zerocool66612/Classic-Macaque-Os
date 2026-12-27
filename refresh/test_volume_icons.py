"""Drive identity and mount/unmount duplicate regression, no physical mounts."""
import ast
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch, Mock
import desktop_volumes as v

def part(device, label, uuid, mounts=None):
    return {'name':device, 'type':'part','fstype':'ext4','label':label,
            'uuid':uuid,'mountpoints':mounts or [None]}
linux = part('/dev/sda1','LinuxHD','linux-uuid')
other = part('/dev/sdb1','LinuxHD','other-uuid')
usb = part('/dev/sdc1','USB','usb-uuid')
root = part('/dev/nvme0n1p1','System','root-uuid',['/'])
raw = {'blockdevices':[
    {'name':'/dev/sda','type':'disk','tran':'sata','rm':False,'children':[linux,linux]},
    {'name':'/dev/sdb','type':'disk','tran':'sata','rm':False,'children':[other]},
    {'name':'/dev/sdc','type':'disk','tran':'usb','rm':False,'children':[usb]},
    {'name':'/dev/nvme0n1','type':'disk','tran':'nvme','rm':False,'children':[root]}]}
assert v.fixed_icon_volumes(raw)==[linux,other]
d=SimpleNamespace(removable=SimpleNamespace(fixed_volume_identities={}))
with patch.object(v,'volumes',return_value=v.fixed_icon_volumes(raw)):
    entries=v.volume_entries(d)
assert [entry[0] for entry in entries]==['LinuxHD','LinuxHD (2)']
assert len(d._persistent_volume_ids)==2
mount='/media/drew/LinuxHD'
assert not v.already_represented(d,mount)
disks=[{'volumes':[{'uuid':'linux-uuid','device':'/dev/sda1','mounts':[mount]}]}]
d.removable.fixed_volume_identities=v.mounted_identities(disks)
assert v.already_represented(d,mount)
# Same label but different identity, an unrecognized mounted device must remain visible.
d.removable.fixed_volume_identities.update(v.mounted_identities(
    [{'volumes':[{'uuid':'new-uuid','device':'/dev/sdd1','mounts':['/mnt/other']}]}]))
assert not v.already_represented(d,'/mnt/other')
# Eject/unmount removes the dynamic record, not the persistent icon.
d.removable.fixed_volume_identities.clear()
assert len(entries)==2 and not v.already_represented(d,mount)
# Duplicate UUID on a separate device must not accidentally suppress it.
d.removable.fixed_volume_identities=v.mounted_identities(
    [{'volumes':[{'uuid':'linux-uuid','device':'/dev/sde1','mounts':[mount]}]}])
assert not v.already_represented(d,mount)
print('PASS: fixed volume identity, mount/unmount, duplicate labels, root exclusion, USB controls')
