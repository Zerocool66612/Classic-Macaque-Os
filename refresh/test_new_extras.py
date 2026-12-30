"""Exercise actual isolated worker input/output for six new optional tools."""
import csv,io,json,subprocess,sys,tempfile,zipfile
from pathlib import Path
from xml.etree import ElementTree
from PIL import Image

worker=Path(__file__).parent/'macaque_extras'/'worker.py'
assert worker.is_file()
def run(key,paths=(),text='',mode='',ok=True):
    result=subprocess.run([sys.executable,'-I','-B',str(worker)],
        input=json.dumps([key,[str(p) for p in paths],text,mode]).encode(),
        stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=30)
    if ok:
        assert result.returncode==0,(key,result.stderr.decode())
        return result.stdout
    assert result.returncode!=0,(key,'accepted invalid input')

with tempfile.TemporaryDirectory() as tmp:
    root=Path(tmp)
    a=root/'source.jpg'; b=root/'other'/'source.png';b.parent.mkdir()
    Image.new('RGB',(800,600),'red').save(a)
    Image.new('RGBA',(300,600),(0,255,0,180)).save(b)
    before=a.read_bytes(),b.read_bytes()
    with zipfile.ZipFile(io.BytesIO(run('photo_fit',[a,b],mode='Fit 1920×1080'))) as z:
        assert z.namelist()==['source.png','source-2.png']
        for name in z.namelist():
            with Image.open(io.BytesIO(z.read(name))) as image:
                assert image.size==(1920,1080)
                assert image.getpixel((0,0))==(0,0,0)
    with zipfile.ZipFile(io.BytesIO(run('photo_fit',[a],mode='Fill 1920×1080'))) as z:
        with Image.open(io.BytesIO(z.read(z.namelist()[0]))) as image:
            assert image.size==(1920,1080) and image.getpixel((0,0))[0]>200
    with zipfile.ZipFile(io.BytesIO(run('photo_fit',[b],mode='PNG original size'))) as z:
        with Image.open(io.BytesIO(z.read(z.namelist()[0]))) as image:
            assert image.size==(300,600) and image.mode=='RGBA'
    assert (a.read_bytes(),b.read_bytes())==before
    with Image.open(io.BytesIO(run('contact_sheet',[a,b],mode='2 columns'))) as sheet:
        assert sheet.size==(688,272) and sheet.format=='PNG'
    assert (a.read_bytes(),b.read_bytes())==before
    sub=root/'test.srt'
    sub.write_text('1\n00:00:00,500 --> 00:00:01,500\nFirst\n\n2\n00:00:02,000 --> 00:00:04,000\nSecond\n')
    shifted=run('subtitle_sync',[sub],text='-1').decode()
    assert '00:00:00,000 --> 00:00:00,500' in shifted and '00:00:01,000 --> 00:00:03,000' in shifted
    assert '00:00:03,000 --> 00:00:04,000' in run('subtitle_sync',[sub],text='2.5').decode()
    run('subtitle_sync',[sub],text='NaN',ok=False)
    run('subtitle_sync',[sub],text='-10',ok=False)
    assert run('text_workshop',text='a\na\nb\n',mode='Remove duplicate lines')==b'a\nb'
    assert b'Words: 3' in run('text_workshop',text="it's a test",mode='Word count')
    dangerous=root/'=formula.txt';dangerous.write_text('test')
    rows=list(csv.reader(io.StringIO(run('file_catalog',[a,dangerous],mode='File names only').decode('utf-8-sig'))))
    assert rows[0]==['Name','Extension','Bytes','Modified UTC'] and rows[1][0]==a.name and int(rows[1][2])==a.stat().st_size
    assert rows[2][0]=="'=formula.txt"
    svg=ElementTree.fromstring(run('palette',text='#527A9C',mode='Analogous'))
    rects=svg.findall('{http://www.w3.org/2000/svg}rect')
    assert len(rects)==6 and any(r.get('fill')=='#527A9C' for r in rects)
    run('palette',text='<script>',mode='Analogous',ok=False)
    run('photo_fit',[a]*33,mode='Fit 1920×1080',ok=False)
print('PASS: six isolated Extras apps, photo sizing/alpha, contact sheet, SRT shifts, text, CSV safety and SVG palette.')
