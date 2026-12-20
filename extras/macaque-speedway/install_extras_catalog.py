#!/usr/bin/env python3
"""Opt-in integration for the Macaque Classic 0.55.27-era Extras shelf.
Check known source anchors, compile before replacing, keep a backup.
The game package never changes desktop files automatically.
"""
from pathlib import Path
import argparse, os, shutil, tempfile
def transform(s):
    if "'speedway':" in s and "APPS['speedway']" in s:
        updated=s.replace("macaque-speedway-v0.1.0","macaque-speedway-v0.2.0").replace("Macaque Speedway 0.1.0","Macaque Speedway 0.2.0").replace("Original offline comedy arcade racing, six circuits and vehicles, championship unlocks and cheats.","Original offline comedy arcade racing, six circuits and vehicles, police chases, spike strips and cheats.")
        compile(updated,'macaque_extras','exec')
        return updated
    if "OPTIONAL_GAMES={'trail':" in s:
        # Already generalized by another optional game installer. Insert only our own entry.
        a=s.index("OPTIONAL_GAMES={'trail':")
        b=s.index("}",a)
        entry=",\n'speedway':(Path('/usr/bin/macaque-speedway'),'https://github.com/Zerocool66612/Classic-Macaque-Os/releases/tag/macaque-speedway-v0.2.0')"
        updated=s[:b]+entry+s[b:]
        if updated.count("colors=[")!=1 or updated.count("dict(trail='MT',")!=1:
            raise ValueError("Unsupported generalized Extras catalog")
        updated=updated.replace("colors=[","APPS['speedway']=('Macaque Speedway','Games','Original offline comedy arcade racing, six circuits and vehicles, police chases, spike strips and cheats.','Macaque Speedway 0.2.0','',0,'','',[])\ncolors=[",1)
        updated=updated.replace("dict(trail='MT',","dict(trail='MT',speedway='MS',",1)
        compile(updated,'macaque_extras','exec')
        return updated
    def patch(old,new):
        nonlocal s
        if s.count(old)!=1:
            raise ValueError('Unsupported Extras catalog layout: '+old[:70])
        s=s.replace(old,new,1)
    # Existing 0.55.27 shelf has Trail; generalize its standalone game handling.
    patch("TRAIL_LAUNCHER=Path('/usr/bin/macaque-trail')","""TRAIL_LAUNCHER=Path('/usr/bin/macaque-trail')
OPTIONAL_GAMES={'trail':(TRAIL_LAUNCHER,'https://github.com/Zerocool66612/Classic-Macaque-Os/releases/tag/macaque-trail-v1.1.1'),
'speedway':(Path('/usr/bin/macaque-speedway'),'https://github.com/Zerocool66612/Classic-Macaque-Os/releases/tag/macaque-speedway-v0.2.0')}""")
    patch('colors=[',"APPS['speedway']=('Macaque Speedway','Games','Original offline comedy arcade racing, six circuits and vehicles, police chases, spike strips and cheats.','Macaque Speedway 0.2.0','',0,'','',[])\ncolors=[")
    patch("dict(trail='MT',","dict(trail='MT',speedway='MS',")
    patch("def installed(k):return TRAIL_LAUNCHER.is_file() if k=='trail' else manifest(k).is_file()","def installed(k):return OPTIONAL_GAMES[k][0].is_file() if k in OPTIONAL_GAMES else manifest(k).is_file()")
    patch("    if k=='trail':return # The standalone Debian package owns this app.","    if k in OPTIONAL_GAMES:return # Standalone Debian packages own these apps.")
    patch("""    if k=='trail':
        if installed(k):
            result=QProcess.startDetached(str(TRAIL_LAUNCHER),[])
            if not (result[0] if isinstance(result,tuple) else result):d.error('Macaque Trail could not be launched.')""","""    if k in OPTIONAL_GAMES:
        if installed(k):
            result=QProcess.startDetached(str(OPTIONAL_GAMES[k][0]),[])
            if not (result[0] if isinstance(result,tuple) else result):d.error(APPS[k][0]+' could not be launched.')""")
    patch("""        if k=='trail':
            self.toggle.setText('Package installed' if on else 'Get game…')""","""        if k in OPTIONAL_GAMES:
            self.toggle.setText('Package installed' if on else 'Get game…')""")
    patch("self.details.setText('Macaque Trail 1.0.0 · Optional offline game. Download its .deb from the official project release and install it. Saved journeys remain when the package is removed.')","self.details.setText(APPS[k][3]+' · Optional offline game. Download the .deb from its official project release and install it. Saved games remain when the package is removed.')")
    patch("""        if k=='trail':
            if not installed(k):
                try:""","""        if k in OPTIONAL_GAMES:
            if not installed(k):
                release=OPTIONAL_GAMES[k][1]
                try:""")
    patch("browser.content.load(TRAIL_RELEASE);return","browser.content.load(release);return")
    patch("QDesktopServices.openUrl(QUrl(TRAIL_RELEASE))","QDesktopServices.openUrl(QUrl(release))")
    patch("'+TRAIL_RELEASE)","'+release)")
    patch("f'Add all {len(APPS)-1} included tools to your account? Macaque Trail is a separate download.'","f'Add all {len(APPS)-len(OPTIONAL_GAMES)} included tools to your account? Games are separate downloads.'")
    patch("if k!='trail':register(k,True)","if k not in OPTIONAL_GAMES:register(k,True)")
    compile(s,'macaque_extras','exec')
    return s
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root',nargs='?',default='/opt/macaque-classic')
    parser.add_argument('--check',action='store_true')
    args=parser.parse_args();path=Path(args.root)/'macaque_extras'/'__init__.py'
    if path.is_symlink() or not path.is_file():raise SystemExit('Extras catalog not found; game remains available in Applications / Games.')
    original=path.read_text(encoding='utf-8')
    try:updated=transform(original)
    except ValueError as e:raise SystemExit(str(e)+'; no files changed.')
    if updated==original:print('Speedway already in Extras.');return
    if args.check:print('Compatible catalog; no files changed.');return
    backup=path.with_name('__init__.py.before-speedway-020')
    if not backup.exists():shutil.copy2(path,backup)
    info=path.stat()
    with tempfile.NamedTemporaryFile(dir=path.parent,mode='w',encoding='utf-8',delete=False) as tmp:
        tmp.write(updated);name=tmp.name
    try:
        os.chmod(name,info.st_mode & 0o777)
        if os.geteuid()==0:os.chown(name,info.st_uid,info.st_gid)
        os.replace(name,path)
    finally:
        Path(name).unlink(missing_ok=True)
    print('Macaque Speedway added to Extras. Log out and back in to refresh. Backup:',backup)
if __name__=='__main__':main()
