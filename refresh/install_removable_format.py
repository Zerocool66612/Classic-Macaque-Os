"""Wire a guarded Format Volume command into the installed removable-drive tools."""
from pathlib import Path
import shutil
root=Path('desktop')
for name in ('removable_format.py','test_removable_format.py'):
    shutil.copyfile(Path('refresh')/name,root/name)
def patch(name,old,new):
    p=root/name
    s=p.read_text()
    assert s.count(old)==1,(name,old,s.count(old))
    s=s.replace(old,new)
    compile(s,str(p),'exec')
    p.write_text(s)

patch('removable_backend.py',"""def inventory(fixed=False):
    result=subprocess.run(['lsblk','--json','--bytes','--paths','--output',COLUMNS],capture_output=True,text=True,check=True,timeout=15)
    return removable(json.loads(result.stdout), fixed=fixed)""","""def raw_inventory():
    result=subprocess.run(['lsblk','--json','--bytes','--paths','--output',COLUMNS],capture_output=True,text=True,check=True,timeout=15)
    return json.loads(result.stdout)

def inventory(fixed=False):
    data=raw_inventory()
    disks=removable(data,fixed=fixed)
    if not fixed:
        from removable_format import format_records
        records=format_records(data)
        for disk in disks:
            for volume in disk['volumes']:
                volume['format_record']=records.get(volume['device'])
    return disks""")
patch('removable_backend.py',"""    if operation=='list':return {'disks':scan()}
    disk,volume=selected(payload,scan())""","""    if operation=='list':return {'disks':scan()}
    if operation=='format':
        from removable_format import format_media,format_records
        def unmount(device):
            runner(['udisksctl','unmount','--block-device',device],check=True,capture_output=True,text=True,timeout=90)
        message=format_media(payload,lambda:format_records(raw_inventory()),unmount)
        return {'message':message,'disks':scan()}
    disk,volume=selected(payload,scan())""")
patch('removable_backend.py'," No forced unmount or formatting was attempted."," No forced unmount was attempted. If a format had started, inspect the volume before retrying.")
patch('removable_drives.py','QPushButton,QMessageBox,QFileDialog','QPushButton,QMessageBox,QFileDialog,QInputDialog')
patch('removable_drives.py',"('Safely Eject',self.eject)","('Safely Eject',self.eject),('Format / Erase…',self.format_selected)")
patch('removable_drives.py',"Import/export copies individual files without overwriting existing ones.","Format / Erase creates a new filesystem on only the selected removable volume. Import/export copies individual files without overwriting existing ones.")
patch('removable_drives.py',"3600000 if payload.get('action') in ('import','export') else 180000","900000 if payload.get('action')=='format' else 3600000 if payload.get('action') in ('import','export') else 180000")
patch('removable_drives.py','if not ok:self.pending_eject=None;self.status.setText(text);return','if not ok:self.pending_eject=None;self.pending_format=None;self.status.setText(text);self.d.removable.refresh();return')
patch('removable_drives.py',"            if payload['action']=='import':self.d.disk_changed.emit()","            if payload['action'] in ('import','format'):self.d.disk_changed.emit()")
patch('removable_drives.py','            if pending:self.eject_volume(pending)','''            if pending:self.eject_volume(pending)
            pending_format=getattr(self,'pending_format',None);self.pending_format=None
            if pending_format:QTimer.singleShot(0,lambda:self.format_volume(pending_format))''')
patch('removable_drives.py','    def copy(self,action):','''    def format_selected(self):
        volume=self.selected()
        if volume:self.format_volume(volume)

    def format_volume(self,volume):
        if self.job:
            # Let the initial list refresh finish. The subsequent dialog still
            # requires fresh device identity and explicit ERASE confirmation.
            self.pending_format=volume
            self.status.setText('Refreshing before format…')
            return
        record=volume.get('format_record')
        if not record:
            self.status.setText('Formatting is unavailable for this protected, read-only or unsupported volume.')
            return
        current=None
        for i in range(self.tree.topLevelItemCount()):
            info=self.tree.topLevelItem(i).data(0,Qt.UserRole)
            if info.get('format_record')==record:
                current=info;break
        if current is None:
            self.status.setText('The drive changed. Refresh and select it again.');return
        if getattr(self.d.transfers,'worker',None):
            self.status.setText('Wait for file transfers to finish before formatting.');return
        detail=f"{volume['name']} ({record['device']}) · {self.d.format_bytes(record['size'])}"
        filesystems={'FAT — cameras and older devices':'vfat','exFAT — large files, broad compatibility':'exfat','ext4 — Linux only':'ext4'}
        option,ok=QInputDialog.getItem(self,'Format Removable Volume',detail+'\\nChoose the new filesystem:',list(filesystems),0,False)
        if not ok:return
        fs=filesystems[option]
        from removable_format import FILESYSTEMS
        label,ok=QInputDialog.getText(self,'Volume Name',f'New volume label (up to {FILESYSTEMS[fs]} characters):',text='MACAQUE')
        if not ok:return
        confirmation,ok=QInputDialog.getText(self,'PERMANENTLY ERASE VOLUME',
            detail+'\\n\\nALL files on the selected volume will be destroyed, including videos, ROMs and folders.\\n'
            'Other partitions are not changed. Close any open files.\\n\\nType ERASE to confirm:')
        if not ok or confirmation!='ERASE':
            self.status.setText('Format cancelled. No files were changed.');return
        if self.job or getattr(self.d.transfers,'worker',None):
            self.status.setText('A drive operation or file transfer started. Try again after it completes.');return
        self.run({**record,'action':'format','filesystem':fs,'label':label,'confirmation':confirmation})

    def copy(self,action):''')
patch('desktop.py',"""        if not fixed:
            menu.addAction('Safely Eject…',""","""        if not fixed:
            format_action=menu.addAction('Format / Erase…',lambda:self.launch('USB Drives').content.format_volume(volume))
            format_action.setEnabled(bool(volume.get('format_record')))
            menu.addAction('Safely Eject…',""")
print('Guarded UDisks formatting integrated into removable-drive controls.')
