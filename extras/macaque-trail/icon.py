"""Generate an original raster application icon using only Python stdlib."""
import math,struct,zlib
from pathlib import Path
def polygon(x,y,pts):
    inside=False
    for (a,b),(c,d) in zip(pts,pts[1:]+pts[:1]):
        if (b>y)!=(d>y) and x<(c-a)*(y-b)/(d-b)+a:inside=not inside
    return inside
def color(x,y):
    x/=2;y/=2
    if (x<13 or x>115) and (y<13 or y>115):
        cx=13 if x<13 else 115;cy=13 if y<13 else 115
        if math.hypot(x-cx,y-cy)>13:return (0,0,0,0)
    c=(29,59,49)
    if 5<x<123 and 5<y<123:
        c=(int(100+110*min(y,79)/79),int(158+43*min(y,79)/79),int(145+20*min(y,79)/79))
        if math.hypot(x-91,y-35)<16:c=(255,225,157)
        if polygon(x,y,[(5,73),(29,33),(48,63),(73,25),(111,73),(123,61),(123,123),(5,123)]):c=(80,119,103)
        if polygon(x,y,[(5,87),(35,65),(53,78),(81,51),(123,86),(123,123),(5,123)]):c=(45,86,66)
        if y>93:c=(131,142,87)
        if polygon(x,y,[(69,90),(78,90),(118,123),(69,123)]):c=(207,171,108)
        # covered wagon silhouette and wheels
        if 34<x<84 and 83<y<101:c=(101,64,37)
        if 32<x<87 and 77<y<85:c=(154,101,58)
        if 34<x<84 and 62<y<83 and ((x-58)/25)**2+((y-83)/24)**2<=1:c=(239,216,166)
        if 36<x<81 and 80<y<84:c=(223,190,131)
        for cx in (44,76):
            dist=math.hypot(x-cx,y-102)
            if dist<10:c=(59,44,30)
            if dist<7:c=(181,134,72)
            if dist<4:c=(74,54,34)
    return (*c,255)
def write(path):
    n=128;rows=[]
    for y in range(n):
        row=bytearray([0])
        for x in range(n):
            samples=[color(x*2+i+.5,y*2+j+.5) for i,j in ((0,0),(0,1),(1,0),(1,1))]
            row.extend(round(sum(s[k] for s in samples)/4) for k in range(4))
        rows.append(row)
    def chunk(tag,data):return struct.pack('>I',len(data))+tag+data+struct.pack('>I',zlib.crc32(tag+data)&0xffffffff)
    Path(path).write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>2I5B',n,n,8,6,0,0,0))+chunk(b'IDAT',zlib.compress(b''.join(rows)))+chunk(b'IEND',b''))
if __name__=='__main__':write(Path(__file__).resolve().parent/'icon.png')
