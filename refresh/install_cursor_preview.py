"""Apply cursor preview and activation fixes after the verified 0.55.29 refresh."""
from pathlib import Path
import sys

root=Path(sys.argv[1]) if len(sys.argv)>1 else Path('desktop')

def replace(s,old,new):
    assert s.count(old)==1, old
    return s.replace(old,new,1)

def update(name,transform):
    p=root/name
    s=transform(p.read_text())
    compile(s,str(p),'exec')
    p.write_text(s)

def mouse(s):
    s=replace(s,'class BeachballAnimator:', '''BUSY_STYLES=('Rainbow Beachball','Classic Wristwatch','Retro Hourglass')


def busy_cursor_frame(angle,style):
    return retro_busy_frame(angle,style) if style in BUSY_STYLES[1:] else beachball_frame(angle)


class BusyCursorPreview(QLabel):
    """A visible sample and a genuine local cursor, without global overrides."""
    def __init__(self,parent=None):
        super().__init__(parent)
        self.setFixedSize(40,40)
        self.setAlignment(Qt.AlignCenter)
        self.setToolTip('Hover here to see the selected animated busy cursor')
        self.angle=0
        self.timer=QTimer(self)
        self.timer.setInterval(110)
        self.timer.timeout.connect(self.tick)
        self.tick()

    def tick(self):
        self.angle=(self.angle+24)%360
        style=QApplication.instance().property('macaqueBusyStyle') or BUSY_STYLES[0]
        cursor=busy_cursor_frame(self.angle,style)
        self.setPixmap(cursor.pixmap())
        self.setCursor(cursor)

    def showEvent(self,event):
        super().showEvent(event)
        self.tick()
        self.timer.start()

    def hideEvent(self,event):
        self.timer.stop()
        self.unsetCursor()
        super().hideEvent(event)


class BeachballAnimator:''')
    s=replace(s,'if not self.active and current.shape()!=Qt.WaitCursor:return','if not self.active and current.shape() not in (Qt.WaitCursor,Qt.BusyCursor):return')
    s=replace(s,"cursor=retro_busy_frame(self.angle,style) if style in ('Classic Wristwatch','Retro Hourglass') else beachball_frame(self.angle);self.last_key=cursor.pixmap().cacheKey()","cursor=busy_cursor_frame(self.angle,style);self.last_key=cursor.pixmap().cacheKey()")
    start=s.index("        layout.addWidget(QLabel('Pointer style'))")
    end=s.index("        for key,title,default",start)
    s=s[:start]+'''        pointer_row=QHBoxLayout()
        pointer_row.addWidget(QLabel('Pointer style'))
        self.pointer=QComboBox()
        self.pointer.addItems(['System Default','Classic Arrow'])
        normal=d.state.get('mouse_style','System Default')
        self.pointer.setCurrentText(normal if normal in ('System Default','Classic Arrow') else 'System Default')
        self.pointer.currentTextChanged.connect(lambda value:self.save('mouse_style',value))
        pointer_row.addWidget(self.pointer,1)
        self.pointer_sample=QLabel('Hover here')
        self.pointer_sample.setAlignment(Qt.AlignCenter)
        self.pointer_sample.setMinimumWidth(85)
        pointer_row.addWidget(self.pointer_sample)
        layout.addLayout(pointer_row)

        busy_row=QHBoxLayout()
        busy_row.addWidget(QLabel('Busy cursor'))
        self.busy=QComboBox()
        self.busy.addItems(BUSY_STYLES)
        self.busy.setCurrentText(d.state.get('busy_style',BUSY_STYLES[0]))
        self.busy.currentTextChanged.connect(lambda value:self.save('busy_style',value))
        busy_row.addWidget(self.busy,1)
        self.busy_sample=BusyCursorPreview(self)
        busy_row.addWidget(self.busy_sample)
        layout.addLayout(busy_row)
        hint=QLabel('The animated sample shows the busy cursor. Hover over it to test the actual pointer. Busy cursors appear during supported loading and transfer activity.')
        hint.setWordWrap(True)
        layout.addWidget(hint)
        self.refresh_samples()
'''+s[end:]
    s=replace(s,'    def save(self,key,value):self.d.state[key]=value;self.d.apply_mouse();self.d.persist()', '''    def refresh_samples(self):
        self.pointer_sample.setCursor(mouse_cursor(self.pointer.currentText()))
        self.busy_sample.tick()

    def save(self,key,value):
        self.d.state[key]=value
        self.d.apply_mouse()
        self.refresh_samples()
        self.d.persist()''')
    return s

