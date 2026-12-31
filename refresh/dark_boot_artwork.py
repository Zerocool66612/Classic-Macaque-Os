"""Original dark Plymouth startup card. Keep the existing progress/prompt protocol."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

SIZE = (640, 400)
BACKGROUND = '#151a23'
FONT_DIR = Path('/usr/share/fonts/truetype/dejavu')

def font(size, bold=False):
    return ImageFont.truetype(str(FONT_DIR / ('DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf')), size)

def render(logo_path):
    """Render a purpose-built charcoal card with the unmodified color brand mark."""
    canvas = Image.new('RGB', SIZE, BACKGROUND)
    draw = ImageDraw.Draw(canvas)
    # A restrained dark-platinum frame: custom slate gradient and subtle bevel.
    draw.rounded_rectangle((5,5,634,394), radius=17, fill='#10141b', outline='#414b5c', width=1)
    for y in range(7,393):
        t=(y-7)/385
        color=tuple(round(a+(b-a)*t) for a,b in zip((38,45,58),(22,28,39)))
        # Keep every scanline inside the rounded outline.
        corner=min(y-7,392-y)
        inset=16-int(max(0,16**2-(16-corner)**2)**0.5) if corner<16 else 0
        draw.line((7+inset,y,632-inset,y),fill=color)
    draw.line((24,7,615,7), fill='#536176')
    draw.rounded_rectangle((276,24,364,27), radius=2, fill='#6e8fda')
    # Logo stays colorful; never invert or grayscale brand artwork.
    logo=Image.open(logo_path).convert('RGBA').resize((154,154),Image.Resampling.LANCZOS)
    canvas.paste(logo,(243,39),logo)
    draw=ImageDraw.Draw(canvas)
    def centered(y,text,size,color,bold=False):
        draw.text((320,y),text,font=font(size,bold),fill=color,anchor='mt')
    centered(204,'Macaque Classic',28,'#f0f3fa',True)
    centered(248,'Starting up…',17,'#b3c1d5')
    # The existing Plymouth script paints the blue progress sprite over this rail.
    # Keep its exact x=91, y=304, w=458, h=16 coordinates.
    draw.rounded_rectangle((88,301,552,323),radius=4,fill='#0b1019',outline='#556478',width=1)
    draw.line((92,321,548,321),fill='#303d50')
    centered(351,'Classic character. A fresh start.',13,'#8292a9')
    return canvas

def install(root=Path('.')):
    root=Path(root)
    logo=root/'iso/branding/macaque-logo.png'
    target=root/'desktop/boot-themes/dark/plymouth'
    dark=render(logo)
    assert dark.size==SIZE and dark.mode=='RGB'
    # Guarantee a genuine dark field and full-color logo, not a tonal inversion.
    assert dark.getpixel((0,0))==(21,26,35)
    colors=dark.crop((243,39,397,193)).getcolors(maxcolors=SIZE[0]*SIZE[1])
    assert any(r>190 and g>125 and b<100 for _,(r,g,b) in colors), 'Original gold logo detail lost'
    assert any(b>120 and b>r+25 for _,(r,g,b) in colors), 'Original blue logo detail lost'
    target.mkdir(parents=True,exist_ok=True)
    dark.save(target/'startup.png')
    script=target/'macaque.script'
    old=script.read_text()
    # Match the field to the new card and preserve every prompt callback.
    assert old.count('0.13,0.15,0.18')==2, 'Unexpected dark Plymouth background'
    updated=old.replace('0.13,0.15,0.18','0.08235,0.10196,0.13725')
    for required in ('x+91*scale,y+304*scale','458*scale*progress','Plymouth.SetDisplayPasswordFunction','Plymouth.SetDisplayQuestionFunction','Image.Text(prompt,1,1,1)'):
        assert required in updated, 'Plymouth interface changed: '+required
    script.write_text(updated)
    print('PASS: original dark startup artwork, colored logo, matching background and retained boot prompts.')

if __name__=='__main__':
    install()
