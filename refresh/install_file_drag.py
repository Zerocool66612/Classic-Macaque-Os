"""Apply to the verified desktop payload after all previous refresh layers."""
from pathlib import Path
import shutil

root = Path('desktop')
def patch(file, old, new, count=1):
    p = root / file
    s = p.read_text()
    assert s.count(old) == count, (file, old, s.count(old))
    s = s.replace(old, new)
    compile(s, str(p), 'exec')
    p.write_text(s)

for name in ('file_drag_compat.py', 'test_file_drag_compat.py'):
    shutil.copy2(Path('refresh') / name, root / name)

p = root / 'mouse_tools.py'
s = p.read_text()
start = s.index("MIME='application/x-macaque-files'")
end = s.index('def file_drag(', start)
s = s[:start] + 'from file_drag_compat import MIME,paths_from,internal_drag,accept_drop,transfer_drop,can_drop\n' + s[end:]
p.write_text(s)
patch('mouse_tools.py', '    from PySide6.QtCore import QUrl,QFileInfo\n    mime=QMimeData();mime.setData(MIME,json.dumps([str(p) for p in paths]).encode());mime.setUrls([QUrl.fromLocalFile(str(p.absolute())) for p in paths]);drag=QDrag(widget);drag.setMimeData(mime)',
      '    from PySide6.QtCore import QUrl,QFileInfo\n    paths=list(dict.fromkeys(Path(p).absolute() for p in paths))\n    if not paths:return Qt.IgnoreAction\n    mime=QMimeData();mime.setUrls([QUrl.fromLocalFile(str(p)) for p in paths]);mime.setData(MIME,json.dumps([str(p) for p in paths]).encode());drag=QDrag(widget);drag.setMimeData(mime)')
patch('mouse_tools.py', 'if not self.selection_modifiers & (Qt.ControlModifier | Qt.ShiftModifier):', 'if not self.isChecked() and not self.selection_modifiers & (Qt.ControlModifier | Qt.ShiftModifier):')
patch('mouse_tools.py', "selected=[Path(b.property('filePath')) for b in self.parentWidget().findChildren(DesktopIcon) if b.isChecked() and b.property('filePath')]", "selected=self.d.selected_desktop_paths()")
# Preserve normal single-click selection behavior when no drag occurred.
patch('mouse_tools.py', "            self.click_modifiers = modifiers\n", """            if e.button()==Qt.LeftButton and not modifiers&(Qt.ControlModifier|Qt.ShiftModifier):
                for button in self.d.icons+self.d.desktop_extras:
                    if button is not self:button.setChecked(False)
            self.click_modifiers = modifiers
""")
patch('mouse_tools.py','if paths_from(e.mimeData()) and self.owner.managed:e.acceptProposedAction()', 'if paths_from(e.mimeData()) and can_drop(self.owner.d.disk,self.owner.path):accept_drop(e)',2)
patch('mouse_tools.py','        elif paths and self.owner.managed:self.owner.d.transfer_paths(paths,target,bool(e.modifiers()&Qt.ControlModifier));e.acceptProposedAction()', '        elif paths and can_drop(self.owner.d.disk,target):transfer_drop(e,self.owner.d,paths,target)',2)
patch('mouse_tools.py','        if paths and target==self.owner.path and all(p.parent==target for p in paths) and not e.modifiers()&Qt.ControlModifier:', '        if paths and can_drop(self.owner.d.disk,target) and target==self.owner.path and all(p.parent==target for p in paths) and not e.modifiers()&Qt.ControlModifier:')
patch('mouse_tools.py','            if selected:\n                origin=', '            if selected and internal_drag(e):\n                origin=')
patch('mouse_tools.py','            e.acceptProposedAction()\n        elif paths and can_drop', '            accept_drop(e)\n        elif paths and can_drop')
patch('mouse_tools.py',"        if not target.is_dir() or target.name.endswith('.app'):target=self.owner.path", "        if target in paths or not target.is_dir() or target.name.endswith('.app'):target=self.owner.path")
patch('mouse_tools.py','        if paths and all(p.parent==target for p in paths) and not e.modifiers()&Qt.ControlModifier:e.acceptProposedAction()', '        if paths and can_drop(self.owner.d.disk,target) and all(p.parent==target for p in paths) and not e.modifiers()&Qt.ControlModifier:accept_drop(e)')
patch('mouse_tools.py',"        if paths_from(e.mimeData()) and self.property('dropTarget'):e.acceptProposedAction()", """        target=self.property('dropTarget')
        if paths_from(e.mimeData()) and target and (internal_drag(e) if target=='trash' else can_drop(self.d.disk,Path(target))):accept_drop(e)""")
