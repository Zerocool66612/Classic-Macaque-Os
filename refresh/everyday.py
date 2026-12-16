"""Extend the verified desktop's existing file, panel and device controls."""
from pathlib import Path
def patch(name,old,new):
    p=Path('desktop',name+'.py')
    s=p.read_text()
    assert s.count(old)==1,(name,old)
    p.write_text(s.replace(old,new))

patch('experience53','    def close(i):\n        if bar.count()==1:return',"""    closed=[]
    def reopen():
        while closed:
            path=closed.pop()
            if path.is_dir():
                new(path)
                return
    def close(i):
        if i<0 or i>=bar.count() or bar.count()==1:return
        closed.append(f.path if i==bar.currentIndex() else bar.tabData(i)[0])
        del closed[:-12]""")
patch('experience53',"    for key,callback in [('Ctrl+T',", """    bar.setContextMenuPolicy(Qt.CustomContextMenu)
    def tab_menu(pos):
        index=bar.tabAt(pos)
        menu=QMenu(bar)
        if index>=0:
            path=f.path if index==bar.currentIndex() else bar.tabData(index)[0]
            menu.addAction('Duplicate Tab',lambda:new(path))
            menu.addAction('Close Tab',lambda:close(index)).setEnabled(bar.count()>1)
        menu.addAction('Reopen Closed Tab',reopen).setEnabled(bool(closed))
        menu.exec(bar.mapToGlobal(pos))
    bar.customContextMenuRequested.connect(tab_menu)
    f.reopen_tab=reopen
    for key,callback in [('Ctrl+Shift+T',reopen),('Ctrl+Shift+Tab',lambda:bar.setCurrentIndex((bar.currentIndex()-1)%bar.count())),('Ctrl+T',""")

patch('file_transfers','from dataclasses import dataclass','''from dataclasses import dataclass
from time import monotonic
from PySide6.QtWidgets import QPushButton
class CopyStopped(Exception):pass''')
patch('file_transfers','    clipboard: tuple | None = None',"""    clipboard: tuple | None = None
    speed: str = ''
    cancelled: bool = False""")
patch('file_transfers','            def report(done, total):',"""            if self.isInterruptionRequested():
                job.cancelled=True
                break
            start=last=monotonic()
            job.speed=''
            def report(done, total):
                nonlocal last
                if self.isInterruptionRequested():raise CopyStopped()
                now=monotonic()
                if now-last<0.15 and done<total:return
                last=now
                rate=done/max(.001,now-start)
                if rate:
                    seconds=max(0,round((total-done)/rate))
                    job.speed=f'Item {index+1}/{len(job.paths)} · {rate/1048576:.2f} MiB/s · {seconds//60}m {seconds%60}s left on this item'""")
patch('file_transfers','            except (OSError, ValueError) as error:',"""            except CopyStopped:
                job.cancelled=True
                break
            except (OSError, ValueError) as error:""")
patch('file_transfers',"        job.status = 'Finished' if", """        job.speed=''
        job.status = 'Cancelled' if job.cancelled else 'Finished' if""")
patch('file_transfers','        if not worker.errors:',"""        if job.cancelled:
            job.details='Already completed items were kept. '+job.details
        if not worker.errors and not job.cancelled:""")
patch('file_transfers',"self.desktop.notify('Transfer finished',","self.desktop.notify('Transfer cancelled' if job.cancelled else 'Transfer finished',")
patch('file_transfers','        self.rows.currentItemChanged.connect',"""        self.cancel_button=QPushButton('Cancel selected transfer')
        self.cancel_button.clicked.connect(self.cancel_selected)
        layout.addWidget(self.cancel_button)
        self.rows.currentItemChanged.connect""")
patch('file_transfers','            row.setToolTip(2, job.details)',"""            row.setToolTip(2, job.speed or job.details)
            if self.rows.currentItem() is None and job.status in ('Copying','Moving','Queued'):
                self.rows.setCurrentItem(row)""")
patch('file_transfers','    def show_details(self, current, previous=None):',"""    def cancel_selected(self):
        for job in self.transfers.jobs:
            if self.widgets[id(job)][0] is not self.rows.currentItem():continue
            if job.status=='Queued':
                job.cancelled=True
                job.status='Cancelled'
            elif self.transfers.worker and self.transfers.worker.transfer is job:
                self.transfers.worker.requestInterruption()
                job.status='Stopping…'
            self.transfers.changed.emit()
            return

    def show_details(self, current, previous=None):
        self.cancel_button.setEnabled(bool(current and current.text(2) in ('Copying','Moving','Queued')))""")

