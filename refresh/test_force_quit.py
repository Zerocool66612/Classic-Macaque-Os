import os
import signal
import subprocess
import tempfile
import time
from pathlib import Path
from unittest.mock import patch
import force_quit as f

with tempfile.TemporaryDirectory() as folder:
    root = Path(folder)
    p = root/'123'
    p.mkdir()
    (p/'status').write_text('Uid:\t1000\t1000\t1000\t1000\n')
    (p/'stat').write_text('123 (Trainer) S 2 ' + '0 '*17 + '456 0\n')
    (p/'exe').symlink_to('/usr/bin/wine')
    (p/'comm').write_text('Trainer.exe')
    (p/'cmdline').write_bytes(b'C:\\Games\\Trainer.exe\0')
    (p/'environ').write_bytes(b'DISPLAY=:9\0')
    def inspect(**kwargs):
        return f.inspect(123, root=root, uid=kwargs.pop('uid',1000),
                         excluded=kwargs.pop('excluded',set()), env={'DISPLAY':':9'}, **kwargs)
    a = inspect()
    assert a and a.name == 'Trainer.exe' and a.started == 456, a
    assert inspect(uid=0) is None
    assert inspect(excluded={123}) is None
    (p/'cmdline').write_bytes(b'/opt/macaque-classic/desktop.py\0')
    assert inspect() is None
    (p/'cmdline').write_bytes(b'labwc\0')
    assert inspect() is None
    (p/'cmdline').write_bytes(b'trainer.exe\0')
    (p/'environ').write_bytes(b'DISPLAY=:4\0')
    assert inspect() is None
    (p/'environ').write_bytes(b'DISPLAY=:9\0')
    (p/'status').write_text('Uid:\t1000\t0\t1000\t1000\n')
    assert inspect() is None
    with patch.object(f.os,'pidfd_open',return_value=17), patch.object(f.os,'close') as close, patch.object(f.signal,'pidfd_send_signal') as send, patch.object(f,'inspect',return_value=a):
        f.stop(a, True)
        send.assert_called_once_with(17,signal.SIGKILL)
        close.assert_called_once_with(17)
    with patch.object(f.os,'pidfd_open',return_value=17), patch.object(f.os,'close') as close, patch.object(f.signal,'pidfd_send_signal') as send, patch.object(f,'inspect',return_value=None):
        try:
            f.stop(a)
        except RuntimeError:
            pass
        else:
            raise AssertionError('stale PID was accepted')
        send.assert_not_called()
        close.assert_called_once_with(17)

# Exercise actual Linux pidfd behavior on a disposable child, never another app.
if os.getuid() != 0:
    with patch.dict(os.environ, {'DISPLAY':':987'}):
        child = subprocess.Popen(['sleep','30'])
        try:
            for _ in range(50):
                a = f.inspect(child.pid)
                if a:
                    break
                time.sleep(.02)
            assert a
            f.stop(a, True)
            assert child.wait(timeout=3) == -signal.SIGKILL
        finally:
            if child.poll() is None:
                child.kill()
                child.wait()
print('PASS: process filtering, protected processes, session identity, stale PID, exact pidfd signal')
