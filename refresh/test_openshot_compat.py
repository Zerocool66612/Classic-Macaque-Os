"""Regression checks: only the installed native OpenShot desktop entry is affected."""
from pathlib import Path
import tempfile
from unittest.mock import patch,Mock
from linux_app_compat import openshot_command
import linux_apps

with tempfile.TemporaryDirectory() as tmp:
    root=Path(tmp)
    native=root/'org.openshot.OpenShot.desktop'
    native.write_text('[Desktop Entry]\nName=OpenShot Video Editor\nExec=openshot-qt %F\n')
    native_entry={'id':native.name,'name':'OpenShot Video Editor','path':str(native)}
    other=root/'another.desktop'
    other.write_text('[Desktop Entry]\nName=Other\nExec=other %F\n')
    other_entry={'id':other.name,'name':'Other','path':str(other)}
    flatpak=root/'flatpak';flatpak.mkdir()
    exported=flatpak/native.name;exported.write_text('[Desktop Entry]\nExec=flatpak run --command=openshot-qt org.openshot.OpenShot\n')
    with patch('linux_app_compat.shutil.which',return_value='/usr/bin/openshot-qt'):
        assert openshot_command(native_entry)==['/usr/bin/env','QT_QPA_PLATFORM=xcb','/usr/bin/openshot-qt']
        assert openshot_command(other_entry) is None
        assert openshot_command({'path':str(exported)}) is None
        with patch('linux_apps.entries',return_value={native.name:native_entry,other.name:other_entry}), patch('linux_apps.QProcess.startDetached',return_value=(True,123)) as start:
            d=Mock()
            linux_apps.launch(d,native.name)
            start.assert_called_once_with('/usr/bin/env',['QT_QPA_PLATFORM=xcb','/usr/bin/openshot-qt'])
            start.reset_mock()
            linux_apps.launch(d,other.name)
            start.assert_called_once_with('gio',['launch',str(other)])
            d.error.assert_not_called()
    with patch('linux_app_compat.shutil.which',return_value=None):
        assert openshot_command(native_entry) is None
print('PASS: native OpenShot uses XWayland; unrelated desktop and Flatpak entries are unchanged')
