"""Original Macaque Extras utilities. All processing is local."""
from pathlib import Path
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
import colorsys
import csv
import io
import math
import re
import warnings
import zipfile

IMAGE_MASK = '*.png *.jpg *.jpeg *.webp *.bmp *.tif *.tiff'
MAX_PHOTOS = 32
MAX_OUTPUT = 128 * 1024 * 1024
PHOTO_MODES = ['Fit 1920×1080', 'Fill 1920×1080', 'Fit 1280×720', 'Fit 1080×1080',
               'JPEG fit 1920×1080', 'PNG original size']

APPS = {
    'photo_fit': ('Macaque Photo Fit','Graphics',
        'Resize up to 32 photos for video, social media or sharing. Fit pads with black; Fill crops. Save a ZIP of new copies.',
        'Pillow',IMAGE_MASK,3,'','zip',PHOTO_MODES),
    'contact_sheet': ('Macaque Contact Sheet','Graphics',
        'Make a printable, labeled thumbnail sheet from up to 32 photos, in the displayed order. Save as PNG.',
        'Pillow',IMAGE_MASK,3,'','png',['4 columns','3 columns','2 columns']),
    'subtitle_sync': ('Macaque Subtitle Sync','Media',
        'Shift SRT subtitle timing forward or backward without changing the original file. Cues before zero are trimmed or removed.',
        'Python','*.srt',1,'Offset in seconds, e.g. 2.5 or -1.25','srt',[]),
    'text_workshop': ('Macaque Text Workshop','Office',
        'Clean pasted text, remove duplicate lines, change case, or count words and characters. Save the result as text.',
        'Python','',0,'Paste text or open a UTF-8 text file','txt',
        ['Trim whitespace','Remove duplicate lines','Remove blank lines','Uppercase','Lowercase','Word count']),
    'file_catalog': ('Macaque File Catalog','Utilities',
        'Make a CSV inventory of selected files: name, extension, bytes, and UTC modification time. Files are not modified.',
        'Python','*',3,'','csv',['File names only','Include full paths']),
    'palette': ('Macaque Palette','Graphics',
        'Create a five-color palette around a chosen HEX color, with labeled swatches. Save a scalable SVG.',
        'Python','',0,'HEX color, for example #527A9C','svg',
        ['Analogous','Complementary','Triadic','Monochrome']),
}
BADGES = {'photo_fit':'FIT','contact_sheet':'▦','subtitle_sync':'SRT',
          'text_workshop':'Aa','file_catalog':'CSV','palette':'RGB'}


def photo_paths(paths):
    if not 1 <= len(paths) <= MAX_PHOTOS:
        raise ValueError(f'Choose between 1 and {MAX_PHOTOS} photos.')
    for p in paths:
        if not p.is_file():
            raise ValueError(f'Cannot read photo: {p.name}')


def load_image(path):
    from PIL import Image, ImageOps
    # Limit decompression before materializing image pixels; process first frame.
    Image.MAX_IMAGE_PIXELS = 40_000_000
    with warnings.catch_warnings():
        warnings.simplefilter('error', Image.DecompressionBombWarning)
        with Image.open(path) as source:
            if source.width * source.height > 40_000_000:
                raise ValueError('Image is larger than 40 megapixels.')
            return ImageOps.exif_transpose(source).convert('RGBA')


def flatten(im):
    from PIL import Image
    bg = Image.new('RGB', im.size, '#000000')
    bg.paste(im, mask=im.getchannel('A'))
    return bg


def unique_name(path, extension, used):
    # Portable basenames only; no archive paths or collisions on case-insensitive systems.
    base = re.sub(r'[<>:"/\\|?*\x00-\x1f]', '_', path.stem).strip(' .')[:100] or 'Photo'
    candidate = f'{base}{extension}'
    i = 2
    while candidate.casefold() in used:
        candidate = f'{base}-{i}{extension}'
        i += 1
    used.add(candidate.casefold())
    return candidate


