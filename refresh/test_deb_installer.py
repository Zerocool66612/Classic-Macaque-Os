"""Real dpkg inspection and mocked privilege boundary; never installs anything."""
import ast
import subprocess
import tempfile
from pathlib import Path
from unittest.mock import Mock, patch
import deb_installer as installer

def make_deb(root, name, filename):
    source=root/name
    (source/'DEBIAN').mkdir(parents=True)
    (source/'DEBIAN/control').write_text('Package: '+name+'\nVersion: 1.2.3\nArchitecture: all\nMaintainer: Test <test@example.org>\nDescription: fixture\n')
    path=root/filename
    subprocess.run(['dpkg-deb','--build',str(source),str(path)],check=True,capture_output=True)
    return path

with tempfile.TemporaryDirectory() as temp:
    root=Path(temp)
    path=make_deb(root,'macaque-test','test file; & name.deb')
    desktop_update=make_deb(root,'macaque-classic','desktop.deb')
    bad=root/'bad.deb';bad.write_text('not a package')
    info=installer.inspect_package(path)
    assert info['package']=='macaque-test' and info['version']=='1.2.3' and info['architecture']=='all'
    command=installer.install_command(info['path'])
    assert command==['/usr/bin/sudo','--','/usr/bin/apt-get','--no-remove','install',str(path)]
    d=Mock()
    with patch.object(installer,'installed_session',return_value=True),patch.object(installer,'confirm',return_value=False) as confirm,patch.object(installer,'start_terminal') as start:
        installer.begin_install(d,path);confirm.assert_called_once();start.assert_not_called()
        installer.begin_install(d,bad);d.error.assert_called_once();start.assert_not_called()
        d.error.reset_mock()
        confirm.return_value=True
        installer.begin_install(d,path);start.assert_called_once_with(d,info)
        start.reset_mock()
        installer.begin_install(d,desktop_update)
        d.launch.assert_called_once_with('Software Update')
        panel=d.launch.return_value.content
        panel.run.assert_called_once_with({'action':'inspect','path':str(desktop_update)},panel.offer_install)
        start.assert_not_called()
    with patch.object(installer,'installed_session',return_value=False),patch.object(installer,'confirm') as confirm:
        installer.begin_install(d,path);confirm.assert_not_called();d.error.assert_called_once()
    import sys
    from types import SimpleNamespace
    preview=Mock()
    with patch.object(installer,'installed_session',return_value=True),patch.dict(sys.modules,{'deb_drag_ui':SimpleNamespace(show_installer=preview)}),patch.object(installer,'begin_install') as begin:
        installer.open_package(d,path)
        preview.assert_called_once_with(d,info);begin.assert_not_called()
    folder=root/'Applications';folder.mkdir()
    d.disk.root=root;d.disk.writable_folder.side_effect=ValueError("This system item is protected.")
    app_path=root/'example.desktop'
    # Only desktop entries owned by the package get a shortcut; never overwrite.
    with patch.object(installer,'installed_package',return_value=True),patch.dict(sys.modules,{'linux_apps':SimpleNamespace(SUFFIX='.macaque-launcher',entries=lambda:{'test.desktop':{'name':'Test App','path':'/usr/share/applications/test.desktop'},'other.desktop':{'name':'Other','path':'/usr/share/applications/other.desktop'}})}),patch.object(installer.subprocess,'run',return_value=SimpleNamespace(stdout='/usr/share/applications/test.desktop\n')):
        assert installer.register_shortcuts(d,info)==1
        assert installer.register_shortcuts(d,info)==1
        assert len(list(folder.iterdir()))==1
        assert 'test.desktop' in (folder/'Test App.macaque-launcher').read_text()
    # Execute the actual Desktop.open_document method in isolation, no Qt or host install.
    tree=ast.parse(Path(__file__).with_name('desktop.py').read_text())
    cls=next(n for n in tree.body if isinstance(n,ast.ClassDef) and n.name=='Desktop')
    method=next(n for n in cls.body if isinstance(n,ast.FunctionDef) and n.name=='open_document')
    import sys
    env={'Path':Path}
    exec(compile(ast.Module(body=[method],type_ignores=[]),'<desktop-route>','exec'),env)
    with patch.dict(sys.modules,{'linux_apps':Mock(SUFFIX='.macaque-launcher'),
                                 'classic_files':Mock(is_alias=Mock(return_value=False))}),patch.object(installer,'open_package') as route:
        env['open_document'](d,path)
        route.assert_called_once_with(d,path)
print('PASS: Debian metadata, cancel, install argv, desktop updater, live guard and actual file opening route')
