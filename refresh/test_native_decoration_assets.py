"""Validate generated compositor names, palette, and PNG content in all appearances."""
import os,tempfile
from pathlib import Path
from unittest.mock import patch
import struct,zlib
try:from PySide6.QtGui import QImage
except ImportError:QImage=None
from native_decoration_assets import build
from theme import colors
with tempfile.TemporaryDirectory() as folder,patch.dict(os.environ,{'XDG_DATA_HOME':folder}):
    for mode in ('classic','light','dark'):
        for style in ('Classic','Traffic lights'):
            name=build('Macaque Platinum',{'mode':mode,'window_buttons':style})
            dest=Path(folder)/'themes'/name/'openbox-3'
            assert name=='Macaque Native '+('Traffic' if style=='Traffic lights' else 'Classic')+' '+mode.title()
            assert 'window.active.title.bg.color: '+colors(mode)['title'] in (dest/'themerc').read_text()
            assert 'window.active.label.text.color: '+colors(mode)['text'] in (dest/'themerc').read_text()
            assert len(list(dest.glob('*.png')))==36
            for path in dest.glob('*.png'):
                data=path.read_bytes();assert data[:8]==b'\x89PNG\r\n\x1a\n'
                offset=8;idat=b''
                while offset<len(data):
                    n,tag=struct.unpack('>I4s',data[offset:offset+8])
                    payload=data[offset+8:offset+8+n]
                    assert struct.unpack('>I',data[offset+8+n:offset+12+n])[0]==zlib.crc32(tag+payload)&0xffffffff
                    if tag==b'IHDR':assert struct.unpack('>2I5B',payload)==(16,16,8,6,0,0,0)
                    if tag==b'IDAT':idat+=payload
                    offset+=12+n
                pixels=zlib.decompress(idat);assert len(pixels)==16*65
                assert pixels[8*65+1+8*4+3]>0,path
                if QImage:
                    image=QImage(str(path))
                    assert not image.isNull() and image.width()==16 and image.height()==16,path
print('PASS: native theme colors and 216 readable button assets.')
