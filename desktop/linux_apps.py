"""Discover installed desktop entries; launch only explicitly selected installed apps."""
import configparser,os,shutil,json
from pathlib import Path
from PySide6.QtGui import QIcon
from PySide6.QtCore import QProcess
from visuals import icon
SUFFIX='.macaque-launcher'
def entries():
    home=Path.home()
    roots=[Path(os.environ.get('XDG_DATA_HOME',home/'.local/share')),home/'.local/share/flatpak/exports/share']
    roots += [Path(p) for p in os.environ.get('XDG_DATA_DIRS','/usr/local/share:/usr/share').split(':') if p]
    roots.append(Path('/var/lib/flatpak/exports/share'))
    seen=set();result={}
    for root in roots:
        folder=root/'applications'
        for path in sorted(folder.rglob('*.desktop')):
            key=str(path.relative_to(folder)).replace('/','-')
            if key in seen:continue
            seen.add(key)
            try:
                parser=configparser.ConfigParser(interpolation=None,strict=False);parser.optionxform=str
                parser.read(path,encoding='utf-8');item=parser['Desktop Entry']
                if item.get('Type')!='Application' or any(item.get(k,'false').lower()=='true' for k in ('Hidden','NoDisplay','Terminal')):continue
                if item.get('TryExec') and not shutil.which(item['TryExec']):continue
                desktops=set(os.environ.get('XDG_CURRENT_DESKTOP','Macaque').split(':'))
                only=set(item.get('OnlyShowIn','').strip(';').split(';'))-{''}
                excluded=set(item.get('NotShowIn','').strip(';').split(';'))-{''}
                if (only and not desktops&only) or desktops&excluded:continue
                if not item.get('Name') or not item.get('Exec'):continue
                result[key]={'id':key,'name':item['Name'],'icon':item.get('Icon',''),'path':str(path)}
            except (OSError,ValueError,KeyError,configparser.Error):continue
    return dict(sorted(result.items(),key=lambda pair:pair[1]['name'].casefold()))
def app_icon(item):
    name=item.get('icon','')
    image=QIcon(name) if name.startswith('/') else QIcon.fromTheme(name)
    return image if not image.isNull() else icon('apps')
def launch(d,key):
    item=entries().get(key)
    if not item:return d.error('This application is no longer installed.')
    if not shutil.which('gio'):return d.error('The Linux application launcher (gio) is unavailable.')
    ok,_=QProcess.startDetached('gio',['launch',item['path']])
    if not ok:d.error('Could not launch '+item['name'])
def shortcut(d,key):
    item=entries().get(key)
    if not item:return d.error('This application is no longer installed.')
    name=''.join(c for c in item['name'] if c not in '/\\' and ord(c)>=32).strip('. ')[:100] or 'Application'
    folder=d.disk.root/'Desktop';path=folder/(name+SUFFIX)
    try:
        with path.open('x',encoding='utf-8') as f:json.dump({'id':key},f)
    except FileExistsError:return d.error('A shortcut with that name already exists.')
    except OSError as ex:return d.error(ex)
    d.disk_changed.emit()
def shortcut_entry(path):
    try:
        if path.suffix!=SUFFIX or path.stat().st_size>4096:return None
        key=json.loads(path.read_text())['id']
        return entries().get(key) if isinstance(key,str) else None
    except (OSError,ValueError,KeyError,TypeError):return None
def open_shortcut(d,path):
    item=shortcut_entry(path)
    if item:return launch(d,item['id'])
    d.error('This shortcut points to an unavailable application.')
def populate_menu(d,menu):
    items=entries()
    if not items:return
    sub=menu.addMenu('Installed Linux Applications')
    for key,item in items.items():
        sub.addAction(app_icon(item),item['name'],lambda checked=False,k=key:launch(d,k))
