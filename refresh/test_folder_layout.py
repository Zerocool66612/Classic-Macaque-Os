"""Pure layout and filesystem tests, plus actual Qt sidebar/drop geometry."""
import json
import tempfile
from pathlib import Path
from types import SimpleNamespace
from unittest import TestCase,main
from unittest.mock import patch

from folder_icon_layout import allocate
from model import Disk
from file_drag_compat import MIME,copy_source,transfer_folder
from download_drag import move_folder,move_source

class FolderLayoutTests(TestCase):
    def test_existing_collisions_and_new_files(self):
        plan=allocate(['a','b','c','new'],{'a':[0,0],'b':[0,0],'c':[250,0]},380,125,90)
        self.assertEqual(plan['a'],[0,0])
        self.assertEqual(plan['c'],[250,0])
        self.assertEqual(len(set(map(tuple,plan.values()))),4)
        self.assertEqual(allocate(['a','b','c','new'],plan,380,125,90),plan)
    def test_drag_selection_cannot_cover_existing_items(self):
        saved={'fixed':[125,0],'a':[0,0],'b':[0,90]}
        plan=allocate(list(saved),saved,375,125,90,{'a':[125,0],'b':[125,0]})
        self.assertEqual(plan['fixed'],saved['fixed'])
        self.assertEqual(len(set(map(tuple,plan.values()))),3)
        narrow=allocate(list(plan),plan,125,125,90)
        self.assertTrue(all(p[0]==0 for p in narrow.values()))
        self.assertEqual(len(set(map(tuple,narrow.values()))),3)
    def test_managed_and_real_downloads_move(self):
        with tempfile.TemporaryDirectory() as tmp:
            home=Path(tmp);disk=Disk(home/'.local'/'Macaque')
            src=disk.root/'Documents'/'photo.txt';src.write_text('original')
            managed=disk.root/'Downloads'
            with patch('pathlib.Path.home',return_value=home):
                dst=disk.move_to(src,managed)
                self.assertEqual(dst.read_text(),'original')
                self.assertFalse(src.exists())
                src=disk.move_to(dst,disk.root/'Documents')
                managed.rmdir()
                downloads=home/'downloads';downloads.mkdir()
                managed.symlink_to(downloads,target_is_directory=True)
                self.assertEqual(move_folder(disk,managed),downloads)
                self.assertEqual(transfer_folder(disk,managed),downloads)
                dst=disk.move_to(src,managed)
                self.assertEqual(dst,downloads/'photo.txt')
                self.assertFalse(src.exists())
                self.assertEqual(copy_source(disk,managed/'photo.txt'),dst)
                self.assertEqual(move_source(disk,managed/'photo.txt'),dst)
                (disk.root/'Documents'/'photo.txt').write_text('do not replace')
                moved=disk.move_to(managed/'photo.txt',disk.root/'Documents')
                self.assertEqual(moved.read_text(),'original')
                self.assertEqual((disk.root/'Documents'/'photo.txt').read_text(),'do not replace')
                self.assertFalse(dst.exists())
                outside=home/'Pictures';outside.mkdir();pic=outside/'x';pic.touch()
                with self.assertRaises(ValueError):move_source(disk,pic)
                with self.assertRaises(ValueError):move_folder(disk,outside)
                with self.assertRaises(ValueError):move_source(disk,downloads)
                with self.assertRaises(ValueError):move_folder(disk,disk.system_folder)
                managed.unlink();managed.symlink_to(home/'.local',target_is_directory=True)
                with self.assertRaises(ValueError):transfer_folder(disk,managed)

    def test_qt_sidebar_and_view(self):
        try:
            from PySide6.QtCore import Qt,QPointF,QMimeData,QSize
            from PySide6.QtGui import QDropEvent
            from PySide6.QtWidgets import QApplication,QWidget,QListWidgetItem,QListWidget,QAbstractItemView
            from PySide6.QtTest import QTest
        except ImportError:
            self.skipTest('Qt unavailable; runs on ISO builder')
        from mouse_tools import FolderSidebar,FileIcons
        from folder_icon_layout import layout
        app=QApplication.instance() or QApplication([])
        with tempfile.TemporaryDirectory() as tmp:
            disk=Disk(Path(tmp)/'disk')
            source=disk.root/'Documents'/'example.txt';source.write_text('test')
            owner=QWidget()
            calls=[]
            def transfer(paths,target,copy):
                calls.append((paths,target,copy))
                for p in paths:
                    (disk.copy_to if copy else disk.move_to)(p,target)
                return True
            owner.d=SimpleNamespace(disk=disk,transfer_paths=transfer,state={},persist=lambda:None)
            sidebar=FolderSidebar(owner)
            sidebar.resize(200,180);owner.resize(220,200);owner.show();sidebar.show()
            item=QListWidgetItem('Downloads');item.setData(Qt.UserRole,str(disk.root/'Downloads'));sidebar.addItem(item)
            QTest.qWait(30)
            mime=QMimeData();mime.setData(MIME,json.dumps([str(source)]).encode())
            ev=QDropEvent(QPointF(sidebar.visualItemRect(item).center()),Qt.MoveAction,mime,Qt.LeftButton,Qt.NoModifier)
            sidebar.dropEvent(ev)
            self.assertTrue(ev.isAccepted())
            self.assertEqual(calls,[([source],disk.root/'Downloads',False)])
            self.assertTrue((disk.root/'Downloads'/'example.txt').exists() and not source.exists())
            owner.close()
            f=SimpleNamespace(mode='icons',filter=SimpleNamespace(text=lambda:''),spring=SimpleNamespace(original=None),path=disk.root,d=owner.d)
            view=FileIcons(f)
            f.icons=f.window=view
            view.setViewMode(QListWidget.IconMode);view.setMovement(QListWidget.Free)
            view.setGridSize(QSize(125,90));view.setWordWrap(True)
            view.setVerticalScrollMode(QAbstractItemView.ScrollPerPixel)
            view.setHorizontalScrollMode(QAbstractItemView.ScrollPerPixel)
            view.resize(420,300);view.show();QTest.qWait(30)
            for n in ('one','two','three'):
                it=QListWidgetItem(n);it.setData(Qt.UserRole,n);view.addItem(it)
            f.d.state['folder_views']={str(f.path):{'positions':{'one':[0,0],'two':[0,0]}}}
            layout(f)
            rects=[view.visualItemRect(view.item(i)) for i in range(view.count())]
            self.assertTrue(all(not a.intersects(b) for i,a in enumerate(rects) for b in rects[i+1:]),rects)
            view.close()

if __name__=='__main__':main()
