import tempfile
from pathlib import Path
from unittest import TestCase, main
from unittest.mock import patch, Mock
from model import Disk
from removable_file_access import registrations, volume_details
from file_drag_compat import can_drop, copy_source

class RemovableAccessTests(TestCase):
    def test_registered_volume_operations_and_guards(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            disk = Disk(root/'data')
            media = root/'media'; media.mkdir()
            sd = media/'AKASO'; sd.mkdir()
            video = sd/'VIDEO'; video.mkdir()
            (video/'keep.mp4').write_bytes(b'keep')
            roms = sd/'ROMS'; roms.mkdir()
            (roms/'fixture.txt').write_bytes(b'test')
            volume = dict(name='AKASO', readonly=False, identity='8:17', mounts=[str(sd), '/etc'])
            with patch('removable_file_access.MEDIA_ROOTS', (media,)):
                disk.removable_volumes = registrations([dict(volumes=[volume])])
            self.assertEqual(set(disk.removable_volumes), {str(sd)})
            table = {sd: ('8:17', '/', ['rw'], ['rw'])}
            with patch('removable_file_access.mount_table', return_value=table):
                self.assertEqual(disk.writable_folder(sd), sd)
                self.assertTrue(can_drop(disk, sd))
                properties = volume_details(disk, dict(volume, device='/dev/sdb1', fstype='vfat'), str)
                for expected in ('AKASO', '/dev/sdb1', 'vfat', 'Capacity:', 'Available:', 'Read and write', str(sd)):
                    self.assertIn(expected, properties)
                self.assertEqual(disk.rename(roms, 'Renamed'), sd/'Renamed')
                folder = disk.new_folder(sd, 'new')
                source = disk.root/'Documents'/'test.txt'; source.write_text('copy')
                self.assertEqual(disk.copy_to(source, folder).read_text(), 'copy')
                self.assertEqual(disk.copy_to(folder/'test.txt', disk.root/'Desktop').read_text(), 'copy')
                self.assertTrue(source.exists())
                disk.move_to(folder/'test.txt', video)
                self.assertTrue((video/'test.txt').exists())
                with self.assertRaises(ValueError): disk.delete_removable(sd)
                with self.assertRaises(ValueError): disk.new_folder(sd, ' .. ')
                with self.assertRaises(ValueError): disk.delete_removable(disk.system_folder)
                with self.assertRaises(ValueError): disk.writable_folder(media)
                link = sd/'escape'; link.symlink_to(disk.system_folder, target_is_directory=True)
                with self.assertRaises(ValueError): disk.delete_removable(link)
                table[sd/'Renamed'/'nested'] = ('8:99', '/', ['rw'], ['rw'])
                with self.assertRaises(ValueError): disk.delete_removable(sd/'Renamed')
                del table[sd/'Renamed'/'nested']
                disk.delete_removable(sd/'Renamed')
                self.assertFalse((sd/'Renamed').exists())
                self.assertEqual((video/'keep.mp4').read_bytes(), b'keep')
                # Read-only mount can copy out but cannot delete, rename, or accept drops.
                table[sd] = ('8:17', '/', ['ro'], ['rw'])
                self.assertEqual(copy_source(disk, video/'keep.mp4'), video/'keep.mp4')
                self.assertFalse(can_drop(disk, sd))
                self.assertIn('Read only', volume_details(disk, volume, str))
                with self.assertRaises(ValueError): disk.delete_removable(video)
                with self.assertRaises(ValueError): disk.rename(video, 'newname')
                table[sd] = ('8:99', '/', ['rw'], ['rw'])
                self.assertIsNone(disk.removable_volume(sd))
                with self.assertRaises(ValueError): disk.new_folder(sd, 'bad')
                table.clear()
                self.assertIsNone(disk.removable_volume(sd))
                with self.assertRaises(ValueError): disk.delete_removable(video)
                self.assertEqual((video/'keep.mp4').read_bytes(), b'keep')

    def test_delete_confirmation_and_drag_qt(self):
        try:
            from PySide6.QtCore import Qt
            from PySide6.QtWidgets import QMessageBox
        except ImportError:
            self.skipTest('Qt unavailable; exercised by ISO workflow')
        from desktop import Desktop
        from file_drag_compat import MIME, copy_drop
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            disk = Disk(root/'data')
            sd = root/'AKASO'; sd.mkdir()
            item = sd/'ROMS'; item.mkdir()
            keep = sd/'VIDEO'; keep.mkdir()
            disk.removable_volumes[str(sd)] = ('AKASO', False, '8:17')
            table = {sd: ('8:17', '/', ['rw'], ['rw'])}
            d = Mock(); d.disk = disk
            event = Mock(); event.mimeData().hasFormat.side_effect = lambda fmt: fmt == MIME
            event.mimeData().hasUrls.return_value = False
            event.modifiers.return_value = Qt.NoModifier
            with patch('removable_file_access.mount_table', return_value=table):
                self.assertTrue(copy_drop(event, disk, [item], disk.root/'Desktop'))
                self.assertFalse(copy_drop(event, disk, [item], keep))
                with patch.object(QMessageBox, 'question', return_value=QMessageBox.No) as confirm:
                    Desktop.trash_paths(d, [item])
                    confirm.assert_called_once()
                    self.assertTrue(item.exists())
                with patch.object(QMessageBox, 'question', return_value=QMessageBox.Yes):
                    Desktop.trash_paths(d, [item])
                self.assertFalse(item.exists())
                self.assertTrue(keep.exists())
                d.error.assert_not_called()

if __name__ == '__main__':
    main()