def desktop(s):
    s=replace(s,'''        self.setCursor(mouse_cursor(self.state.get('mouse_style','System Default')))
        if self.state.get('mouse_style') in ('Rainbow Wheel','Mac OS X Beachball (Busy)') and not hasattr(self,'beachball_animator'):
            from mouse_tools import BeachballAnimator
            self.beachball_animator=BeachballAnimator(QApplication.instance())''','''        cursor=mouse_cursor(self.state.get('mouse_style','System Default'))
        self.setCursor(cursor)
        # Native Wayland app windows are top-level, not children of the desktop.
        area=getattr(self,'area',None)
        if area is not None:
            for window in area.subWindowList():window.setCursor(cursor)
        app=QApplication.instance()
        if not hasattr(app,'macaque_busy_animator'):
            from mouse_tools import BeachballAnimator
            app.macaque_busy_animator=BeachballAnimator(app)
        self.beachball_animator=app.macaque_busy_animator''')
    s=replace(s,"        self.show();d.area.setActiveSubWindow(self)","        from mouse_tools import mouse_cursor\n        self.setCursor(mouse_cursor(d.state.get('mouse_style','System Default')))\n        self.show();d.area.setActiveSubWindow(self)")
    s=replace(s,"'Mouse':(MousePreferences,(550,540))","'Mouse':(MousePreferences,(590,610))")
    return s

def browser(s):
    s=replace(s,'self.status.setWordWrap(True);layout.addWidget(self.status);footer=', '''self.status.setWordWrap(True);status_row=QHBoxLayout();layout.addLayout(status_row)
        from mouse_tools import BusyCursorPreview
        self.busy_preview=BusyCursorPreview(self);self.busy_preview.hide()
        status_row.addWidget(self.busy_preview);status_row.addWidget(self.status,1);footer=''')
    s=replace(s,'view.loadFinished.connect(lambda ok,v=view:self.loaded(v,ok))','''view.loadFinished.connect(lambda ok,v=view:self.loaded(v,ok))
        view.loadStarted.connect(lambda v=view:self.set_page_busy(v,True))
        view.loadFinished.connect(lambda ok,v=view:self.set_page_busy(v,False))''')
    s=replace(s,'    def current_changed(self,index):\n        view=self.tabs.widget(index)', '''    def set_page_busy(self,view,busy):
        view.setProperty('macaquePageLoading',bool(busy))
        self.refresh_page_busy()

    def refresh_page_busy(self):
        view=self.tabs.currentWidget()
        self.busy_preview.setVisible(view is not None and view.property('macaquePageLoading') is True)

    def current_changed(self,index):
        view=self.tabs.widget(index)
        self.refresh_page_busy()''')
    return s

def transfers(s):
    s=replace(s,'        layout = QVBoxLayout(self)\n        self.rows', '''        layout = QVBoxLayout(self)
        from mouse_tools import BusyCursorPreview
        self.busy_preview=BusyCursorPreview(self)
        layout.addWidget(self.busy_preview,0,Qt.AlignHCenter)
        self.busy_preview.hide()
        self.rows''')
    s=replace(s,'        jobs = self.transfers.jobs\n        visible', '''        jobs = self.transfers.jobs
        self.busy_preview.setVisible(any(job.status in ('Queued','Copying','Moving') for job in jobs))
        visible''')
    return s

for name,transform in [('mouse_tools.py',mouse),('desktop.py',desktop),('browser_app.py',browser),('file_transfers.py',transfers)]:
    update(name,transform)
