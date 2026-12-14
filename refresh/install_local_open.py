"""Register session-specific MIME handlers in both installer and desktop update."""
from pathlib import Path
import shutil
def change(file,a,b,count=1):
    p=Path(file)
    s=p.read_text()
    assert s.count(a)==count,(file,a)
    p.write_text(s.replace(a,b))
shutil.copyfile('refresh/local_open.py','desktop/local_open.py')
sc='desktop/session_control.py'
change(sc,'def decode_action(data):','''def local_request(action):
    if not action.startswith('local:'):return False
    from local_open import local_path
    local_path(action[6:])
    return len(action.encode())<=8191

def decode_action(data):''')
change(sc,'if len(data)>64 or','if len(data)>8192 or (len(data)>64 and not data.startswith(b"local:")) or')
change(sc,"action=data.split(b'\\n',1)[0].decode(errors='replace')","action=data[:-1].decode() if data.endswith(b'\\n') else ''")
change(sc,'if action not in ACTIONS:', 'if action not in ACTIONS and not local_request(action):',2)
change(sc,'if len(b)>64:', 'if len(b)>8192:')
change(sc,'                def launch():','''                def launch():
                    if action.startswith('local:'):
                        from local_open import dispatch
                        return dispatch(desktop,action[6:])''')
change('desktop/test_wayland.py','  server.close()',"""  with patch('local_open.dispatch') as opened:
   name='/tmp/Steam Library/steamapps/common/A Game'
   assert send(('local:'+name+'\\n').encode())==b'ok\\n'
   opened.assert_called_once_with(d,name)
   assert send(b'local:https://example.org/\\n')==b'error\\n'
   assert send(b'local:relative\\n')==b'error\\n'
   assert opened.call_count==1
  server.close()""")
mapping=['[Default Applications]']
stage=[]
for name,label,icon,types in [
    ('files','Macaque Files','system-file-manager',['inode/directory']),
    ('text','Macaque Text','accessories-text-editor',['text/plain','text/x-log','text/x-ini','text/markdown'])]:
    entry='macaque-'+name+'-local.desktop'
    Path('iso',entry).write_text('[Desktop Entry]\nType=Application\nName='+label+'\nIcon='+icon+'\nNoDisplay=true\nTerminal=false\nExec=/usr/bin/python3 /opt/macaque-classic/local_open.py %f\nMimeType='+';'.join(types)+';\n')
    stage.append("    put('usr/share/applications/"+entry+"','"+entry+"')")
    mapping.extend(t+'='+entry+';' for t in types)
Path('iso/macaque-mimeapps.list').write_text('\n'.join(mapping)+'\n')
stage.append("    put('etc/xdg/macaque-mimeapps.list','macaque-mimeapps.list')")
change('iso/stage-wayland.py',"    put('usr/local/bin/macaque-login'",'\n'.join(stage)+"\n    put('usr/local/bin/macaque-login'")
for package in ['xdg-utils','desktop-file-utils']:
    p=Path('iso/packages.txt')
    if package not in p.read_text().split():
        with p.open('a') as f:f.write('\n'+package+'\n')
change('build-desktop-deb.py','dependencies=[',"dependencies=['xdg-utils','desktop-file-utils']+[")
