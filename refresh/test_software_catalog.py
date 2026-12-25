"""Offline regression coverage for app-first search and verified release downloads."""
import hashlib
import io
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from software_search import app_results
from appimage_catalog import CATALOG, github_asset, gimp_asset, download, https_url
import desktop_services

rows=[
    'org.gimp.GIMP\tGNU Image Manipulation Program\tImage editor\tflathub',
    'org.gimp.GIMP\tGNU Image Manipulation Program\tImage editor\tflathub',
    'org.gimp.GIMP.Plugin.Resynthesizer\tResynthesizer\tGIMP extension\tflathub',
    'org.gimp.GIMP.Locale\tGIMP Locale\tTranslations\tflathub',
    'org.gimp.GIMP.Debug\tDebug\tGIMP debug\tflathub',
    'org.example.Other\tOther Paint\tAlternative to GIMP\tflathub',
    'org.example.GimpHelper\tGIMP Helper\tHelper\tflathub',
    'org.example.Untrusted\tGIMP\tOther\totherremote',
]
assert len(app_results(rows,'gimp'))==1 and app_results(rows,'gimp')[0].startswith('org.gimp.GIMP\t')
assert len(app_results(rows,'GIMP',True))==6
assert app_results(rows,'other paint')[0].startswith('org.example.Other\t')
assert app_results(rows,'alternative')[0].startswith('org.example.Other\t')
with patch.dict(os.environ,{'MACAQUE_NATIVE_SESSION':'1','MACAQUE_PREVIEW_SESSION':'0'}):
    with patch.object(desktop_services,'run',return_value='\n'.join(rows)) as run:
        assert len(desktop_services.action({'action':'flatpak-search','query':'gimp'})['rows'])==1
        assert len(desktop_services.action({'action':'flatpak-search','query':'gimp','related':True})['rows'])==6
        assert run.call_args.args[0][-1]=='gimp'

def reject(fn):
    try:fn()
    except ValueError:return
    raise AssertionError('Unsafe or ambiguous input accepted')

header=bytearray(64);header[:6]=b'\x7fELF\x02\x01';header[8:11]=b'AI\x02';header[18:20]=b'\x3e\x00'
payload=bytes(header)+b'fixture'
sha=hashlib.sha256(payload).hexdigest()
name='audacity-linux-4.0-x86_64.AppImage'
asset={'name':name,'browser_download_url':'https://github.com/audacity/audacity/releases/download/v4/'+name,
       'size':len(payload),'digest':'sha256:'+sha}
arm={**asset,'name':name.replace('x86_64','aarch64'),'browser_download_url':asset['browser_download_url'].replace('x86_64','aarch64')}
release={'tag_name':'v4','assets':[asset,arm]}
result=github_asset('audacity',release)
assert result[:4]==(asset['browser_download_url'],sha,len(payload),'v4')
reject(lambda:github_asset('audacity',{'assets':[arm]}))
reject(lambda:github_asset('audacity',{'assets':[{**asset,'digest':None}]}))
reject(lambda:github_asset('audacity',{'assets':[{**asset,'browser_download_url':'https://example.org/'+name}]}))
reject(lambda:github_asset('audacity',{**release,'prerelease':True}))
reject(lambda:https_url('http://github.com',None))
reject(lambda:https_url('https://example.org',{'github.com'}))
gimp=gimp_asset({'STABLE':[{'version':'3.2.8','appimage':[{'filename':'GIMP-3.2.8-x86_64.AppImage','sha256':sha}]}]})
assert gimp[0]=='https://download.gimp.org/gimp/v3.2/linux/GIMP-3.2.8-x86_64.AppImage'
class Response(io.BytesIO):
    headers={'Content-Length':str(len(payload))}
with TemporaryDirectory() as t:
    path=Path(t)/'fixture.AppImage'
    progress=[]
    assert download(result,path,progress.append,reader=lambda u,h:Response(payload))=='v4'
    assert path.read_bytes()==payload and progress[-1]==95
    reject(lambda:download((result[0],'0'*64,*result[2:]),Path(t)/'bad.AppImage',lambda p:None,reader=lambda u,h:Response(payload)))
    wrong=payload[:18]+b'\xb7\x00'+payload[20:]
    reject(lambda:download((result[0],hashlib.sha256(wrong).hexdigest(),*result[2:]),Path(t)/'arm.AppImage',lambda p:None,reader=lambda u,h:Response(wrong)))
assert len(CATALOG)==8
print('PASS: GIMP one-result search, related toggle, Flathub filter, verified release selection, SHA256 and x86_64 validation.')
