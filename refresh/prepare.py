from pathlib import Path
import shutil
def edit(file,old,new):
    p=Path(file)
    s=p.read_text()
    assert s.count(old)==1,(file,old)
    p.write_text(s.replace(old,new))

shutil.copyfile('refresh/gaming_mode.py','desktop/gaming_mode.py')
power='desktop/wayland_power.py'
edit(power,'def idle_command(values,battery):','def idle_command(values,battery,gaming=False):')
edit(power,'    if dim!=9:', '    if gaming:return args\n    if dim!=9:')
edit(power,'    running=True;child=None;previous=None','''    import gaming_mode as games
    active=None
    inhibitor=None
    running=True;child=None;previous=None''')
edit(power,'            values=preferences();key=(tuple(sorted(values.items())),battery)','''            candidate=None if games.flag().exists() else games.detect(active)
            if bool(candidate)!=bool(active):
                if candidate:
                    inhibitor=games.inhibit()
                    dim(True)
                else:
                    games.release(inhibitor)
                    inhibitor=None
            active=candidate
            values=preferences();key=(tuple(sorted(values.items())),battery,bool(active))''')
edit(power,'subprocess.Popen(idle_command(values,battery))','subprocess.Popen(idle_command(values,battery,bool(active)))')
edit(power,'    finally:\n        if child','    finally:\n        games.release(inhibitor)\n        if child')
edit('desktop/power_panel.py','        form=QFormLayout();v.addLayout(form);self.fields={}', '''        import gaming_mode
        gaming=QCheckBox('Gaming Mode · pause idle timers during Steam games')
        gaming.setChecked(not gaming_mode.flag().exists())
        gaming.setToolTip('Applies to detected Steam and Proton games. Manual lock and lid settings still work.')
        gaming.toggled.connect(gaming_mode.set_enabled)
        v.addWidget(gaming)
        form=QFormLayout();v.addLayout(form);self.fields={}''')
edit('desktop/update_backend.py','50*1024*1024','128*1024*1024')
for name in ['macaque-login','macaque-lock']:
    dest='iso/wayland/'+name+('.py' if name.endswith('login') else '')
    shutil.copyfile('verified/usr/local/bin/'+name,dest)
assert 'bind(self,avatar)' in Path('iso/wayland/macaque-login.py').read_text()
assert 'macaque-portraits' in Path('iso/wayland/macaque-lock').read_text()
setup=Path('verified/DEBIAN/postinst').read_text().split("<<'PYAV'\n",1)[1].split('\nPYAV',1)[0]
assert 'macaque-portraits' in setup
Path('iso/portraits.py').write_text(setup+'\n')
edit('build-desktop-deb.py',' if command -v fc-cache', ' /usr/bin/python3 -I /usr/local/libexec/macaque-portraits.py\n if command -v fc-cache')
edit('iso/stage-wayland.py',"    put('usr/local/bin/macaque-login'", """    put('usr/local/libexec/macaque-portraits.py','portraits.py')
    unit=dest/'etc/systemd/system/macaque-portraits.service'
    unit.parent.mkdir(parents=True,exist_ok=True)
    unit.write_text('[Unit]\\nDescription=Prepare Macaque account picture folders\\nBefore=greetd.service\\n[Service]\\nType=oneshot\\nExecStart=/usr/bin/python3 -I /usr/local/libexec/macaque-portraits.py\\n')
    link=unit.parent/'multi-user.target.wants'/unit.name
    link.parent.mkdir(parents=True,exist_ok=True)
    if not link.is_symlink():link.symlink_to('../'+unit.name)
    put('usr/local/bin/macaque-login'""")
import sys,tempfile
sys.path.insert(0,str(Path('desktop').resolve()))
import gaming_mode as gm,wayland_power as wp
with tempfile.TemporaryDirectory() as t:
    root=Path(t)
    p=root/'123'
    p.mkdir()
    (p/'comm').write_text('steam')
    (p/'environ').write_bytes(b'SteamGameId=7777')
    assert gm.detect(root=root) is None
    (p/'comm').write_text('game.exe')
    assert gm.detect(root=root)==p
    (p/'environ').write_bytes(b'STEAM_COMPAT_APP_ID=7777')
    assert gm.detect(root=root)==p
    (p/'environ').unlink()
    assert gm.detect(p,root) is None
    for battery in (True,False):
        vals=dict(blank_ac=10,blank_battery=5,dim_ac=120,dim_battery=60)
        normal=wp.idle_command(vals,battery)
        play=wp.idle_command(vals,battery,True)
        assert 'timeout' not in play and 'before-sleep' in play and '/usr/local/bin/macaque-lock' in play
        assert normal.count('timeout')==2 and normal==wp.idle_command(vals,battery,False)
