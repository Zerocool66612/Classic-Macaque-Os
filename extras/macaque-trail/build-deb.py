#!/usr/bin/python3
"""Build a clean, optional Debian package. Never modifies the host OS."""
import argparse,hashlib,shutil,subprocess,tempfile
from pathlib import Path
from icon import write
ROOT=Path(__file__).resolve().parent
VERSION='1.1.0'
def build(output):
    output=Path(output).resolve();output.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='macaque-trail-') as tmp:
        root=Path(tmp);root.chmod(0o755);payload=root/'opt/macaque-trail';payload.mkdir(parents=True)
        shutil.copytree(ROOT/'game',payload/'game')
        shutil.copy2(ROOT/'launch.py',payload/'launch.py')
        write(payload/'icon.png')
        bin=root/'usr/bin';bin.mkdir(parents=True)
        launcher=bin/'macaque-trail';launcher.write_text('#!/bin/sh\nexec /usr/bin/python3 /opt/macaque-trail/launch.py "$@"\n');launcher.chmod(0o755)
        apps=root/'usr/share/applications';apps.mkdir(parents=True)
        shutil.copy2(ROOT/'org.macaque.Trail.desktop',apps/'org.macaque.Trail.desktop')
        icons=root/'usr/share/icons/hicolor/128x128/apps';icons.mkdir(parents=True)
        shutil.copy2(payload/'icon.png',icons/'org.macaque.Trail.png')
        docs=root/'usr/share/doc/macaque-trail';docs.mkdir(parents=True)
        shutil.copy2(ROOT/'README.md',docs/'README.md')
        debian=root/'DEBIAN';debian.mkdir()
        (debian/'control').write_text(f'''Package: macaque-trail
Version: {VERSION}
Architecture: all
Maintainer: Drew Owen
Section: games
Priority: optional
Depends: python3, python3-pyside6.qtcore, python3-pyside6.qtgui, python3-pyside6.qtwidgets, python3-pyside6.qtwebenginecore, python3-pyside6.qtwebenginewidgets
Description: Original Macaque frontier survival expedition
 An optional, offline single-player game with multiple routes, supply trading,
 crew management, arcade hunts, save slots and sandbox cheats. No ISO changes required.
''')
        paths=[p for p in root.rglob('*') if p.is_file() and debian not in p.parents]
        (debian/'md5sums').write_text(''.join(hashlib.md5(p.read_bytes()).hexdigest()+'  '+str(p.relative_to(root))+'\n' for p in sorted(paths)))
        for p in root.rglob('*'):
            if p.is_dir():p.chmod(0o755)
            elif p!=launcher:p.chmod(0o644)
        target=output/f'macaque-trail_{VERSION}_all.deb'
        subprocess.run(['dpkg-deb','--root-owner-group','--build',str(root),str(target)],check=True)
        target.with_suffix('.deb.sha256').write_text(hashlib.sha256(target.read_bytes()).hexdigest()+'  '+target.name+'\n')
        return target
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',default=str(ROOT/'dist'));args=p.parse_args();print(build(args.output))
