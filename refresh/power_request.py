"""Request exactly one logind power action with normal interactive Polkit authorization."""
import os
import subprocess
import sys

METHODS = {'reboot': 'Reboot', 'poweroff': 'PowerOff'}

def argv(action, env=None):
    env = os.environ if env is None else env
    if action not in METHODS:
        raise ValueError('Unknown power request.')
    if env.get('MACAQUE_NATIVE_SESSION') != '1' or env.get('MACAQUE_PREVIEW_SESSION') == '1':
        raise ValueError('Power actions require a native Macaque session.')
    return ['/usr/bin/busctl', '--system', '--timeout=45s', '--allow-interactive-authorization=yes',
            'call', 'org.freedesktop.login1', '/org/freedesktop/login1',
            'org.freedesktop.login1.Manager', METHODS[action], 'b', 'true']

def request(action, env=None, run=subprocess.run):
    cmd = argv(action, env)
    try:
        reply = run(cmd, capture_output=True, text=True, timeout=50)
    except (OSError, subprocess.TimeoutExpired) as ex:
        raise RuntimeError('Could not confirm the power request: '+str(ex)+'. Check whether the machine is already shutting down before retrying.') from ex
    if reply.returncode:
        detail = (reply.stderr or reply.stdout or 'No error detail returned.').strip()[:4000]
        raise RuntimeError(detail+'\n\nThe login service did not confirm the request. Check for an administrator authentication prompt or another active session. Save your work before using the Recovery Terminal or asking an administrator to restart the system.')

if __name__ == '__main__':
    try:
        request(sys.argv[1] if len(sys.argv)==2 else '')
    except (ValueError, RuntimeError) as ex:
        print(ex, file=sys.stderr); sys.exit(1)
