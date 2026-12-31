"""No real device is opened or formatted; the destructive call is dependency-injected."""
from copy import deepcopy
from unittest import TestCase, main
from unittest.mock import Mock, patch
from types import SimpleNamespace
import os, stat
from removable_format import format_records, format_media, _block

def fixture():
    volume={'path':'/dev/testusb1','type':'part','fstype':'vfat','uuid':'01AB-2345','size':32_000_000_000,
            'maj:min':'8:17','mountpoints':['/media/drew/AKASO'],'ro':False}
    drive={'path':'/dev/testusb','type':'disk','tran':'usb','rm':True,'ro':False,'maj:min':'8:16','children':[volume]}
    return {'blockdevices':[drive]}

def scan(data,seq='41'):return format_records(data,lambda identity:seq)
def selection(data):
    return {**scan(data)['/dev/testusb1'],'filesystem':'exfat','label':'VIDEOS','confirmation':'ERASE'}

class FormatTests(TestCase):
    def test_format_only_confirmed_volume_after_unmount(self):
        data=fixture();payload=selection(data);calls=[]
        def unmount(device):
            calls.append(('unmount',device))
            data['blockdevices'][0]['children'][0]['mountpoints']=[]
        def formatter(record,fs,label):calls.append(('format',record['device'],fs,label))
        self.assertIn('Format complete',format_media(payload,lambda:scan(data),unmount,formatter,lambda record:None))
        self.assertEqual(calls,[('unmount','/dev/testusb1'),('format','/dev/testusb1','exfat','VIDEOS')])

    def test_refuse_changed_disk_readonly_system_and_unknown(self):
        data=fixture();payload=selection(data)
        for alter in (
            lambda d:d['blockdevices'][0].update(tran='sata',rm=False),
            lambda d:d['blockdevices'][0].update(ro=True),
            lambda d:d['blockdevices'][0]['children'][0].update(mountpoints=['/']),
            lambda d:d['blockdevices'][0]['children'][0].update(mountpoints=['/home']),
            lambda d:d['blockdevices'][0]['children'][0].update(mountpoints=['/run/live/medium']),
            lambda d:d['blockdevices'][0]['children'][0].update(ro=True),
            lambda d:d['blockdevices'][0]['children'][0].update(uuid='NEW'),
            lambda d:d['blockdevices'][0]['children'][0].update(fstype='crypto_LUKS'),
            lambda d:d['blockdevices'][0]['children'].append({'type':'part','fstype':'swap','mountpoints':['[SWAP]']}),
        ):
            changed=deepcopy(data);alter(changed);unmount=Mock();formatter=Mock()
            with self.assertRaises(ValueError):format_media(payload,lambda:scan(changed),unmount,formatter,lambda record:None)
            unmount.assert_not_called();formatter.assert_not_called()
        for change in ({'confirmation':'NO'},{'filesystem':'swap'},{'filesystem':'empty'},{'label':'x'*22},{'label':'--bad;cmd'}):
            unmount=Mock();formatter=Mock()
            with self.assertRaises(ValueError):format_media({**payload,**change},lambda:scan(data),unmount,formatter,lambda record:None)
            unmount.assert_not_called();formatter.assert_not_called()
        for seq in (None,'42'):
            with self.assertRaises(ValueError):format_media(payload,lambda:scan(data,seq),Mock(),Mock(),lambda record:None)

    def test_udisks_precheck_failure_prevents_unmount(self):
        data=fixture();payload=selection(data);unmount=Mock();formatter=Mock()
        with self.assertRaises(ValueError):
            format_media(payload,lambda:scan(data),unmount,formatter,Mock(side_effect=ValueError('HintSystem')))
        unmount.assert_not_called();formatter.assert_not_called()

    def test_udisks_object_is_revalidated(self):
        record=selection(fixture())
        name='org.freedesktop.UDisks2'; devno=os.makedev(8,17)
        drive='/org/freedesktop/UDisks2/drives/fixture'
        block='/org/freedesktop/UDisks2/block_devices/testusb1'
        props={'Device':b'/dev/testusb1'+bytes([0]),'HintSystem':False,
               'ReadOnly':False,'IdUUID':record['uuid'],'IdType':'vfat',
               'DeviceNumber':devno,'Size':record['size'],'Drive':drive,'Configuration':[]}
        fs={'MountPoints':[]}
        drive_props={'ConnectionBus':'usb'}
        objects={block:{name+'.Block':props,name+'.Filesystem':fs},drive:{name+'.Drive':drive_props}}
        manager=Mock();manager.GetManagedObjects.return_value=objects
        bus=Mock();bus.get_object.side_effect=lambda service,path: manager if path=='/org/freedesktop/UDisks2' else block
        dbus=SimpleNamespace(Interface=lambda obj,iface:obj)
        with patch.dict('sys.modules',{'dbus':dbus}),patch('removable_format.os.stat',return_value=SimpleNamespace(st_mode=stat.S_IFBLK,st_rdev=devno)),patch('removable_format.disk_sequence',return_value='41'):
            self.assertEqual(_block(bus,record),block)
            for key,value in [('HintSystem',True),('ReadOnly',True),('IdUUID','changed'),('Size',10),('Configuration',[1])]:
                before=props[key];props[key]=value
                with self.assertRaises(ValueError):_block(bus,record)
                props[key]=before
            fs['MountPoints']=[b'/media/drew/AKASO']
            with self.assertRaises(ValueError):_block(bus,record)
            self.assertEqual(_block(bus,record,allow_mounted=True),block)
            fs['MountPoints']=[]
            drive_props['ConnectionBus']='sata'
            with self.assertRaises(ValueError):_block(bus,record)

    def test_busy_or_replaced_after_unmount_never_format(self):
        data=fixture();payload=selection(data);formatter=Mock()
        for unmount in (Mock(side_effect=OSError('busy')),Mock()):
            with self.assertRaises((ValueError,OSError)):format_media(payload,lambda:scan(data),unmount,formatter,lambda record:None)
            formatter.assert_not_called()
        def replace(device):
            data['blockdevices'][0]['children'][0]['mountpoints']=[]
            data['blockdevices'][0]['children'][0]['uuid']='REPLACED'
        with self.assertRaises(ValueError):format_media(payload,lambda:scan(data),replace,formatter,lambda record:None)
        formatter.assert_not_called()

if __name__=='__main__':main()
