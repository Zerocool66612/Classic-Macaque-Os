"""Regression coverage for URI import, safe Home transfers and drag policy."""
import json
import tempfile
from pathlib import Path
from unittest import TestCase, main
from unittest.mock import patch

from model import Disk
from file_drag_compat import MIME, paths_from, copy_source, transfer_folder, can_drop

class URL:
    def __init__(self, path, host='', local=True):
        self.path, self.hostname, self.local = path, host, local
    def isLocalFile(self): return self.local
    def host(self): return self.hostname
    def toLocalFile(self): return self.path

class Mime:
    def __init__(self, urls=(), data=None):
        self.values, self.private = urls, data
    def hasUrls(self): return bool(self.values)
    def urls(self): return self.values
    def hasFormat(self, fmt): return fmt == MIME and self.private is not None
    def data(self, fmt): return json.dumps(self.private).encode()

class FileDragTests(TestCase):
    def test_standard_urls_and_legacy(self):
        path = '/home/drew/Pictures/space & unicode-é.png'
        self.assertEqual(paths_from(Mime([URL(path), URL(path)])), [Path(path)])
        self.assertEqual(paths_from(Mime(data=[path])), [Path(path)])
        self.assertEqual(paths_from(Mime([URL(path)], ['/bad'])), [Path(path)])
    def test_reject_nonlocal_invalid_and_mixed(self):
        for urls in ([URL('/etc/passwd','remote')], [URL('https://example.org',local=False)],
                     [URL('/ok'), URL('/remote','server')], [URL('relative')], [URL('/bad\0name')]):
            self.assertEqual(paths_from(Mime(urls)), [])
        self.assertEqual(paths_from(Mime(data=['relative'])), [])
        self.assertEqual(paths_from(Mime(data=['/ok', 42])), [])
    def test_copy_home_roundtrip_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            disk = Disk(home/'.local'/'Macaque')
            downloads = home/'Downloads'; downloads.mkdir()
            original = downloads/'Photo é.png'; original.write_bytes(b'original')
            with patch('pathlib.Path.home', return_value=home):
                self.assertTrue(can_drop(disk,downloads))
                self.assertEqual(copy_source(disk,original),original)
                imported = disk.copy_to(original,disk.root/'Desktop')
                self.assertTrue(original.exists())
                self.assertEqual(imported.read_bytes(),b'original')
                duplicate = disk.copy_to(imported,downloads)
                self.assertNotEqual(duplicate,original)
                self.assertEqual(duplicate.read_bytes(),b'original')
                with self.assertRaises(ValueError): disk.move_to(original,disk.root/'Desktop')
                with self.assertRaises(ValueError): disk.writable_folder(downloads)
                with self.assertRaises(ValueError): disk.trash_item(original)
                private = home/'.ssh'; private.mkdir()
                self.assertFalse(can_drop(disk,private))
                with self.assertRaises(ValueError): transfer_folder(disk,disk.trash)
                secret = private/'secret'; secret.touch()
                with self.assertRaises(ValueError): copy_source(disk,secret)
                link = downloads/'link'; link.symlink_to(secret)
                with self.assertRaises(ValueError): copy_source(disk,link)
                with self.assertRaises(ValueError): copy_source(disk,home)
                self.assertFalse(can_drop(disk,disk.system_folder))
    def test_real_qt_if_available(self):
        try:
            from PySide6.QtCore import Qt, QMimeData, QUrl, QPointF
            from PySide6.QtGui import QDropEvent
            from PySide6.QtWidgets import QApplication
        except ImportError:
            self.skipTest('PySide6 unavailable; runs on ISO builder')
        from file_drag_compat import accept_drop, internal_drag, copy_drop, transfer_drop
        app = QApplication.instance() or QApplication([])
        mime = QMimeData()
        mime.setUrls([QUrl.fromLocalFile('/home/drew/Photo é.png')])
        self.assertEqual(paths_from(mime), [Path('/home/drew/Photo é.png')])
        ev = QDropEvent(QPointF(5,5), Qt.CopyAction|Qt.MoveAction,mime,Qt.LeftButton,Qt.NoModifier)
        self.assertFalse(internal_drag(ev))
        self.assertTrue(accept_drop(ev))
        self.assertEqual(ev.dropAction(), Qt.CopyAction)
        ev = QDropEvent(QPointF(5,5), Qt.MoveAction,mime,Qt.LeftButton,Qt.NoModifier)
        self.assertFalse(accept_drop(ev))
        self.assertFalse(ev.isAccepted())
        with tempfile.TemporaryDirectory() as tmp:
            from types import SimpleNamespace
            home=Path(tmp); disk=Disk(home/'.data')
            source=home/'photo.png';source.write_bytes(b'photo')
            mime.setUrls([QUrl.fromLocalFile(str(source))])
            target=disk.root/'Desktop'
            operations=[]
            def transfer(paths,destination,copy):
                operations.append((paths,destination,copy))
                disk.copy_to(paths[0],destination)
                return True
            desktop=SimpleNamespace(disk=disk,transfer_paths=transfer)
            with patch('pathlib.Path.home',return_value=home):
                ev=QDropEvent(QPointF(5,5),Qt.CopyAction|Qt.MoveAction,mime,Qt.LeftButton,Qt.NoModifier)
                self.assertTrue(transfer_drop(ev,desktop,[source],target))
                self.assertEqual(operations,[([source],target,True)])
                self.assertTrue(source.exists() and (target/source.name).exists())

if __name__ == '__main__':
    main()
