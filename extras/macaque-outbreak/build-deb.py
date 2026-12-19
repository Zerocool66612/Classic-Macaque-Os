#!/usr/bin/env python3
"""Assemble the optional native Debian game without modifying the host."""
import hashlib, re, shutil, struct, subprocess, tempfile, zlib
from pathlib import Path
ROOT=Path(__file__).resolve().parent
VERSION='0.2.0'
def icon(path):
    size=128
    pixels=bytearray()
    for y in range(size):
        pixels.append(0)
        for x in range(size):
            # Original pixel-art containment emblem, industrial red and cream.
            border=min(x,y,size-1-x,size-1-y)
            c=(25,38,38) if border>5 else (96,118,106) if border>2 else (17,24,25)
            if (x-64)**2+(y-61)**2<48**2:c=(129,48,45)
            if (x-64)**2+(y-61)**2<41**2:c=(33,48,45)
            if 38<=x<90 and 32<=y<94:
                c=(183,192,163)
                if 43<=x<49 or 79<=x<85 or 37<=y<42:c=(220,222,188)
                if 48<=x<80 and 47<=y<66:c=(33,48,45)
                if 50<=x<61 and 51<=y<56 or 67<=x<78 and 51<=y<56:c=(233,91,66)
                if 55<=x<73 and 73<=y<86:c=(42,56,52)
            pixels.extend(c)
    def chunk(name,b):
        return struct.pack('>I',len(b))+name+b+struct.pack('>I',zlib.crc32(name+b)&0xffffffff)
    path.write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',size,size,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(pixels))+chunk(b'IEND',b''))
def main():
    subprocess.run(['make'],cwd=ROOT,check=True)
    arch=subprocess.check_output(['dpkg','--print-architecture'],text=True).strip()
    dist=ROOT/'dist';dist.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='outbreak-') as d:
        root=Path(d);root.chmod(0o755)
        bin=root/'usr/bin';bin.mkdir(parents=True);shutil.copy2(ROOT/'build/macaque-outbreak',bin/'macaque-outbreak');(bin/'macaque-outbreak').chmod(0o755)
        apps=root/'usr/share/applications';apps.mkdir(parents=True);shutil.copy2(ROOT/'org.macaque.Outbreak.desktop',apps)
        icons=root/'usr/share/icons/hicolor/128x128/apps';icons.mkdir(parents=True);icon(icons/'org.macaque.Outbreak.png')
        docs=root/'usr/share/doc/macaque-outbreak';docs.mkdir(parents=True);shutil.copy2(ROOT/'README.md',docs);shutil.copy2(ROOT/'LICENSE',docs/'copyright');shutil.copy2(ROOT/'install_extras_catalog.py',docs)
        versions=subprocess.check_output(['objdump','-T',str(bin/'macaque-outbreak')],text=True)
        glibc=max((tuple(map(int,v.split('.'))) for v in re.findall(r'GLIBC_([0-9.]+)',versions)),default=(2,34))
        glibc_min='.'.join(map(str,glibc))
        debian=root/'DEBIAN';debian.mkdir()
        (debian/'control').write_text(f'''Package: macaque-outbreak
Version: {VERSION}
Architecture: {arch}
Maintainer: Drew Owen
Section: games
Priority: optional
Depends: libc6 (>= {glibc_min}), libstdc++6 (>= 13.2), libgcc-s1, libsdl2-2.0-0 (>= 2.0.18)
Description: Original native retro first-person horror game
 An offline standalone Macaque Classic game with a 20-sector campaign, two hidden bonus sectors,
 four weapons, original raycast graphics, bosses and checkpoint saves.
''')
        paths=[p for p in root.rglob('*') if p.is_file() and not p.is_relative_to(debian)]
        (debian/'md5sums').write_text(''.join(hashlib.md5(p.read_bytes()).hexdigest()+'  '+str(p.relative_to(root))+'\n' for p in sorted(paths)))
        for p in root.rglob('*'):
            if p.is_dir():p.chmod(0o755)
            elif p!=bin/'macaque-outbreak':p.chmod(0o644)
        target=dist/f'macaque-outbreak_{VERSION}_{arch}.deb'
        subprocess.run(['dpkg-deb','--root-owner-group','--build',str(root),str(target)],check=True)
        target.with_suffix('.deb.sha256').write_text(hashlib.sha256(target.read_bytes()).hexdigest()+'  '+target.name+'\n')
        print(target)
if __name__=='__main__':main()