patch('desktop',"menu.addAction('Clean Up Desktop',self.clean_up_icons);","menu.addAction('Clean Up Desktop',self.clean_up_icons);self.grid_menu(menu);")
patch('desktop','    def clean_up_icons(self):',"""    def grid_menu(self,menu):
        snap=menu.addAction('Snap to Grid')
        snap.setCheckable(True)
        snap.setChecked(bool(self.state.get('snap_icons')))
        snap.toggled.connect(lambda value:self.set_preference('snap_icons',value))
        sub=menu.addMenu('Arrange Desktop Files')
        for label in ('Name','Kind','Last Modified'):
            sub.addAction(label,lambda checked=False,key=label:self.sort_desktop(key))

    def sort_desktop(self,key):
        from PySide6.QtCore import QRect
        positions=self.state.setdefault('icon_positions',{})
        def order(b):
            path=Path(b.property('filePath') or b.text())
            name=path.name.casefold()
            if key=='Kind':return (path.suffix.casefold(),name)
            if key=='Last Modified':
                try:return (-path.lstat().st_mtime,name)
                except OSError:return (0,name)
            return name
        gap=self.state.get('gap53',0)
        step=self.state.get('icon53',48)+50+gap
        top=58 if self.state.get('desk_card') else 15
        occupied={}
        for b in sorted(self.desktop_extras,key=order):
            surface=b.parentWidget()
            used=occupied.setdefault(surface,[x.geometry() for x in self.icons if x.parentWidget() is surface])
            slots=(QRect(x,y,b.width(),b.height()) for x in range(15,surface.width()-b.width()+1,130+gap)
                   for y in range(top,surface.height()-b.height()+1,step))
            slot=next((r for r in slots if not any(r.intersects(o) for o in used)),None)
            if slot is None:continue
            used.append(slot)
            b.move(slot.topLeft())
            positions[b.property('iconKey')]=[b.x(),b.y()]
        self.persist()

    def clean_up_icons(self):""")
patch('mouse_tools',"if self.d.state.get('snap_icons',False):self.move(round(self.x()/20)*20,round(self.y()/20)*20)","""if self.d.state.get('snap_icons',False):
                from everyday_ui import snap
                self.move(*snap(self.d,self,self.x(),self.y()))""")
patch('secondary_display','        button.move(x,y);button.show()\n        self.desktop.state',"""        from everyday_ui import snap
        x,y=snap(self.desktop,button,x,y)
        button.move(x,y);button.show()
        self.desktop.state""")
patch('secondary_display','                button.move(x,y);button.show()\n                key=',"""                from everyday_ui import snap
                x,y=snap(self.desktop,button,x,y)
                button.move(x,y);button.show()
                key=""")
patch('modern_desktop',"        if sound:self.play_sound('notification')","        if sound and not self.state.get('do_not_disturb',False):self.play_sound('notification')")
patch('modern_desktop','layout.addWidget(self.items);b=QPushButton(\'Clear activity\')',"""self.search=QLineEdit();self.search.setPlaceholderText('Search notification history…');layout.addWidget(self.search);self.search.textChanged.connect(lambda:self.refresh());layout.addWidget(self.items);b=QPushButton('Clear activity')""")
patch('modern_desktop',"        if not self.items.count():self.items.addItem('You are all caught up.')","""        query=self.search.text().strip().casefold()
        for i in range(self.items.count()):
            row=self.items.item(i)
            row.setHidden(query not in row.text().casefold())
        if query and all(self.items.item(i).isHidden() for i in range(self.items.count())):self.items.addItem('No matching notifications.')
        elif not self.items.count():self.items.addItem('You are all caught up.')""")
patch('reliability_backend',"devices.append({'path':str(path),'name':str(d.get('Alias',d.get('Name','Bluetooth device')))","""devices.append({'path':str(path),'battery':int(values['org.bluez.Battery1']['Percentage']) if 'Percentage' in values.get('org.bluez.Battery1',{}) else None,'name':str(d.get('Alias',d.get('Name','Bluetooth device')))""")
patch('reliability_panels',"else ' · nearby'));row.setData", """else ' · nearby')+(f" · Battery {item['battery']}%" if item.get('battery') is not None else ''));row.setData""")

