"""Integrate nonoverlapping folder layouts and Downloads file drops."""
from pathlib import Path
import shutil
root=Path('desktop')
def edit(name,old,new,count=1):
    p=root/name
    s=p.read_text()
    assert s.count(old)==count,(name,old,s.count(old))
    s=s.replace(old,new)
    compile(s,str(p),'exec');p.write_text(s)

for name in ('folder_icon_layout.py','download_drag.py','test_folder_layout.py'):
    shutil.copy2(Path('refresh')/name,root/name)

# Saved icon positions must be restored together, not individually.
p=root/'classic_files.py'
s=p.read_text()
s=s.replace("    positions=f.d.state.get('folder_views',{}).get(key(f.d,f.path),{}).get('positions',{})\n","")
start=s.index('        position=positions.get(str(path))')
end=s.index('\ndef clean_up(f):',start)
s=s[:start]+"""    from folder_icon_layout import layout
    layout(f)
"""+s[end:]
s=s.replace("""    f.icons.setMovement(QListWidget.Static);f.icons.doItemsLayout();f.icons.setMovement(QListWidget.Free);remember(f);f.refresh()""","""    f.refresh()
    from folder_icon_layout import layout
    layout(f,reset=True)
    remember(f)""")
start=s.index("    value={'geometry'")
end=s.index("\n    f.d.state.setdefault('folder_views'",start)
s=s[:start]+"""    old=f.d.state.get('folder_views',{}).get(key(f.d,f.path),{})
    positions=old.get('positions',{})
    value={'geometry':[geometry.x(),geometry.y(),geometry.width(),geometry.height()],
        'mode':f.mode,'sort':f.sort_mode,'hidden':f.show_hidden,
        'positions':positions}"""+s[end:]
compile(s,str(p),'exec');p.write_text(s)
# Arrange after the actual viewport size is available and after resizing.
edit('mouse_tools.py','        self.setItemDelegate(FileItemDelegate(self))\n    def dragMoveEvent(self,e):SpringView.dragMoveEvent(self,e)',"""        self.setItemDelegate(FileItemDelegate(self))
        self.setHorizontalScrollMode(QAbstractItemView.ScrollPerPixel)
        self.setVerticalScrollMode(QAbstractItemView.ScrollPerPixel)
        self.reflow_timer=QTimer(self);self.reflow_timer.setSingleShot(True)
        self.reflow_timer.timeout.connect(self.reflow)
    def reflow(self):
        from folder_icon_layout import layout
        layout(self.owner)
    def resizeEvent(self,e):
        super().resizeEvent(e)
        if hasattr(self,'reflow_timer'):self.reflow_timer.start(80)
    def showEvent(self,e):
        super().showEvent(e)
        if hasattr(self,'reflow_timer'):self.reflow_timer.start(0)
    def dragMoveEvent(self,e):SpringView.dragMoveEvent(self,e)""",count=2)
# The same anchor also appears in FileList: keep its original implementation.
p=root/'mouse_tools.py'
s=p.read_text()
a=s.index('class FileList(');b=s.index('class DesktopIcon(',a)
piece=s[a:b]
start=piece.index('        self.setHorizontalScrollMode(');end=piece.index('    def dragMoveEvent',start)
s=s[:a]+piece[:start]+piece[end:]+s[b:]
compile(s,str(p),'exec');p.write_text(s)
p=root/'mouse_tools.py'
s=p.read_text();start=s.index('                origin=self.visualItemRect(selected[0])')
end=s.index('            accept_drop(e)',start)
s=s[:start]+"""                from folder_icon_layout import reposition
                reposition(self.owner,selected,e.position().toPoint())
                from classic_files import remember
                remember(self.owner)
"""+s[end:]
compile(s,str(p),'exec');p.write_text(s)

# Folder shortcuts (especially Downloads) are real drop targets in either view.
edit('mouse_tools.py','class FileIcons(SpringView,QListWidget):',"""class FolderSidebar(QListWidget):
    def __init__(self,owner):
        super().__init__(owner);self.owner=owner
        self.setAcceptDrops(True)
        self.setDragDropMode(QAbstractItemView.DropOnly)
        self.setDropIndicatorShown(True)
    def destination(self,e):
        item=self.itemAt(e.position().toPoint())
        if not item:return None
        target=Path(item.data(Qt.UserRole))
        return target if can_drop(self.owner.d.disk,target) else None
    def dragEnterEvent(self,e):
        if paths_from(e.mimeData()):accept_drop(e)
        else:e.ignore()
    def dragMoveEvent(self,e):
        if paths_from(e.mimeData()) and self.destination(e):accept_drop(e)
        else:e.ignore()
    def dropEvent(self,e):
        paths=paths_from(e.mimeData());target=self.destination(e)
        if not paths or target is None:e.ignore();return
        if all(p.parent.resolve()==target.resolve() for p in paths) and not e.modifiers()&Qt.ControlModifier:
            accept_drop(e);return
        transfer_drop(e,self.owner.d,paths,target)

class FileIcons(SpringView,QListWidget):""")
edit('applications.py','from mouse_tools import FileIcons,FileList,SpringFolders','from mouse_tools import FileIcons,FileList,SpringFolders,FolderSidebar')
edit('applications.py','self.sidebar=QListWidget();self.sidebar.setMaximumWidth(170)','self.sidebar=FolderSidebar(self);self.sidebar.setMaximumWidth(170)')
# Resolve an explicitly configured Macaque HD/Downloads link safely before permissions checks.
edit('file_drag_compat.py','    original = Path(path)\n    try:\n        result = disk.editable_file(original)',"""    from download_drag import normalize_download_alias
    original = Path(path)
    path = normalize_download_alias(disk,original)
    try:
        result = disk.editable_file(path)""")
