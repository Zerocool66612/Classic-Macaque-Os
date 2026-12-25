"""Curated official release sources; no third-party repacks or bundled binaries."""
import hashlib
import json
import re
import time
from urllib.parse import quote, urlsplit
from urllib.request import Request, build_opener, HTTPRedirectHandler

CATALOG = {
    'gimp': ('GIMP', 'Photo editing and graphics', ''),
    'audacity': ('Audacity', 'Audio editing and recording', 'audacity/audacity'),
    'freecad': ('FreeCAD', '3D CAD modeling', 'FreeCAD/FreeCAD'),
    'joplin': ('Joplin', 'Notes and to-do lists', 'laurent22/joplin'),
    'musescore': ('MuseScore Studio', 'Music notation', 'musescore/MuseScore'),
    'obsidian': ('Obsidian', 'Personal knowledge and notes', 'obsidianmd/obsidian-releases'),
    'openshot': ('OpenShot', 'Video editing', 'openshot/openshot-qt'),
    'shotcut': ('Shotcut', 'Video editing', 'mltframework/shotcut'),
}
MAX_BYTES = 2 * 1024**3
MAX_JSON = 4 * 1024**2
GITHUB_HOSTS = {'api.github.com','github.com','release-assets.githubusercontent.com',
                'objects.githubusercontent.com','github-releases.githubusercontent.com'}

def source_page(key):
    repo = CATALOG[key][2]
    return 'https://github.com/'+repo+'/releases' if repo else 'https://www.gimp.org/downloads/'

def filename(key):
    return CATALOG[key][0] + '.AppImage'

def https_url(url, hosts=None):
    parsed = urlsplit(url)
    if (parsed.scheme != 'https' or not parsed.hostname or parsed.username or parsed.password
            or parsed.port not in (None, 443) or (hosts is not None and parsed.hostname not in hosts)):
        raise ValueError('Unexpected download address.')
    return url

class Redirect(HTTPRedirectHandler):
    def __init__(self, hosts):
        self.hosts = hosts
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        https_url(newurl, self.hosts)
        return super().redirect_request(req, fp, code, msg, headers, newurl)

def open_url(url, hosts):
    https_url(url, hosts)
    return build_opener(Redirect(hosts)).open(Request(url, headers={
        'User-Agent':'Macaque-Software-Center', 'Accept':'application/json' if 'api.github.com/' in url else '*/*'
    }), timeout=30)

def read_json(url, hosts):
    with open_url(url, hosts) as response:
        data = response.read(MAX_JSON+1)
    if len(data)>MAX_JSON:
        raise ValueError('Release metadata exceeded the size limit.')
    return json.loads(data)

def checksum(value):
    if not isinstance(value,str) or not re.fullmatch(r'[0-9a-fA-F]{64}',value):
        raise ValueError('The publisher did not supply a valid SHA256 checksum.')
    return value.lower()

def github_asset(key, release):
    repo = CATALOG[key][2]
    if release.get('draft') or release.get('prerelease'):
        raise ValueError('No stable release available.')
    candidates = []
    for a in release.get('assets', []):
        name = a.get('name','')
        lower = name.casefold()
        if not lower.endswith('.appimage') or not re.fullmatch(r'[a-zA-Z0-9._+-]+',name):
            continue
        if re.search(r'arm|aarch|i[3-6]86|riscv|debug|nightly|portable',lower):
            continue
        if not re.search(r'x86[_-]64|amd64|x64',lower) and key not in ('joplin','obsidian'):
            continue
        url = a.get('browser_download_url','')
        prefix='https://github.com/'+repo+'/releases/download/'
        if not url.casefold().startswith(prefix.casefold()) or urlsplit(url).path.split('/')[-1] != name:
            continue
        size=a.get('size',0)
        if type(size) is not int or not 0<size<=MAX_BYTES:
            continue
        digest=a.get('digest') or ''
        if not digest.startswith('sha256:'):
            continue
        candidates.append((url,checksum(digest[7:]),size))
    if not candidates:
        raise ValueError('No verified x86_64 AppImage in the latest stable release. Try the publisher page.')
    if len(candidates)!=1:
        raise ValueError('Multiple release variants; choose one from the publisher page.')
    return (*candidates[0],str(release.get('tag_name','stable')),GITHUB_HOSTS)

def gimp_asset(data):
    for release in data.get('STABLE',[]):
        version=release.get('version','')
        if not re.fullmatch(r'\d+\.\d+\.\d+',version):
            continue
        name='GIMP-'+version+'-x86_64.AppImage'
        for asset in release.get('appimage',[]):
            if asset.get('filename')==name:
                url='https://download.gimp.org/gimp/v'+'.'.join(version.split('.')[:2])+'/linux/'+quote(name)
                # The official GIMP server redirects to HTTPS mirrors. The official
                # manifest's required SHA256 authenticates the downloaded bytes.
                return url,checksum(asset.get('sha256')),None,version,None
    raise ValueError('No verified stable GIMP AppImage found.')

def resolve(key):
    repo=CATALOG[key][2]
    if not repo:
        return gimp_asset(read_json('https://www.gimp.org/gimp_versions.json',{'www.gimp.org','gimp.org'}))
    return github_asset(key,read_json('https://api.github.com/repos/'+repo+'/releases/latest',GITHUB_HOSTS))

def download(asset,path,report,reader=open_url):
    url,expected,size,version,hosts=asset
    total=0
    digest=hashlib.sha256()
    deadline=time.monotonic()+1800
    with reader(url,hosts) as response, path.open('xb') as output:
        length=response.headers.get('Content-Length')
        if length and length.isdigit():
            length=int(length)
            if length>MAX_BYTES or size is not None and length!=size:
                raise ValueError('Download size does not match the published release.')
        else:
            length=None
        size_hint=size or length
        last=-1
        while block:=response.read(1024*1024):
            total+=len(block)
            if total>MAX_BYTES or size_hint and total>size_hint or time.monotonic()>deadline:
                raise ValueError('Download exceeded its size or time limit.')
            output.write(block)
            digest.update(block)
            percent=min(95,total*95//size_hint) if size_hint else 0
            if percent!=last:
                report(percent);last=percent
    if (size_hint and total!=size_hint) or digest.hexdigest()!=expected:
        raise ValueError('Download checksum or size mismatch; nothing was installed.')
    with path.open('rb') as image:
        header=image.read(20)
    if len(header)<20 or header[:6]!=b'\x7fELF\x02\x01' or header[8:11] not in (b'AI\x01',b'AI\x02') or header[18:20]!=b'\x3e\x00':
        raise ValueError('The download is not an x86_64 Linux AppImage.')
    report(95)
    return version
