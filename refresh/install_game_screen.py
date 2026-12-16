from pathlib import Path
import shutil,sys,tempfile,os
from unittest.mock import patch
import xml.etree.ElementTree as ET
root=Path('desktop')
shutil.copyfile('refresh/game_screen.py',root/'game_screen.py')
def edit(file,old,new):
    p=root/file
    s=p.read_text()
    assert s.count(old)==1,(file,old)
    p.write_text(s.replace(old,new))
edit('wayland_power.py','    active=None','    from game_screen import Session\n    screen=Session()\n    active=None')
edit('wayland_power.py','            active=candidate','            active=candidate\n            screen.update(active)')
edit('wayland_power.py','    finally:\n        games.release','    finally:\n        screen.update(None)\n        games.release')
edit('power_panel.py','        v.addWidget(gaming)','''        v.addWidget(gaming)
        import game_screen
        fullscreen=QCheckBox('Start recognized Steam games in fullscreen')
        fullscreen.setToolTip('Gaming Mode must be enabled. Press Super+F11 to toggle the focused window.')
        fullscreen.setChecked(not game_screen.opt_out().exists())
        fullscreen.setEnabled(gaming.isChecked())
        gaming.toggled.connect(fullscreen.setEnabled)
        fullscreen.toggled.connect(game_screen.enable)
        v.addWidget(fullscreen)''')
edit('labwc-rc.xml','</keyboard>','<keybind key="W-F11"><action name="ToggleFullscreen" /></keybind>\n </keyboard>')
edit('panels.py','        self.overlay=self.top or mode==\'Never\'','''        import game_screen
        self.game_full=full and game_screen.active()
        self.overlay=(self.top or mode=='Never') and not self.game_full''')
edit('panels.py','zone=height if self.top and not self.auto else -1',"zone=height if self.top and not self.auto and not getattr(self,'game_full',False) else -1")
edit('panels.py',"'state:fullscreen','state:unminimized'","'state:fullscreen','state:active'")
edit('test_panels.py','clicked=[]',"""from unittest.mock import patch
with patch('game_screen.active',return_value=True):
    p.full=True
    p.update()
    assert p.menu.last[2:]==(-1,False) and not p.strip.last[3]
    p.full=False
    p.update()
    assert p.menu.last[2:]==(27,True) and p.strip.last[3]
    assert p.strip.last[:2]==(48,130)
clicked=[]""")
sys.path.insert(0,str(root.resolve()))
import game_screen as game
assert ET.parse(root/'labwc-rc.xml').find("keyboard/keybind[@key='W-F11']/action").get('name')=='ToggleFullscreen'
with tempfile.TemporaryDirectory() as tmp,patch.dict(os.environ,{'XDG_RUNTIME_DIR':tmp,'XDG_CONFIG_HOME':tmp,'WAYLAND_DISPLAY':'test'}):
    d=Path(tmp)
    (d/'environ').write_bytes(b'SteamAppId=12345\0')
    assert game.app_id(d)=='steam_app_12345'
    calls=[]
    def request(action,app,*states):
        calls.append((action,app,states))
        return 'fullscreen' not in states
    with patch('game_screen.matches',request):
        s=game.Session()
        for _ in range(6):s.update(d)
        assert game.active()
        assert [x for x in calls if x[0]=='fullscreen']==[('fullscreen','steam_app_12345',('active','unfullscreen'))]
        s.update(None)
        assert not game.active()
        calls.clear()
        game.enable(False)
        s.update(d)
        assert not calls
        game.enable(True)
        (d/'environ').write_bytes(b'SteamAppId=753\0')
        assert game.app_id(d) is None
print('PASS: Steam fullscreen targeting, manual override, panel state and preferences')
edit('test_panels.py','p.stop()',"""if app.platformName().startswith('wayland'):
    import subprocess
    probe=QWidget()
    probe.setWindowTitle('Macaque fullscreen probe')
    probe.resize(360,240)
    probe.show()
    QTest.qWait(250)
    subprocess.run(['wlrctl','toplevel','fullscreen','title:Macaque fullscreen probe'],check=True,timeout=3)
    for _ in range(40):
        QTest.qWait(50)
        if probe.isFullScreen():break
    assert probe.isFullScreen(), 'labwc did not fullscreen the test window'
    probe.showNormal()
    QTest.qWait(300)
    assert not probe.isFullScreen()
    probe.close()
p.stop()""")
