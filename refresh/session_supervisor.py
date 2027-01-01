"""Bounded recovery of the desktop process without restarting the compositor."""
import signal
import subprocess
from session_helpers import note, stop_child

def supervise(argv, env, log, *, allow_recovery=True, spawn=subprocess.Popen):
    child = None
    stopping = False
    def stop(*_):
        # A signal can arrive during Popen/wait; never operate on a child in the handler.
        nonlocal stopping
        stopping = True
    old = {sig: signal.signal(sig, stop) for sig in (signal.SIGTERM, signal.SIGINT, signal.SIGHUP)}
    try:
        current = dict(env)
        for attempt in range(2):
            if stopping:
                return 0
            child = spawn(argv, env=current, stdout=log, stderr=log)
            while not stopping:
                try:
                    code = child.wait(timeout=0.5)
                    break
                except subprocess.TimeoutExpired:
                    continue
            if stopping:
                return 0
            if (code in (0, -signal.SIGTERM, -signal.SIGINT, -signal.SIGHUP) or not allow_recovery
                    or current.get('MACAQUE_SAFE_SESSION') == '1' or attempt):
                return code
            note(log, f'Desktop exited unexpectedly ({code}); attempting one safe-session restart.')
            current = dict(current, MACAQUE_SAFE_SESSION='1')
        return code
    finally:
        try:
            if child is not None:
                stop_child(child, log)
        finally:
            for sig, handler in old.items():
                signal.signal(sig, handler)
