"""Apply 0.55 refinements to the verified desktop."""
from pathlib import Path
import struct,zlib
root=Path('desktop')
def change(name,old,new):
    path=root/(name+'.py')
    data=path.read_text()
    assert data.count(old)==1,(name,old)
    path.write_text(data.replace(old,new))

# Draw tiny pixel glyphs at build time so the theme needs no SVG plugin.
def png(name,rows):
    def chunk(tag,data):
        return struct.pack('>I',len(data))+tag+data+struct.pack('>I',zlib.crc32(tag+data))
    palette={'.':bytes(4),'#':bytes.fromhex('171717ff'),'+':bytes.fromhex('ffffffff'),'-':bytes.fromhex('686868ff')}
    raw=b''.join(b'\0'+b''.join(palette[x] for x in row) for row in rows)
    header=struct.pack('>IIBBBBB',len(rows[0]),len(rows),8,6,0,0,0)
    (root/(name+'.png')).write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',header)+chunk(b'IDAT',zlib.compress(raw))+chunk(b'IEND',b''))
arrow=['.........','....#....','...###...','..#####..','.#######.','....#....','....#....','....#....','.........']
for name in ['up','right','down','left']:
    png('platinum-'+name,arrow)
    arrow=list(zip(*arrow[::-1]))
grip=['--------','++++++++']*3
png('grip-v',grip)
png('grip-h',list(zip(*grip)))
css="""
 QScrollBar:vertical {width:16px;margin:16px 0;background:#aaa;border:1px solid #333;}
 QScrollBar:horizontal {height:16px;margin:0 16px;background:#aaa;border:1px solid #333;}
 QScrollBar::handle,QScrollBar::add-line,QScrollBar::sub-line {
   background-color:#d4d4d4;border-top:2px solid #fff;border-left:2px solid #fff;
   border-bottom:2px solid #555;border-right:2px solid #555;}
 QScrollBar::handle:vertical {min-height:24px;background-image:url(@/grip-v.png);background-position:center;background-repeat:no-repeat;}
 QScrollBar::handle:horizontal {min-width:24px;background-image:url(@/grip-h.png);background-position:center;background-repeat:no-repeat;}
 QScrollBar::sub-line:vertical {height:16px;subcontrol-origin:margin;subcontrol-position:top;}
 QScrollBar::add-line:vertical {height:16px;subcontrol-origin:margin;subcontrol-position:bottom;}
 QScrollBar::sub-line:horizontal {width:16px;subcontrol-origin:margin;subcontrol-position:left;}
 QScrollBar::add-line:horizontal {width:16px;subcontrol-origin:margin;subcontrol-position:right;}
 QScrollBar::handle:pressed,QScrollBar::add-line:pressed,QScrollBar::sub-line:pressed {
   background-color:#999;border-top:2px solid #555;border-left:2px solid #555;border-bottom:2px solid white;border-right:2px solid white;}
 QScrollBar::add-page,QScrollBar::sub-page {background:transparent;}
"""
for direction in ['up','right','down','left']:
    css+=' QScrollBar::'+direction+'-arrow {image:url(@/platinum-'+direction+'.png);width:9px;height:9px;}\n'
change('theme',"def stylesheet(mode,accent='#a9d7ff'):",'''def stylesheet(mode,accent='#a9d7ff'):
 from pathlib import Path
 base=_base_style(mode,accent)
 if mode!='classic':return base
 return base[:base.index(' QScrollBar:vertical')]+'''+repr(css)+'''.replace('@/',Path(__file__).resolve().parent.as_posix()+'/')+base[base.index(' QProgressBar {',base.index(' QScrollBar:vertical')):]

def _base_style(mode,accent='#a9d7ff'):''')

# Restart only a crashed desktop process, once per session.
change('wayland_session','            def stopped(*_):','''            stopping=False
            def stopped(*_):
                nonlocal stopping
                stopping=True''')
change('wayland_session','            code=desktop.wait()',"""            code=desktop.wait()
            if code and not stopping and not safe and '--preview' not in sys.argv and code not in (-signal.SIGTERM,-signal.SIGINT,-signal.SIGHUP):
                log.write(b'Desktop exited unexpectedly. Retrying once.\\n')
                desktop=subprocess.Popen([sys.executable,str(ROOT/'desktop.py')],env=env,stdout=log,stderr=log)
                children.append(desktop)
                if stopping:desktop.terminate()
                code=desktop.wait()""")
change('panels','allowed=self.d.isVisible()', 'allowed=not self.game_full and self.d.isVisible()')
change('test_panels','    assert p.menu.last[2:]==(-1,False)', '''    assert not p.menu.isVisible() and not p.strip.isVisible()
    assert p.menu.last[2:]==(-1,False)''')
change('test_panels','    assert p.menu.last[2:]==(27,True)', '''    assert p.menu.isVisible() and p.strip.isVisible()
    assert p.menu.last[2:]==(27,True)''')
