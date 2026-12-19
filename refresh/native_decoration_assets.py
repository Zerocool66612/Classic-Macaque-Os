
"""Native compositor assets matching the Macaque desktop's own palette."""
from pathlib import Path
import os,struct,zlib,math

def png(path,paint):
    n=16
    rows=[]
    for y in range(n):
        row=bytearray([0])
        for x in range(n):
            samples=[paint(x+(i+.5)/4,y+(j+.5)/4) for j in range(4) for i in range(4)]
            alpha=sum(v[3] for v in samples)
            row.extend([round(sum(v[k]*v[3] for v in samples)/alpha) if alpha else 0 for k in range(3)]+[round(alpha/16)])
        rows.append(bytes(row))
    def chunk(tag,data):
        return struct.pack('>I',len(data))+tag+data+struct.pack('>I',zlib.crc32(tag+data)&0xffffffff)
    path.write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>2I5B',n,n,8,6,0,0,0))+chunk(b'IDAT',zlib.compress(b''.join(rows)))+chunk(b'IEND',b''))

def rgba(color):
    return (*bytes.fromhex(color.lstrip('#')),255)

def icon(path,role,traffic,c,hover):
    accent={'close':'#ed6c5d','iconify':'#efc24c','max':'#6bbd62','max_toggled':'#6bbd62'}
    fg=rgba(c['text']);border=rgba(c['border']);panel=rgba(c['panel']);edge=rgba(c['edge'])
    clear=(0,0,0,0)
    def paint(x,y):
        if traffic and role in accent:
            r=math.hypot(x-8,y-8)
            if r>6.5:return clear
            if r>5.8:return rgba('#666666')
            fill=rgba(accent[role])
            return tuple(min(255,v+15) for v in fill[:3])+(255,) if hover else fill
        if not 2<=x<=14 or not 2<=y<=14:return clear
        if x<3 or y<3:return edge
        if x>13 or y>13:return border
        glyph=False
        if role=='close':glyph=(5<=x<=11 and 5<=y<=11 and (x<6 or x>10 or y<6 or y>10))
        elif role=='iconify':glyph=4<=x<=12 and 9<=y<=11
        elif role in ('max','max_toggled'):glyph=4<=x<=12 and 4<=y<=12 and (x<5 or x>11 or y<5 or y>11 or 6<=y<=7)
        elif role.startswith('shade'):glyph=4<=x<=12 and (5<=y<=6 or 9<=y<=10)
        else:glyph=5<=x<=11 and any(a<=y<=a+1 for a in (5,8,11))
        return fg if glyph else (edge if hover else panel)
    png(path,paint)

def build(source,state):
    from theme import colors
    mode=state['mode'];traffic=state['window_buttons']=='Traffic lights';c=colors(mode)
    data=Path(os.environ.get('XDG_DATA_HOME') or Path.home()/'.local/share')
    name='Macaque Native '+('Traffic' if traffic else 'Classic')+' '+mode.title()
    dest=data/'themes'/name/'openbox-3';dest.mkdir(parents=True,exist_ok=True)
    roots=(data/'themes',Path('/usr/local/share/themes'),Path('/usr/share/themes'))
    src=next((r/source/'openbox-3'/'themerc' for r in roots if (r/source/'openbox-3'/'themerc').is_file()),None)
    lines=src.read_text().splitlines() if src else []
    values={'border.width':'1','window.button.width':'17','window.button.height':'24','window.button.spacing':'2',
            'window.active.title.bg.color':c['title'],'window.inactive.title.bg.color':c['window'],
            'window.active.label.text.color':c['text'],'window.inactive.label.text.color':c['muted'],
            'window.active.title.text.color':c['text'],'window.inactive.title.text.color':c['muted'],
            'window.active.border.color':c['border'],'window.inactive.border.color':c['border'],
            'menu.items.bg.color':c['panel'],'menu.items.text.color':c['text']}
    for status in ('active','inactive'):
        values['window.'+status+'.button.unpressed.image.color']=c['text']
    out=[l for l in lines if l.partition(':')[0].strip() not in values]
    out.extend(k+': '+v for k,v in values.items())
    from input_settings import atomic
    atomic(dest/'themerc','\n'.join(out)+'\n')
    for role in ('close','iconify','max','max_toggled','shade','shade_toggled','menu','desk','desk_toggled'):
        for status in ('active','inactive'):
            for hover in (False,True):
                icon(dest/(role+('_hover' if hover else '')+'-'+status+'.png'),role,traffic,c,hover)
    return name

