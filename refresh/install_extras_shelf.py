"""Upgrade the 0.55.27+ verified Extras catalog without bundling binaries."""
from pathlib import Path
import sys,shutil
here=Path(__file__).resolve().parent
root=Path(sys.argv[1]) if len(sys.argv)>1 else Path('desktop')
p=root/'macaque_extras'/'__init__.py'
s=p.read_text()
def patch(old,new):
    global s
    assert s.count(old)==1, old
    s=s.replace(old,new,1)

start=s.index('TRAIL_RELEASE=')
end=s.index('APPS={',start)
s=s[:start]+'from .catalog_data import GAMES,launcher\n'+s[end:]
start=s.index("APPS['trail']=")
end=s.index('colors=[',start)
s=s[:start]+'''for key,game in GAMES.items():
    APPS[key]=(game['title'],'Games',game['description'],game['title']+' '+game['version'],'',0,'','',[])
'''+s[end:]
patch('QColor(colors[categories.index(cat)])','QColor(GAMES[k]["color"] if k in GAMES else colors[categories.index(cat)])')
patch("dict(trail='MT',pdf='PDF'","dict(pdf='PDF'")
patch("lint='Py')[k]","lint='Py').get(k,GAMES[k]['badge'] if k in GAMES else '')")
patch("def installed(k):return TRAIL_LAUNCHER.is_file() if k=='trail' else manifest(k).is_file()","def installed(k):return launcher(k).is_file() and os.access(launcher(k),os.X_OK) if k in GAMES else manifest(k).is_file()")
patch("    if k=='trail':return # The standalone Debian package owns this app.","    if k in GAMES:return # Standalone Debian packages own the games.")
patch("""    if k=='trail':
        if installed(k):
            result=QProcess.startDetached(str(TRAIL_LAUNCHER),[])
            if not (result[0] if isinstance(result,tuple) else result):d.error('Macaque Trail could not be launched.')
        return""","""    if k in GAMES:
        if installed(k):
            result=QProcess.startDetached(str(launcher(k)),[])
            if not (result[0] if isinstance(result,tuple) else result):d.error(APPS[k][0]+' could not be launched.')
        return""")
start=s.index('class Shelf(QWidget):')
end=s.index('class Tool(QWidget):',start)
s=s[:start]+s[end:]+'\nfrom .shelf import Shelf\n'
compile(s,str(p),'exec');p.write_text(s)
for source,target in [('extras_catalog_data.py','catalog_data.py'),('extras_shelf.py','shelf.py')]:
    shutil.copyfile(here/source,p.parent/target)
p=root/'desktop.py';s=p.read_text()
patch("return self.window(name,cls(self),(820,640))","return self.window(name,cls(self),(1050,720) if name=='Software Center' else (820,640))")
compile(s,str(p),'exec');p.write_text(s)
print('PASS: Extras catalog and responsive grid/list shelf patched; no game payload bundled.')
