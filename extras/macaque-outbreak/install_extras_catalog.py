#!/usr/bin/env python3
"""Opt-in integration for the Macaque Classic 0.55.27-era Extras shelf.
Check known source anchors, compile before replacing, keep a backup.
The game package never changes desktop files automatically.
"""
from pathlib import Path
import argparse, os, shutil, tempfile
def transform(s):
    if "OPTIONAL_GAMES={'trail':" in s and "'outbreak':" in s:
        s=s.replace('macaque-outbreak-v0.1.0','macaque-outbreak-v0.3.0').replace('Macaque Outbreak 0.1.0','Macaque Outbreak 0.3.0').replace('Original offline retro first-person horror shooter, three facility sectors, checkpoint saves and cheats. Separate native game.','Original offline retro first-person horror shooter, 20 campaign sectors and hidden bonus stages, checkpoint saves and cheats. Separate native game.')
        s=s.replace('macaque-outbreak-v0.2.0','macaque-outbreak-v0.3.0').replace('Macaque Outbreak 0.2.0','Macaque Outbreak 0.3.0')
        s=s.replace('macaque-outbreak-v0.3.0','macaque-outbreak-v0.3.1').replace('Macaque Outbreak 0.3.0','Macaque Outbreak 0.3.1')
        compile(s,'macaque_extras','exec')
        return s
    def patch(old,new):
        nonlocal s
        if s.count(old)!=1:
            raise ValueError('Unsupported Extras catalog layout: '+old[:70])
        s=s.replace(old,new,1)
    # Existing 0.55.27 shelf has Trail; generalize its standalone game handling.
    patch("TRAIL_LAUNCHER=Path('/usr/bin/macaque-trail')","""TRAIL_LAUNCHER=Path('/usr/bin/macaque-trail')
OPTIONAL_GAMES={'trail':(TRAIL_LAUNCHER,'https://github.com/Zerocool66612/Classic-Macaque-Os/releases/tag/macaque-trail-v1.1.1'),
'outbreak':(Path('/usr/bin/macaque-outbreak'),'https://github.com/Zerocool66612/Classic-Macaque-Os/releases/tag/macaque-outbreak-v0.3.1')}""")
    patch('colors=[',"APPS['outbreak']=('Macaque Outbreak','Games','Original offline retro first-person horror shooter, 20 campaign sectors and hidden bonus stages, checkpoint saves and cheats. Separate native game.','Macaque Outbreak 0.3.1','',0,'','',[])\ncolors=[")
    patch("dict(trail='MT',","dict(trail='MT',outbreak='MO',")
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
    if updated==original:print('Outbreak already in Extras.');return
    if args.check:print('Compatible catalog; no files changed.');return
    backup=path.with_name('__init__.py.before-outbreak')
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
    print('Macaque Outbreak added to Extras. Log out and back in to refresh. Backup:',backup)
if __name__=='__main__':main()
