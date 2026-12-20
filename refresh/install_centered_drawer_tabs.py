#!/usr/bin/env python3
"""Macaque Classic: center bottom-edge drawer tabs independently of the Control Strip.

Build-time: python3 refresh/install_centered_drawer_tabs.py
Installed system: sudo python3 install_centered_drawer_tabs.py --root /opt/macaque-classic
Only desktop_tabs.py is changed; the installed-system path gets a backup.
"""
from pathlib import Path
import argparse
import ast
import os
import shutil
import tempfile

MARKER = '# MACAQUE_CENTERED_DRAWER_TABS_05528'
HELPER = '''
# MACAQUE_CENTERED_DRAWER_TABS_05528
# The tab row is flush with the viewport bottom, independently of strip
# position, size, expansion or visibility. The strip may overlay the tabs.
def centered_drawer_geometry(viewport_width, viewport_height, text_size, count):
    viewport_width=max(1,int(viewport_width))
    viewport_height=max(1,int(viewport_height))
    count=max(1,int(count))
    text_size=max(8,min(40,int(text_size)))
    margin=min(8,viewport_width//8)
    available=max(1,viewport_width-2*margin)
    preferred=max(144,min(208,text_size*9+24))
    minimum=max(64,min(100,text_size*4+20))
    tab_width=max(minimum,min(preferred,available//count))
    bar_width=min(available,count*preferred)
    height=min(viewport_height,max(26,text_size+12))
    x=(viewport_width-bar_width)//2
    y=viewport_height-height
    return x,y,bar_width,height,tab_width


'''
LAYOUT = '''        # Count only the current workspace's visible drawers; titles and
        # Control Strip state do not affect the row's center or its baseline.
        left,y,bar_width,height,tab_width=centered_drawer_geometry(
            viewport.width(),viewport.height(),self.d.state.get('text_size',13),len(visible))
        c=self.d.colors()
        # Fixed equal tab widths distribute windows evenly. Qt elides long
        # titles and enables its built-in scroll controls when even the
        # minimum tab width cannot fit all the drawers.
        content_width=max(1,tab_width-14)  # padding (6px each side) + borders
        style_centered=('QTabBar::tab {background:'+c['title']+';color:'+c['text']+
            ';border:1px solid '+c['stripe']+';border-top-left-radius:5px;'
            'border-top-right-radius:5px;padding:4px 6px;'
            'min-width:'+str(content_width)+'px;max-width:'+str(content_width+1)+'px;} '
            'QTabBar::tab:selected {font-weight:bold;}')
        if self.bar.styleSheet()!=style_centered:self.bar.setStyleSheet(style_centered)
        geometry=QRect(left,y,bar_width,height)
        if self.bar.geometry()!=geometry:self.bar.setGeometry(geometry)
        self.bar.show()
'''
STACKING = """    def raise_tabs(self):
        self.bar.raise_()
        # Keep the strip handle accessible if the expanded Control Strip
        # crosses the centered row. Do not change the geometry of either.
        strip=getattr(self.d,'strip',None)
        if (strip is not None and isValid(strip) and strip.isVisible()
                and strip.parentWidget() is self.bar.parentWidget()
                and not strip.isWindow()
                and strip.geometry().intersects(self.bar.geometry())):
            strip.raise_()

"""
OLD_DRAWER = "i=self.index(w);tab=self.bar.tabRect(i);x=max(0,min(left+tab.left(),viewport.width()-width));"
NEW_DRAWER = "i=self.index(w);tab=self.bar.tabRect(i);x=max(0,min(left+tab.center().x()-width//2,viewport.width()-width));"