patch('mouse_tools.py',"""        if paths and target:
            if target=='trash':self.d.trash_paths(paths)
            else:self.d.transfer_paths(paths,Path(target),bool(e.modifiers()&Qt.ControlModifier))
            e.acceptProposedAction()""","""        if not paths or not target:e.ignore();return
        if target=='trash':
            if internal_drag(e) and accept_drop(e):self.d.trash_paths(paths)
            else:e.ignore()
        elif can_drop(self.d.disk,Path(target)):
            transfer_drop(e,self.d,paths,Path(target))
        else:e.ignore()""")
# Spring-loaded folders may also be used in a writable Home or registered drive.
patch('mouse_tools.py',"target.resolve().is_relative_to(self.owner.d.disk.root.resolve())","can_drop(self.owner.d.disk,target)")
patch('mouse_tools.py','Host folders remain read only.','Home folders support drag-copy; protected folders stay read only.')
patch('desktop.py','from mouse_tools import DesktopIcon,MousePreferences,paths_from','from mouse_tools import DesktopIcon,MousePreferences,paths_from\nfrom file_drag_compat import internal_drag,accept_drop,transfer_drop,transfer_folder,copy_source')
patch('desktop.py','            target = self.disk.writable_folder(target)\n            resolved = [self.disk.editable_file(path) for path in paths]', '            target = transfer_folder(self.disk,target) if copy else self.disk.writable_folder(target)\n            resolved = [copy_source(self.disk,path) if copy else self.disk.editable_file(path) for path in paths]')
patch('desktop.py',"            self.launch('File Transfer Center')\n            return job", "            return job")
patch('desktop.py','if event.type() in (QEvent.DragEnter,QEvent.DragMove) and paths_from(event.mimeData()):event.acceptProposedAction();return True','if event.type() in (QEvent.DragEnter,QEvent.DragMove) and paths_from(event.mimeData()):accept_drop(event);return True')
p=root/'desktop.py'
s=p.read_text()
start=s.index('                if paths and all(p.parent.resolve()==target.resolve() for p in paths):')
end=s.index('\n',s.index('self.transfer_paths(paths,target,bool(event.modifiers()&Qt.ControlModifier));event.acceptProposedAction();return True',start))
s=s[:start]+"""                if paths and all(p.parent.resolve()==target.resolve() for p in paths) and not event.modifiers()&Qt.ControlModifier:
                    if internal_drag(event):
                        icons=[b for b in self.desktop_extras if b.property('filePath') and Path(b.property('filePath')) in paths]
                        if icons:
                            point=event.position().toPoint()
                            origin=self.desktop_pointer(icons[0].parentWidget(),icons[0].pos())
                            dest=self.desktop_pointer(watched,point)
                            delta=dest-origin
                            manager=getattr(self,'secondary_displays',None)
                            for b in icons:
                                pos=self.desktop_pointer(b.parentWidget(),b.pos())+delta-self.desktop_pointer(watched,QPoint())
                                if b.parentWidget() is not watched:b.setParent(watched);b.show()
                                b.move(max(0,min(watched.width()-b.width(),pos.x())),max(0,min(watched.height()-b.height(),pos.y())))
                                key=b.property('iconKey')
                                self.state.setdefault('icon_positions',{})[key]=[b.x(),b.y()]
                                if manager:self.state.setdefault('icon_monitors',{})[key]=manager.surface_name(watched)
                            self.persist()
                    accept_drop(event);return True
                transfer_drop(event,self,paths,target);return True"""+s[end:]
compile(s,str(p),'exec');p.write_text(s)
# Preserve the managed-disk model and permissions outside explicit transfers.
patch('model.py','        path=self.editable_file(path) if self.fixed_volume(Path(path).parent) else self.inside(path)\n        parent=self.writable_folder(parent)',
      '        from file_drag_compat import copy_source,transfer_folder\n        path=copy_source(self,path)\n        parent=transfer_folder(self,parent)')
patch('applications.py', "location_status = 'Mounted drive · writable' if self.writable else 'Host folder · read only'", """from file_drag_compat import can_drop
            location_status = 'Mounted drive · writable' if self.writable else 'Home folder · drag-copy enabled' if can_drop(self.d.disk,self.path) else 'Host folder · read only'""")
patch('run_checks.py',"checks=['test_volume_restore.py'","checks=['test_file_drag_compat.py','test_volume_restore.py'")
print('Standard file drag, background transfers and Home drag-copy installed.')
