"""Check generated, packaged artwork independently of Qt."""
from pathlib import Path
from hashlib import sha256
from PIL import Image

root=Path(__file__).resolve().parent/'store-icons'
expected=set('pdf pages pdftext sheet table md qr bars tags sum zip diff json lint photo_fit contact_sheet subtitle_sync text_workshop file_catalog palette trail speedway outbreak street_brawl gimp audacity freecad joplin musescore obsidian openshot shotcut'.split())
assert {p.stem for p in root.glob('*.png')}==expected
digests=set()
for key in expected:
    p=root/(key+'.png')
    with Image.open(p) as im:
        assert im.mode=='RGBA' and im.size==(128,128), key
        assert im.getpixel((0,0))[3]==0 and im.getpixel((64,64))[3]>200,key
    digests.add(sha256(p.read_bytes()).hexdigest())
assert len(digests)==len(expected)
print('PASS: 32 distinct transparent 128px store icons.')