def photo_fit(paths, mode):
    from PIL import Image, ImageOps
    photo_paths(paths)
    if mode not in PHOTO_MODES:
        raise ValueError('Choose a photo size.')
    result = io.BytesIO()
    seen = set()
    with zipfile.ZipFile(result, 'w', compression=zipfile.ZIP_STORED) as archive:
        for path in paths:
            with load_image(path) as source:
                jpeg = mode.startswith('JPEG')
                if mode == 'PNG original size':
                    resized = source.copy()
                else:
                    match = re.search(r'(\d+)×(\d+)', mode)
                    size = (int(match[1]), int(match[2]))
                    with flatten(source) as rgb:
                        resized = (ImageOps.fit if mode.startswith('Fill') else ImageOps.pad)(
                            rgb, size, method=Image.Resampling.LANCZOS, **({} if mode.startswith('Fill') else {'color':'black'}))
                with resized, io.BytesIO() as image:
                    resized.save(image, format='JPEG' if jpeg else 'PNG',
                                 **({'quality':92} if jpeg else {}))
                    if result.tell() + image.getbuffer().nbytes > MAX_OUTPUT - 8192:
                        raise ValueError('The ZIP would exceed 128 MiB. Choose fewer photos or JPEG mode.')
                    archive.writestr(unique_name(path, '.jpg' if jpeg else '.png', seen), image.getvalue())
    return result.getvalue()


