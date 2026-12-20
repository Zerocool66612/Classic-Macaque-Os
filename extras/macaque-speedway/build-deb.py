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
            # Original checkered arcade badge, stylized racing car.
            border=min(x,y,size-1-x,size-1-y)
            c=(19,28,43) if border>5 else (255,191,75) if border>2 else (14,20,32)
            if 14<x<114 and 14<y<40: c=(242,229,192) if (x//12+y//12)%2 else (33,44,60)
            if 25<x<103 and 84<y<106: c=(8,12,21)
            if 19<x<109 and 66<y<91: c=(225,88,54)
            if 33<x<95 and 48<y<70: c=(160,56,38)
            if 40<x<88 and 51<y<65: c=(67,121,146)
            if 27<x<44 and 72<y<79 or 84<x<101 and 72<y<79: c=(255,211,126)
            if 40<x<88 and 85<y<91: c=(180,181,171)
            pixels.extend(c)
    def chunk(name,b):
        return struct.pack('>I',len(b))+name+b+struct.pack('>I',zlib.crc32(name+b)&0xffffffff)
    path.write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',size,size,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(pixels))+chunk(b'IEND',b''))
def main():
    subprocess.run(['make'],cwd=ROOT,check=True)
    arch=subprocess.check_output(['dpkg','--print-architecture'],text=True).strip()
    dist=ROOT/'dist';dist.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='speedway-') as d:
        root=Path(d);root.chmod(0o755)
        bin=root/'usr/bin';bin.mkdir(parents=True);shutil.copy2(ROOT/'build/macaque-speedway',bin/'macaque-speedway');(bin/'macaque-speedway').chmod(0o755)
        apps=root/'usr/share/applications';apps.mkdir(parents=True);shutil.copy2(ROOT/'org.macaque.Speedway.desktop',apps)
        icons=root/'usr/share/icons/hicolor/128x128/apps';icons.mkdir(parents=True);icon(icons/'org.macaque.Speedway.png')
        docs=root/'usr/share/doc/macaque-speedway';docs.mkdir(parents=True);shutil.copy2(ROOT/'README.md',docs);shutil.copy2(ROOT/'LICENSE',docs/'copyright');shutil.copy2(ROOT/'install_extras_catalog.py',docs)
        versions=subprocess.check_output(['objdump','-T',str(bin/'macaque-speedway')],text=True)
        glibc=max((tuple(map(int,v.split('.'))) for v in re.findall(r'GLIBC_([0-9.]+)',versions)),default=(2,34))
        glibc_min='.'.join(map(str,glibc))
        debian=root/'DEBIAN';debian.mkdir()
        (debian/'control').write_text(f'''Package: macaque-speedway
Version: {VERSION}
Architecture: {arch}
Maintainer: Drew Owen
Section: games
Priority: optional
Depends: libc6 (>= {glibc_min}), libstdc++6 (>= 13.2), libgcc-s1, libsdl2-2.0-0 (>= 2.0.18)
Description: Original native retro comedy arcade racing game
 An offline native arcade racer with six circuits, six comical vehicles,
 championship progression, cartoon police pursuit, spike strips,
 bonus cheats, and original synthesized audio.
''')
        paths=[p for p in root.rglob('*') if p.is_file() and not p.is_relative_to(debian)]
        (debian/'md5sums').write_text(''.join(hashlib.md5(p.read_bytes()).hexdigest()+'  '+str(p.relative_to(root))+'\n' for p in sorted(paths)))
        for p in root.rglob('*'):
            if p.is_dir():p.chmod(0o755)
            elif p!=bin/'macaque-speedway':p.chmod(0o644)
        target=dist/f'macaque-speedway_{VERSION}_{arch}.deb'
        subprocess.run(['dpkg-deb','--root-owner-group','--build',str(root),str(target)],check=True)
        target.with_suffix('.deb.sha256').write_text(hashlib.sha256(target.read_bytes()).hexdigest()+'  '+target.name+'\n')
        print(target)
if __name__=='__main__':main()