Path('desktop/everyday_ui.py').write_text('''from pathlib import Path
from time import monotonic
from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QPushButton

def snap(d,b,x,y):
    if not d.state.get('snap_icons'):return x,y
    gap=d.state.get('gap53',0)
    def coord(v,start,step,limit):
        return max(0,min(limit,start+round((v-start)/step)*step))
    return (coord(x,15,130+gap,b.parentWidget().width()-b.width()),
            coord(y,58 if d.state.get('desk_card') else 15,d.state.get('icon53',48)+50+gap,b.parentWidget().height()-b.height()))

def gpu():
    for sensor in Path('/sys/class/drm').glob('card[0-9]*/device/hwmon/hwmon*/temp1_input'):
        try:return str(round(int(sensor.read_text())/1000))+'°C'
        except (ValueError,OSError):continue
    return '—'

class Meters(QPushButton):
    def __init__(self,panel):
        super().__init__(panel.canvas)
        self.d=panel.d
        self.previous=None
        self.clicked.connect(lambda:self.d.launch('System Monitor'))
        self.timer=QTimer(self)
        self.timer.timeout.connect(self.sample)
        self.hide()

    def fit(self,strip):
        available=self.parentWidget().width()-strip.width()
        keys=[key for key in ('CPU','RAM','GPU','Net') if self.d.state.get('meter_'+key)]
        if not keys or available<70 or strip.width()<60:
            self.timer.stop()
            self.hide()
            return 0
        width=min(available,sum({'CPU':84,'RAM':88,'GPU':89,'Net':138}[k] for k in keys)+12)
        self.setGeometry(strip.width(),0,width,strip.height())
        if not self.timer.isActive() or keys!=self.keys:
            self.keys=keys
            self.sample()
            self.timer.start(2000)
        self.show()
        return width

    def sample(self):
        values=dict.fromkeys(self.keys,'—')
        try:
            now=monotonic()
            stats=list(map(int,Path('/proc/stat').read_text().splitlines()[0].split()[1:9]))
            total,idle=sum(stats),sum(stats[3:5])
            rows=[line.split(':',1)[1].split() for line in Path('/proc/net/dev').read_text().splitlines()[2:] if line.split(':')[0].strip()!='lo']
            traffic=sum(int(r[0])+int(r[8]) for r in rows)
            if self.previous:
                t,c,i,n=self.previous
                if total>c:values['CPU']=f'{max(0,min(100,round(100*(1-(idle-i)/(total-c)))))}%'
                rate=max(0,traffic-n)/max(.01,now-t)/1024
                values['Net']=f'{rate/1024:.1f} MiB/s' if rate>=1024 else f'{rate:.0f} KiB/s'
            self.previous=now,total,idle,traffic
            mem={r.split(':')[0]:int(r.split()[1]) for r in Path('/proc/meminfo').read_text().splitlines()}
            values['RAM']=str(round(100*(1-mem['MemAvailable']/mem['MemTotal'])))+'%'
        except (OSError,ValueError,IndexError,KeyError,ZeroDivisionError):pass
        if 'GPU' in self.keys:values['GPU']=gpu()
        parts=[k+' '+values[k] for k in self.keys]
        self.setToolTip(' · '.join(parts)+' — Open System Monitor')
        while len(parts)>1 and self.fontMetrics().horizontalAdvance('  '.join(parts))+18>self.width():parts.pop()
        self.setText('  '.join(parts))
''')
patch('panels','    form.addRow(reset)',"""    form.addRow(reset)
    from PySide6.QtWidgets import QCheckBox,QHBoxLayout
    meters=QHBoxLayout()
    for key in ('CPU','RAM','GPU','Net'):
        check=QCheckBox({'GPU':'GPU °C','Net':'Network'}.get(key,key))
        check.setChecked(bool(d.state.get('meter_'+key)))
        check.toggled.connect(lambda value,k=key:d.set_preference('meter_'+k,value))
        meters.addWidget(check)
    form.addRow('Strip meters',meters)""")
patch('panels','        self.setFixedSize(w.width(),shown)','''        extra=0
        if not self.top:
            if not hasattr(self,'meters'):
                from everyday_ui import Meters
                self.meters=Meters(self)
            extra=self.meters.fit(w)
        self.setFixedSize(w.width()+extra,shown)''')
p=Path('desktop/panels.py')
s=p.read_text()
block=s[s.index('        extra=0'):s.index('        self.setFixedSize(w.width()+extra')]
s=s.replace(block,'').replace('        zone=height if self.top',block+'''            left=min(left,max(0,self.canvas.width()-w.width()-extra))
        zone=height if self.top''')
p.write_text(s)
patch('panels',"if key in ('menu_hide','strip_hide','compact_bar','text_size'):", "if key.startswith('meter_') or key in ('menu_hide','strip_hide','compact_bar','text_size'):")
patch('test_panels','clicked=[]',"""d.set_preference('meter_CPU',True)
p.update()
assert p.strip.width()>230 and p.strip.meters.isVisible()
d.set_preference('meter_CPU',False)
p.update()
assert p.strip.width()==230 and not p.strip.meters.isVisible()
clicked=[]""")
# Stop large folder scans before creating a staged destination.
patch('model','        def size(path):\n            mode = path.lstat().st_mode',"""        def size(path):
            check=getattr(progress,'check_cancel',None)
            if check:check()
            mode = path.lstat().st_mode""")
patch('file_transfers','            try:\n                if job.copy:',"""            def check_cancel():
                if self.isInterruptionRequested():raise CopyStopped()
            report.check_cancel=check_cancel
            try:
                if job.copy:""")
patch('file_transfers',"            if self.rows.currentItem() is None and job.status in ('Copying','Moving','Queued'):", """            if job.status in ('Copying','Moving') and (self.rows.currentItem() is None or self.rows.currentItem().text(2) not in ('Copying','Moving','Queued','Stopping…')):""")
patch('test_reliability',"   with self.assertRaisesRegex(ValueError,'Pair this device'):", """   for level in (0,74,100):
    objects['/org/bluez/hci0/dev_1']['org.bluez.Battery1']={'Percentage':level}
    self.assertEqual(hardware.bluetooth({'action':'bluetooth-status'})['devices'][0]['battery'],level)
   with self.assertRaisesRegex(ValueError,'Pair this device'):""")
