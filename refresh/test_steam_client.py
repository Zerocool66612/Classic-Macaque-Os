"""Regression for the native Steam client, custom entries and existing game shortcuts."""
import ast,os,tempfile
from pathlib import Path
from textwrap import indent
from unittest.mock import Mock,patch
from steam_client import native_client

with tempfile.TemporaryDirectory() as tmp:
    root=Path(tmp)
    desktop=root/'steam.desktop'
    def configure(command,extra=''):
        desktop.write_text('[Desktop Entry]\nType=Application\nName=Steam\nExec='+command+'\n'+extra)
    item={'id':'steam.desktop','path':str(desktop)}
    env={'PATH':'/usr/bin'}
    with patch('steam_client.shutil.which',return_value='/usr/games/steam'):
        configure('/usr/games/steam %U','PrefersNonDefaultGPU=true\n')
        assert native_client(item,None,env)=='/usr/games/steam'
        # Files, game URIs, custom launch flags, wrappers and non-native exports stay with the existing dispatcher.
        assert native_client(item,'/tmp/game.file',env) is None
        assert native_client(dict(item,id='Game.desktop'),None,env) is None
        for command in ('/usr/games/steam steam://rungameid/208580','/usr/games/steam -silent %U','sh -c steam','flatpak run com.valvesoftware.Steam'):
            configure(command)
            assert native_client(item,None,env) is None, command
        for extra in ('DBusActivatable=true\n','Path=/tmp\n'):
            configure('/usr/games/steam %U',extra)
            assert native_client(item,None,env) is None
        configure('/usr/games/steam %U')
        flatpak=root/'flatpak'/'steam.desktop';flatpak.parent.mkdir()
        flatpak.write_text(desktop.read_text())
        assert native_client(dict(item,path=str(flatpak)),None,env) is None
        with patch('steam_client.shutil.which',return_value='/snap/bin/steam'):
            assert native_client(item,None,env) is None
        # Execute the guarded branch of the actual patched launcher, with a fake process.
        source=Path(__file__).with_name('linux_apps.py').read_text()
        launch=next(n for n in ast.parse(source).body if isinstance(n,ast.FunctionDef) and n.name=='launch')
        idx=next(i for i,n in enumerate(launch.body) if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='direct_steam' for t in n.targets))
        script=ast.unparse(ast.Module(body=launch.body[idx-1:idx+2],type_ignores=[]))
        scope={'QProcess':Mock(),'Path':Path,'os':os}
        exec('def simulate(d,item,path=None):\n'+indent(script,'    ')+'\n    return "fallback"',scope)
        process=scope['QProcess'].startDetached;process.return_value=(True,123)
        d=Mock()
        assert scope['simulate'](d,item) is None
        process.assert_called_once_with('/usr/games/steam',[],str(Path.home()))
        d.play_sound.assert_called_once_with('open')
        process.reset_mock()
        assert scope['simulate'](d,dict(item,id='Game.desktop'))=='fallback'
        process.assert_not_called()
        process.return_value=(False,0)
        scope['simulate'](d,item)
        d.error.assert_called_once()
print('PASS: native Steam client starts directly; game, Flatpak, custom and file dispatch remain untouched.')
