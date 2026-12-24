"""Patch the final packaged lock launcher and user-session controls."""
from pathlib import Path
import ast
import subprocess

def replace(s, old, new):
    assert s.count(old) == 1, old
    return s.replace(old, new, 1)

LOCK_PREFLIGHT = '''# Best effort: close Macaque-owned menu popups before acquiring the session lock.
# A failed/unresponsive desktop must never prevent the actual lock request.
if [ -n "${XDG_RUNTIME_DIR:-}" ] && [ -x /usr/local/bin/macaque-action ]; then
  if timeout 1s /usr/local/bin/macaque-action prepare-lock >/dev/null 2>&1; then
    sleep 0.15
  else
    logger -t macaque-lock 'Desktop popup preflight unavailable; continuing to lock' || true
  fi
fi
engine=gtklock
engine_file="${XDG_CONFIG_HOME:-$HOME/.config}/macaque/lock-engine"
if [ -r "$engine_file" ]; then read -r engine < "$engine_file" || true; fi
case "$engine" in
  gtklock|swaylock) ;;
  *) engine=gtklock ;;
esac
# A stale compatibility preference must not prevent the installed locker running.
if [ "$engine" = swaylock ] && ! command -v swaylock >/dev/null 2>&1; then
  engine=gtklock
fi
if [ "$engine" = gtklock ] && command -v gtklock >/dev/null 2>&1; then
  logger -t macaque-lock 'Requesting GTKLock session lock' || true'''

def patch_launcher(s):
    s=replace(s,'if command -v gtklock >/dev/null 2>&1; then',LOCK_PREFLIGHT)
    # The prior release provided a theme-matched swaylock fallback.
    line='theme=classic\nif [ -r "${XDG_CONFIG_HOME:-$HOME/.config}/macaque/lock-theme" ]; then'
    # Locate the fallback AFTER the GTK branch, preserving its theme/PAM arguments.
    end=s.find('\nfi\n',s.find('exec gtklock'))
    assert end >= 0 and 'exec swaylock' in s[end:]
    s=s[:end+4]+"\nlogger -t macaque-lock 'Requesting Swaylock session lock' || true\n"+s[end+4:]
    return s

def patch_control(s):
    s=replace(s,"ACTIONS=(", "ACTIONS=('prepare-lock',")
    s=replace(s,'def serve(desktop):','''def close_lock_menus():
    # Only dismiss actual menus; never close an editor, modal dialog or app.
    from PySide6.QtWidgets import QApplication,QMenu
    for _ in range(8):
        menu=QApplication.activePopupWidget()
        if not isinstance(menu,QMenu):break
        menu.close()
        if QApplication.activePopupWidget() is menu:break

def serve(desktop):''')
    # Handle before acknowledging; the launcher performs a small settling delay.
    s=replace(s,"                b.clear()\n                c.write(b'ok\\n');c.flush();c.disconnectFromServer()","""                b.clear()
                if action=='prepare-lock':
                    try:close_lock_menus()
                    except Exception:
                        c.write(b'error\\n');c.flush();c.disconnectFromServer();return
                    c.write(b'ok\\n');c.flush();c.disconnectFromServer();return
                c.write(b'ok\\n');c.flush();c.disconnectFromServer()""")
    ast.parse(s)
    return s

def patch_panel(s):
    s=replace(s,"        form=QFormLayout();v.addLayout(form);self.fields={}","""        form=QFormLayout();v.addLayout(form);self.fields={}
        from lock_preferences import preferred_engine,set_engine
        self.lock_engine=QComboBox()
        self.lock_engine.addItem('Themed (GTKLock)','gtklock')
        self.lock_engine.addItem('Compatibility (Swaylock)','swaylock')
        self.lock_engine.setCurrentIndex(self.lock_engine.findData(preferred_engine()))
        self.lock_engine.setToolTip('Both require your password. Compatibility mode uses the simpler Wayland locker.')
        def change_lock_engine(_):
            try:set_engine(self.lock_engine.currentData())
            except OSError as ex:
                self.status.setText('Could not save the lock-screen preference: '+str(ex))
                self.lock_engine.blockSignals(True)
                self.lock_engine.setCurrentIndex(self.lock_engine.findData(preferred_engine()))
                self.lock_engine.blockSignals(False)
            else:self.status.setText('Lock screen preference saved; applies to the next lock.')
        self.lock_engine.currentIndexChanged.connect(change_lock_engine)
        form.addRow('Lock screen',self.lock_engine)""")
    ast.parse(s)
    return s

def main():
    p=Path('iso/wayland/macaque-lock')
    s=patch_launcher(p.read_text())
    subprocess.run(['sh','-n'],input=s,text=True,check=True)
    p.write_text(s)
    for name,fn in [('session_control.py',patch_control),('power_panel.py',patch_panel)]:
        p=Path('desktop')/name
        p.write_text(fn(p.read_text()))
    from shutil import copyfile
    copyfile('refresh/lock_preferences.py','desktop/lock_preferences.py')
    # Test the Qt popup handler in the existing installed-greeter regression suite.
    p=Path('desktop/test_appearance_05519.py')
    with p.open('a') as f:
        f.write("""
from PySide6.QtWidgets import QMenu,QDialog
from unittest.mock import patch
from session_control import close_lock_menus,decode_action
assert decode_action(b'prepare-lock\\n')=='prepare-lock'
menu=QMenu()
menu.addAction('Test')
menu.popup(widget.pos())
app.processEvents()
assert menu.isVisible()
with patch.object(QApplication,'activePopupWidget',side_effect=[menu,None,None]):
    close_lock_menus()
assert not menu.isVisible()
dialog=QDialog()
dialog.show()
with patch.object(QApplication,'activePopupWidget',return_value=dialog):
    close_lock_menus()
assert dialog.isVisible()
dialog.close()
print('PASS: lock preparation closes menus only, not dialogs')
""")

if __name__=='__main__':
    main()