def transform(source):
    if MARKER in source:
        compile(source,'desktop_tabs.py','exec')
        return source
    anchor='class DesktopTabs(QObject):'
    if source.count(anchor)!=1 or source.count('self.bar.setExpanding(False)')!=1:
        raise ValueError('Unsupported drawer-tab class or expanding mode')
    # Restrict edits to the known layout method from the verified payload.
    start=source.index('    def layout(self):')
    end=source.index('    def descriptor(self,w):',start)
    block=source[start:end]
    a=block.index('        c=self.d.colors();')
    b=block.index('self.bar.show()',a)+len('self.bar.show()')
    if block[b:b+1]!='\n':raise ValueError('Unexpected desktop tab layout terminator')
    old=block[a:b]
    if ('strip=getattr(self.d,\'strip\',None)' not in old or
        'strip.geometry().right()' not in old or
        'strip.geometry().top()' not in old or
        'self.bar.setGeometry(' not in old or
        block.count(OLD_DRAWER)!=1):
        raise ValueError('Unsupported existing drawer position logic')
    block=(block[:a]+LAYOUT+block[b+1:]).replace(OLD_DRAWER,NEW_DRAWER,1)
    source=source[:start]+block+source[end:]
    if source.count('self.bar.raise_()')!=2:raise ValueError('Unsupported drawer stacking behavior')
    source=source.replace('self.bar.raise_()','self.raise_tabs()')
    desc='    def descriptor(self,w):'
    source=source.replace(desc,STACKING+desc,1)
    source=source.replace(anchor,HELPER+anchor,1).replace('self.bar.setExpanding(False)','self.bar.setExpanding(True)',1)
    compile(source,'desktop_tabs.py','exec')
    return source

def geometry_self_test(source):
    # The pure geometry helper can be checked even on a system without Qt.
    parsed=ast.parse(source)
    func=next(n for n in parsed.body if isinstance(n,ast.FunctionDef) and n.name=='centered_drawer_geometry')
    namespace={}
    exec(compile(ast.Module(body=[func],type_ignores=[]),'drawer_geometry','exec'),namespace)
    g=namespace['centered_drawer_geometry']
    for w,h in ((1920,1040),(1366,730),(1024,650),(640,400),(160,120),(30,20)):
        for size in (10,13,18,28):
            previous=0
            last_width=10000
            for count in range(1,61):
                x,y,bw,bh,tw=g(w,h,size,count)
                assert 0<=x and x+bw<=w and abs((x*2+bw)-w)<=1
                assert 0<=y and y+bh<=h
                assert bw>=previous and tw<=last_width
                assert y==g(w,h,size,1)[1]
                assert y+bh==h
                previous=bw;last_width=tw
    assert g(1920,1040,13,1)[2]<g(1920,1040,13,5)[2]
    assert g(640,400,13,15)[2]==624
    assert g(640,400,13,15)[4]<g(640,400,13,2)[4]

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',type=Path,default=Path('desktop'))
    parser.add_argument('--check',action='store_true')
    args=parser.parse_args()
    path=args.root/'desktop_tabs.py'
    if path.is_symlink() or not path.is_file():raise SystemExit('No regular desktop_tabs.py found; no changes made.')
    source=path.read_text(encoding='utf-8')
    try:
        updated=transform(source)
        geometry_self_test(updated)
    except (ValueError,SyntaxError,StopIteration,AssertionError) as error:
        raise SystemExit('Drawer layout verification failed; no changes made: '+str(error))
    if updated==source:
        print('Centered desktop tabs already installed; geometry checks passed.')
        return
    if args.check:
        print('Compatible drawer source; geometry checks passed. No changes made.')
        return
    installed=args.root.resolve()==Path('/opt/macaque-classic')
    if installed:
        backup=path.with_name('desktop_tabs.py.before-centered-05528')
        if not backup.exists():shutil.copy2(path,backup)
    info=path.stat()
    with tempfile.NamedTemporaryFile(dir=path.parent,mode='w',encoding='utf-8',delete=False) as f:
        f.write(updated);tmp=Path(f.name)
    try:
        os.chmod(tmp,info.st_mode & 0o777)
        if os.geteuid()==0:os.chown(tmp,info.st_uid,info.st_gid)
        os.replace(tmp,path)
    finally:tmp.unlink(missing_ok=True)
    print('PASS: centered desktop tabs and adaptive widths installed.')
    if installed:print('Log out and back in to apply. Backup:',backup)
if __name__=='__main__':main()
