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
        installer.open_package(d,path);confirm.assert_called_once();start.assert_not_called()
        installer.open_package(d,bad);d.error.assert_called_once();start.assert_not_called()
        d.error.reset_mock()
        confirm.return_value=True
        installer.open_package(d,path);start.assert_called_once_with(d,info)
        start.reset_mock()
        installer.open_package(d,desktop_update)
        d.launch.assert_called_once_with('Software Update')
        panel=d.launch.return_value.content
        panel.run.assert_called_once_with({'action':'inspect','path':str(desktop_update)},panel.offer_install)
        start.assert_not_called()
    with patch.object(installer,'installed_session',return_value=False),patch.object(installer,'confirm') as confirm:
        installer.open_package(d,path);confirm.assert_not_called();d.error.assert_called_once()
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