edit('file_drag_compat.py','        result = visible_home_path(disk, original)','        result = visible_home_path(disk, path)')
edit('file_drag_compat.py','    import os\n    try:\n        result = disk.writable_folder(path)',"""    import os
    from download_drag import normalize_download_alias
    path=normalize_download_alias(disk,path)
    try:
        result = disk.writable_folder(path)""")
edit('file_drag_compat.py','    # Normal Home folders allow copy import/export, not delete or move.\n    try:\n        disk.writable_folder(target)\n        for path in paths:\n            disk.editable_file(path)',"""    # Other Home folders remain copy-only; ordinary Downloads supports moves.
    from download_drag import move_folder,move_source
    try:
        move_folder(disk,target)
        for path in paths:
            move_source(disk,path)""")
edit('desktop.py','            target = transfer_folder(self.disk,target) if copy else self.disk.writable_folder(target)\n            resolved = [copy_source(self.disk,path) if copy else self.disk.editable_file(path) for path in paths]',"""            from download_drag import move_folder,move_source
            target = transfer_folder(self.disk,target) if copy else move_folder(self.disk,target)
            resolved = [copy_source(self.disk,path) if copy else move_source(self.disk,path) for path in paths]""")
edit('model.py','    def move_to(self,path,parent):\n        path=self.editable_file(path)\n        parent=self.writable_folder(parent)',"""    def move_to(self,path,parent):
        from download_drag import move_source,move_folder
        path=move_source(self,path)
        parent=move_folder(self,parent)""")
# Atomic no-replace rename also covers Downloads. Cross-device failure leaves source intact.
edit('model.py',"""        target=self.unused(parent/path.name)
        if self.fixed_volume(path) or self.fixed_volume(parent):
            from removable_backend import commit_copy
            commit_copy(path, target)
        else:
            path.rename(target)
        return target""","""        from removable_backend import commit_copy
        while True:
            target=self.unused(parent/path.name)
            try:
                commit_copy(path,target)
                return target
            except FileExistsError:
                continue""")
edit('applications.py', "location_status = 'Mounted drive · writable' if self.writable else 'Home folder · drag-copy enabled' if can_drop(self.d.disk,self.path) else 'Host folder · read only'", "from download_drag import in_downloads\n            location_status = 'Mounted drive · writable' if self.writable else 'Downloads · moves enabled' if in_downloads(self.d.disk,self.path,True) else 'Home folder · drag-copy enabled' if can_drop(self.d.disk,self.path) else 'Host folder · read only'")
# Clipboard transfers into Downloads (including the symlink) use identical validation.
edit('context_actions.py','        if self.editable_paths(paths):self.context_clipboard=([Path(p) for p in paths],cut)',"""        from download_drag import can_copy_paths
        if can_copy_paths(self.disk,paths,cut):self.context_clipboard=([Path(p) for p in paths],cut)""")
edit('context_actions.py','        return bool(value and self.folder_writable(target) and self.editable_paths(value[0]) and all(p.exists() for p in value[0]))',"""        if not value:return False
        from file_drag_compat import transfer_folder
        from download_drag import move_folder,can_copy_paths
        paths,cut=value
        try:
            (move_folder if cut else transfer_folder)(self.disk,target)
        except (OSError,ValueError):return False
        return can_copy_paths(self.disk,paths,cut)""")
edit('context_actions.py',"            action('Cut',lambda:self.copy_items(paths,True),mutable);action('Copy',lambda:self.copy_items(paths),mutable)", """            from download_drag import can_copy_paths
            action('Cut',lambda:self.copy_items(paths,True),can_copy_paths(self.disk,paths,True));action('Copy',lambda:self.copy_items(paths),can_copy_paths(self.disk,paths))""")
# Adjust the prior test to reflect the new explicit Downloads move policy.
edit('test_file_drag_compat.py','                with self.assertRaises(ValueError): disk.move_to(original,disk.root/\'Desktop\')',"""                moved=disk.move_to(original,disk.root/'Documents')
                self.assertTrue(moved.is_file() and not original.exists())
                original=disk.move_to(moved,downloads)
                self.assertTrue(original.exists())""")
edit('run_checks.py',"checks=['test_file_drag_compat.py'","checks=['test_folder_layout.py','test_file_drag_compat.py'")
print('Installed collision-free icon positions and Downloads/sidebar drop support.')
