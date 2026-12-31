"""Integrate the wallpaper backdrop after all earlier panel and desktop overlays."""
from pathlib import Path
import shutil
import sys
root=Path(sys.argv[1]) if len(sys.argv)>1 else Path('desktop')
here=Path(__file__).resolve().parent
shutil.copyfile(here/'panel_wallpaper.py',root/'panel_wallpaper.py')

def patch(file,old,new):
    path=root/file
    text=path.read_text()
    assert text.count(old)==1,(file,old,text.count(old))
    text=text.replace(old,new,1)
    compile(text,str(path),'exec')
    path.write_text(text)

patch('panels.py','        self.strip=Panel(d,bridge,False)',"""        self.strip=Panel(d,bridge,False)
        from panel_wallpaper import WallpaperStrip
        bridge.wallpaper_attach.argtypes=[ctypes.c_void_p,ctypes.c_void_p]
        bridge.wallpaper_attach.restype=ctypes.c_bool
        self.menu.backdrop=None
        if hasattr(d.area,'background'):
            try:
                self.menu.backdrop=WallpaperStrip(d,bridge)
                if hasattr(d,'update_wallpaper'):
                    d.art53=None
                    QTimer.singleShot(0,d.update_wallpaper)
            except RuntimeError as exc:
                print('Wallpaper backdrop unavailable:',exc)""")
patch('panels.py','        if self.isVisible()!=allowed:self.setVisible(allowed)',"""        if self.top and getattr(self,'backdrop',None) is not None:
            self.backdrop.refresh(screen,item.height(),allowed)
        if self.isVisible()!=allowed:self.setVisible(allowed)""")
patch('panels.py','        self.menu.hide()\n        self.strip.hide()',"""        self.menu.hide()
        self.strip.hide()
        if getattr(self.menu,'backdrop',None) is not None:self.menu.backdrop.close()""")
# Match the viewport and backdrop by using a single output-sized wallpaper.
path=root/'desktop.py'
s=path.read_text()
start=s.index('    def update_wallpaper(self):')
end=s.index('    def shortcuts(self):',start)
method=s[start:end]
old="""        pm=QPixmap.fromImage(render_wallpaper(name))
        if pm.size()!=size:
            pm=pm.scaled(size,Qt.KeepAspectRatioByExpanding,Qt.SmoothTransformation)
            if pm.size()!=size:
                pm=pm.copy((pm.width()-size.width())//2,(pm.height()-size.height())//2,size.width(),size.height())
"""
assert method.count(old)==1
new="""        if getattr(self,'panels',None) and getattr(self.panels.menu,'backdrop',None):
            from panel_wallpaper import viewport_art
            pm=viewport_art(self,name,size)
        else:
"""+''.join('    '+line for line in old.splitlines(keepends=True))
s=s[:start]+method.replace(old,new)+s[end:]
compile(s,str(path),'exec');path.write_text(s)
# Exercise actual layer-shell backdrop in the existing native Wayland test.
patch('test_panels.py','d.area=SimpleNamespace(native=True)',"""from PySide6.QtGui import QBrush,QColor
d.area=SimpleNamespace(native=True,background=lambda:QBrush(QColor('#34678a')))""")
patch('test_panels.py','p.menu.slide(False)',"""assert p.menu.backdrop is not None and p.menu.backdrop.windowHandle().isExposed()
assert p.menu.backdrop.grab().toImage().pixelColor(10,10)==QColor('#34678a')
p.menu.slide(False)""")
patch('test_panels.py','p.menu.slide(True)',"""assert p.menu.backdrop.isVisible()
assert p.menu.backdrop.grab().toImage().pixelColor(10,10)==QColor('#34678a')
d.state['wallpaper']='Lagoon'
p.update()
QTest.qWait(80)
from panel_wallpaper import full_art,viewport_art
size=d.screen().geometry().size()
art=full_art(d,'Lagoon',size)
assert p.menu.backdrop.grab().toImage().pixelColor(10,10)==art.toImage().pixelColor(10,10)
from PySide6.QtCore import QSize
crop=viewport_art(d,'Lagoon',QSize(size.width(),size.height()-27))
assert crop.toImage().pixelColor(10,0)==art.toImage().pixelColor(10,27)
p.menu.slide(True)""")
print('PASS: reserved menu wallpaper, aligned viewport crop and native regression test integrated.')