def contact_sheet(paths, mode):
    from PIL import Image, ImageOps, ImageDraw, ImageFont
    photo_paths(paths)
    if mode not in APPS['contact_sheet'][-1]:
        raise ValueError('Choose a column count.')
    columns = int(mode[0])
    columns = min(columns, len(paths))
    rows = math.ceil(len(paths) / columns)
    gap, width, height = 16, 320, 240
    sheet = Image.new('RGB', (gap+columns*(width+gap), gap+rows*(height+gap)), '#e7ebee')
    draw = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype('DejaVuSans.ttf', 15)
    except OSError:
        font = ImageFont.load_default()
    for i, path in enumerate(paths):
        x = gap+(i%columns)*(width+gap)
        y = gap+(i//columns)*(height+gap)
        draw.rounded_rectangle((x,y,x+width-1,y+height-1), radius=9, fill='#ffffff', outline='#b8c3cb')
        with load_image(path) as source, flatten(source) as rgb:
            with ImageOps.contain(rgb, (width-16,height-36), Image.Resampling.LANCZOS) as thumb:
                sheet.paste(thumb, (x+(width-thumb.width)//2, y+8+(height-36-thumb.height)//2))
        label = path.name[:40]
        if len(path.name) > 40:
            label += '…'
        try:
            draw.text((x+8,y+height-24), label, font=font, fill='#24343d')
        except UnicodeEncodeError:
            draw.text((x+8,y+height-24), label.encode('ascii','replace').decode(), font=font, fill='#24343d')
    with sheet, io.BytesIO() as out:
        sheet.save(out, format='PNG')
        return out.getvalue()


TIMING = re.compile(r'^(\d{2,}:\d{2}:\d{2},\d{3})\s*-->\s*(\d{2,}:\d{2}:\d{2},\d{3})([^\n]*)$')
def milliseconds(value):
    h,m,s,ms = map(int, re.split('[:,]', value))
    if m>=60 or s>=60:
        raise ValueError('Invalid SRT timestamp.')
    return ((h*60+m)*60+s)*1000+ms


def timestamp(value):
    hours,rest = divmod(value,3600000)
    minutes,rest = divmod(rest,60000)
    seconds,ms = divmod(rest,1000)
    return f'{hours:02}:{minutes:02}:{seconds:02},{ms:03}'


def subtitle_sync(paths, offset):
    if len(paths)!=1 or paths[0].stat().st_size>8*1024*1024:
        raise ValueError('Choose one SRT file smaller than 8 MiB.')
    try:
        seconds = Decimal(offset.strip())
        if not seconds.is_finite() or abs(seconds)>86400:
            raise ValueError('Enter a finite offset between -86400 and 86400 seconds.')
        shift=int((seconds*1000).to_integral_value(rounding=ROUND_HALF_UP))
    except InvalidOperation as exc:
        raise ValueError('Enter an offset such as 2.5 or -1.25 seconds.') from exc
    blocks=re.split(r'\n[ \t]*\n+',paths[0].read_text(encoding='utf-8-sig').strip())
    out=[]
    for block in blocks:
        lines=block.splitlines()
        if len(lines)<3 or not lines[0].strip().isdigit():
            raise ValueError('Invalid SRT cue: expected a number, timing, and subtitle text.')
        match=TIMING.fullmatch(lines[1].strip())
        if not match:
            raise ValueError(f'Invalid SRT timing in cue {lines[0]}.')
        start,end=milliseconds(match[1]),milliseconds(match[2])
        if end<=start:
            raise ValueError(f'Cue {lines[0]} must end after it starts.')
        start,end=start+shift,end+shift
        if end<=0:
            continue
        out.append(f'{len(out)+1}\n{timestamp(max(0,start))} --> {timestamp(end)}{match[3]}\n'+'\n'.join(lines[2:]))
    if not out:
        raise ValueError('All subtitles would fall before zero. Choose a smaller offset.')
    return ('\n\n'.join(out)+'\n').encode()


def text_workshop(text, mode):
    if len(text)>2_000_000:
        raise ValueError('Text is larger than two million characters.')
    if mode=='Trim whitespace':
        result='\n'.join(line.strip() for line in text.splitlines()).strip()
    elif mode=='Remove duplicate lines':
        result='\n'.join(dict.fromkeys(text.splitlines()))
    elif mode=='Remove blank lines':
        result='\n'.join(line for line in text.splitlines() if line.strip())
    elif mode=='Uppercase':
        result=text.upper()
    elif mode=='Lowercase':
        result=text.lower()
    elif mode=='Word count':
        words=len(re.findall(r"[\w]+(?:['’-][\w]+)*",text))
        result=f'Words: {words:,}\nCharacters: {len(text):,}\nNon-whitespace characters: {sum(not c.isspace() for c in text):,}\nLines: {len(text.splitlines()):,}\n'
    else:
        raise ValueError('Choose a text action.')
    return result.encode()


def file_catalog(paths, mode):
    if not 1<=len(paths)<=1000:
        raise ValueError('Choose between 1 and 1000 files.')
    if mode not in APPS['file_catalog'][-1]:
        raise ValueError('Choose an inventory mode.')
    def safe(value):
        value=str(value)
        return "'"+value if value.lstrip().startswith(('=','+','-','@')) else value
    output=io.StringIO(newline='')
    writer=csv.writer(output)
    full=mode=='Include full paths'
    writer.writerow(['Name','Extension','Bytes','Modified UTC']+(['Path'] if full else []))
    for path in paths:
        if not path.is_file():
            raise ValueError(f'Not a readable file: {path.name}')
        info=path.stat()
        row=[safe(path.name),safe(path.suffix),info.st_size,
             datetime.fromtimestamp(info.st_mtime,timezone.utc).isoformat(timespec='seconds')]
        if full:row.append(safe(path.absolute()))
        writer.writerow(row)
    return output.getvalue().encode('utf-8-sig')


def palette(text, mode):
    value=text.strip().lstrip('#')
    if not re.fullmatch(r'[0-9a-fA-F]{6}',value):
        raise ValueError('Enter a six-digit HEX color, for example #527A9C.')
    if mode not in APPS['palette'][-1]:
        raise ValueError('Select a palette style.')
    rgb=tuple(int(value[i:i+2],16)/255 for i in (0,2,4))
    h,l,s=colorsys.rgb_to_hls(*rgb)
    if mode=='Analogous':
        variants=[(-60,0),(-30,0),(0,0),(30,0),(60,0)]
    elif mode=='Complementary':
        variants=[(0,-.18),(0,0),(0,.18),(180,0),(180,.18)]
    elif mode=='Triadic':
        variants=[(0,-.18),(0,0),(120,0),(240,0),(240,.18)]
    else:
        variants=[(0,-.32),(0,-.16),(0,0),(0,.16),(0,.32)]
    swatches=[]
    for degrees,light in variants:
        if degrees==0 and light==0:color='#'+value.upper()
        else:
            vals=colorsys.hls_to_rgb((h+degrees/360)%1,max(.08,min(.92,l+light)),s)
            color='#'+''.join(f'{round(x*255):02X}' for x in vals)
        swatches.append(color)
    parts=['<svg xmlns="http://www.w3.org/2000/svg" width="750" height="280" viewBox="0 0 750 280">',
           '<rect width="750" height="280" rx="16" fill="#F3F5F6"/>',
           '<text x="22" y="36" font-family="sans-serif" font-size="20" fill="#25313B">Macaque Palette</text>']
    for i,c in enumerate(swatches):
        x=22+i*143
        parts.append(f'<rect x="{x}" y="56" width="134" height="170" rx="10" fill="{c}"/>')
        parts.append(f'<text x="{x+67}" y="251" text-anchor="middle" font-family="monospace" font-size="17" fill="#25313B">{c}</text>')
    return (''.join(parts)+'</svg>').encode()


def work(key, paths, text, mode):
    if key=='photo_fit':return photo_fit(paths,mode)
    if key=='contact_sheet':return contact_sheet(paths,mode)
    if key=='subtitle_sync':return subtitle_sync(paths,text)
    if key=='text_workshop':return text_workshop(text,mode)
    if key=='file_catalog':return file_catalog(paths,mode)
    if key=='palette':return palette(text,mode)
    raise ValueError('Unknown Macaque utility.')
