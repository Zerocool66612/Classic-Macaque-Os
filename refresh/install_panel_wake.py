"""Restore existing panel surfaces after the outputs and session return."""
from pathlib import Path
import xml.etree.ElementTree as ET
def edit(file,old,new):
    p=Path('desktop')/file
    text=p.read_text()
    assert text.count(old)==1,(file,old)
    p.write_text(text.replace(old,new))

edit('session_control.py',"ACTIONS=('terminal',","ACTIONS=('restore-panels','terminal',")
edit('session_control.py',"                    if action.startswith('local:'):", """                    if action=='restore-panels':
                        panels=getattr(desktop,'panels',None)
                        if panels:panels.schedule_restore()
                        return
                    if action.startswith('local:'):""")
edit('labwc-rc.xml','</keyboard>','<keybind key="W-C-p"><action name="Execute" command="/usr/local/bin/macaque-action restore-panels" /></keybind>\n </keyboard>')
edit('wayland_power.py','    if gaming:return args','''    wake="wlopm --on '*' ; /usr/local/bin/macaque-action restore-panels"
    args[-1]=wake
    if gaming:return args''')
edit('wayland_power.py', ''''resume',"wlopm --on '*'"]''',"'resume',wake]")
edit('panels.py','class Panels:', '''def locker_running():
    # This is only a scheduling hint. The compositor owns session locking.
    import os
    try:
        with os.scandir('/proc') as entries:
            for entry in entries:
                if not entry.name.isdecimal():continue
                try:
                    if entry.stat().st_uid!=os.getuid():continue
                    if (Path(entry.path)/'comm').read_bytes().strip() in (b'gtklock',b'swaylock'):
                        return True
                except OSError:continue
    except OSError:pass
    return False

class Panels:''')
edit('panels.py','        self.timer=QTimer(d)','''        self.stopped=False
        self.restore_timer=QTimer(d)
        self.restore_timer.setSingleShot(True)
        self.restore_timer.timeout.connect(self.restore)
        self.attempt=0
        self.missing=0
        self.tracked_screen=None
        self.timer=QTimer(d)''')
edit('panels.py','        QApplication.instance().aboutToQuit.connect(self.stop)','''        app=QApplication.instance()
        app.screenAdded.connect(self.schedule_restore)
        app.screenRemoved.connect(self.schedule_restore)
        app.primaryScreenChanged.connect(self.schedule_restore)
        app.aboutToQuit.connect(self.stop)''')
edit('panels.py','    def tick(self):\n        self.update()', '''    def schedule_restore(self,*args):
        if self.stopped or not isValid(self.d) or self.d.quitting:return
        self.attempt=0
        self.restore_timer.start(550)

    def restore(self):
        if self.stopped or not isValid(self.d) or self.d.quitting:return
        if not self.d.isVisible() or not self.d.screen() or locker_running() or QApplication.activePopupWidget():
            self.restore_timer.start(1000)
            return
        if self.d.isMinimized():self.d.showMaximized()
        self.attempt+=1
        self.missing=0
        # Wayland may have discarded either surface while Qt still reports visible.
        for host in (self.menu,self.strip):
            host.anim.stop()
            host.hide_timer.stop()
            host.reveal.stop()
            host.hide()
            host.last=None
            host.progress=1.
            host.opened=True
            host.canvas.show()
        self.update()
        for host in (self.menu,self.strip):
            if host.isVisible():
                host.update()
                host.windowHandle().requestUpdate()
        if self.query.state()!=QProcess.NotRunning:self.query.kill()
        if self.timer.isActive():self.timer.start(650)

    def tick(self):
        if self.stopped or not isValid(self.d) or self.d.quitting:return
        self.update()
        screen=self.d.screen()
        if screen and screen is not self.tracked_screen:
            if self.tracked_screen and isValid(self.tracked_screen):
                try:self.tracked_screen.geometryChanged.disconnect(self.schedule_restore)
                except (RuntimeError,TypeError):pass
            self.tracked_screen=screen
            screen.geometryChanged.connect(self.schedule_restore)
        if not self.restore_timer.isActive() and not self.full and self.d.isVisible():
            missing=any(h.isVisible() and not h.windowHandle().isExposed() for h in (self.menu,self.strip))
            self.missing=self.missing+1 if missing else 0
            if not missing:self.attempt=0
            if self.missing>=5 and self.attempt<2:self.restore_timer.start(250)''')
edit('panels.py','    def stop(self):\n        self.timer.stop()', '''    def stop(self):
        self.stopped=True
        self.restore_timer.stop()
        self.timer.stop()''')
edit('panels.py','        if not isValid(self.d) or self.d.quitting:return\n        self.menu.refresh', '        if self.stopped or not isValid(self.d) or self.d.quitting or not self.d.screen():return\n        self.menu.refresh')
edit('test_panels.py','clicked=[]',"""# Simulate two lock/unlock cycles, including two wake signals for one unlock.
for cycle in range(2):
    p.menu.hide()
    p.strip.hide()
    with patch('panels.locker_running',return_value=True):
        p.restore()
        assert p.restore_timer.isActive() and not p.menu.isVisible() and not p.strip.isVisible()
    with patch('panels.locker_running',return_value=False):
        p.schedule_restore()
        p.schedule_restore()
        QTest.qWait(850)
    assert p.menu.windowHandle().isExposed() and p.strip.windowHandle().isExposed()
    assert p.strip.last[:2]==(48,130) and p.menu.height()==27
    assert p.strip.childAt(55,15) is d.strip
clicked=[]""")
edit('test_wayland.py',"assert decode_action(b'terminal\\n')=='terminal'", """assert decode_action(b'terminal\\n')=='terminal'
assert decode_action(b'restore-panels\\n')=='restore-panels'
assert sum('restore-panels' in part for part in bat)==2
assert sum('restore-panels' in part for part in ac)==1""")
assert ET.parse('desktop/labwc-rc.xml').find("keyboard/keybind[@key='W-C-p']/action").get('command').endswith('restore-panels')
