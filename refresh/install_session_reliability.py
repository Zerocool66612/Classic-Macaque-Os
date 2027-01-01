"""Harden the assembled Wayland launcher after the earlier refresh layers."""
from pathlib import Path
import re
import shutil
import sys

root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path('desktop')
here = Path(__file__).resolve().parent
p = root / 'wayland_session.py'
s = p.read_text()

def replace(old, new):
    global s
    if s.count(old) != 1:
        raise ValueError(f'Expected one launcher anchor: {old!r}; got {s.count(old)}')
    s = s.replace(old, new, 1)

replace('from pathlib import Path\n', 'from pathlib import Path\nfrom session_helpers import run_optional, start_optional, stop_children\n')
# Preserve the verified DBus environment arguments, including preview and XWayland.
lines = s.splitlines(keepends=True)
dbus = [line for line in lines if "subprocess.run(['dbus-update-activation-environment'," in line]
assert len(dbus) == 1
replace(dbus[0], dbus[0].replace("subprocess.run(", "run_optional('DBus environment', ", 1).replace(',env=env,stdout=log,stderr=log,timeout=10)', ',env,log,timeout=10)'))
# Preserve per-service arguments and any Bluetooth-specific environment from earlier layers.
for token, label in [('lxpolkit', 'Authentication agent'), ('blueman-applet', 'Bluetooth applet'),
                     ('wayland_power.py', 'Power helper'), ('volume_restore.py', 'Volume restore')]:
    matches = [line for line in s.splitlines(keepends=True) if 'children.append(subprocess.Popen(' in line and token in line]
    assert len(matches) == 1, (token, matches)
    line = matches[0]
    updated = re.sub(r'children\.append\(subprocess\.Popen\((.+),env=(.+),stdout=log,stderr=log\)\)', rf"start_optional('{label}', \1, \2, log, children)", line)
    assert updated != line
    replace(line, updated)
display = "                try:subprocess.run([sys.executable,str(ROOT/'display_settings.py'),'--restore'],env=env,stdout=log,stderr=log,timeout=60,check=False)\n                except subprocess.TimeoutExpired:log.write(b'Display initialization timed out; continuing startup.\\n')"
replace(display, "                run_optional('Display initialization',[sys.executable,str(ROOT/'display_settings.py'),'--restore'],env,log,timeout=60)")
cleanup = """            for p in reversed(children):
                if p.poll() is None:
                    p.terminate()
                    try:p.wait(timeout=4)
                    except subprocess.TimeoutExpired:p.kill();p.wait()"""
replace(cleanup, '            stop_children(children,log)')
compile(s, str(p), 'exec')
p.write_text(s)
for name in ('session_helpers.py', 'test_session_helpers.py'):
    shutil.copyfile(here / name, root / name)
print('PASS: isolated startup helper failures and bounded child cleanup integrated.')