change('session_control',"ACTIONS=('restore-panels',","ACTIONS=('classic-search','restore-panels',")
change('session_control',"                    if action=='restore-panels':","""                    if action=='classic-search':
                        desktop.raise_()
                        desktop.activateWindow()
                        search=desktop.launch_palette().content
                        search.scope.setCurrentIndex(0)
                        search.kind.setCurrentIndex(0)
                        search.input.selectAll()
                        search.input.setFocus()
                        return
                    if action=='restore-panels':""")
rc=root/'labwc-rc.xml'
rc.write_text(rc.read_text().replace('</keyboard>','<keybind key="W-space"><action name="Execute" command="/usr/local/bin/macaque-action classic-search" /></keybind>\n </keyboard>'))
change('classic_search','from model import APP_NAMES','from model import APP_NAMES,CONTROL_PANELS')
change('classic_search','for name in APP_NAMES:',"""for name in dict.fromkeys([*CONTROL_PANELS,*APP_NAMES]):""")
change('classic_search',"if query in name.casefold():self.add(name,", """if query in (name+' '+{'Battery & Power':'sleep lock gaming','Appearance':'theme wallpaper colors','Software Update':'rollback restore updates','Display':'monitor resolution','Sound':'audio volume','Mouse':'pointer speed'}.get(name,'')).casefold():self.add(name,'Control panel' if name in CONTROL_PANELS else """)
change('classic_search','Find apps, files and folders · choose a search location below.', 'Windows + Space   ·   Apps, settings and files   ·   Try “sleep” or “theme”')
change('update_panel',"'Roll Back Saved Desktop…'","'Restore Desktop…'")
change('update_panel','self.rollback_list.hide();v.addWidget(self.rollback_list)',"""self.rollback_list.hide();v.addWidget(self.rollback_list)
        self.rollback_list.currentItemChanged.connect(self.describe_restore)""")
change('update_panel','    def rollback(self):',"""        self.describe_restore(self.rollback_list.currentItem())
    def describe_restore(self,row,*args):
        if row is None:return
        data=row.data(Qt.UserRole)
        self.status.setText('Restore desktop '+data['version']+' · Your files, preferences and Debian packages will stay in place. Select Restore Desktop to review and confirm.')
        row.setToolTip('Saved package SHA-256 · '+data.get('sha256',''))
    def rollback(self):""")
change('update_panel','        for item in self.saved:',"""        import re
        for item in sorted(self.saved,key=lambda x:tuple(map(int,re.findall(r'\\d+',x['version']))),reverse=True):""")
change('applications',"""        if len(paths) == 1:
            preview(self.d, paths[0])""","""        if len(paths) == 1:
            preview(self.d, paths[0])
        elif paths:
            from file_actions import PreviewSelection
            files=[path for path in paths if path.is_file()]
            if files:
                self.d.window('Quick Preview',PreviewSelection(files),(780,640))""")
with (root/'file_actions.py').open('a') as f:
    f.write("""

class PreviewSelection(QWidget):
    app_name='Quick Preview'
    def __init__(self,paths):
        super().__init__()
        from PySide6.QtWidgets import QHBoxLayout
        from PySide6.QtGui import QShortcut,QKeySequence
        self.paths=paths
        self.index=0
        self.page=None
        self.box=QVBoxLayout(self)
        row=QHBoxLayout()
        self.box.addLayout(row)
        self.caption=QLabel()
        self.caption.setTextFormat(Qt.PlainText)
        self.caption.setWordWrap(True)
        row.addWidget(self.caption,1)
        for title,key,step in [('‹ Previous','Left',-1),('Next ›','Right',1)]:
            button=QPushButton(title)
            row.addWidget(button)
            button.clicked.connect(lambda checked=False,n=step:self.move(n))
            shortcut=QShortcut(QKeySequence(key),self)
            shortcut.setContext(Qt.WidgetWithChildrenShortcut)
            shortcut.activated.connect(lambda n=step:self.move(n))
        self.move(0)

    def move(self,step):
        if self.page is not None:
            self.can_close()
            self.box.removeWidget(self.page)
            self.page.hide()
            self.page.deleteLater()
        self.index=(self.index+step)%len(self.paths)
        path=self.paths[self.index]
        self.caption.setText(f'{self.index+1} of {len(self.paths)}   ·   {path.name}')
        try:
            self.page=QuickPreview(path,document_type(path))
        except (OSError,ValueError,ImportError) as error:
            self.page=QLabel()
            self.page.setTextFormat(Qt.PlainText)
            self.page.setText(str(error))
            self.page.setWordWrap(True)
        self.box.addWidget(self.page,1)

    def can_close(self):
        if isinstance(self.page,QuickPreview):self.page.can_close()
        return True
""")
