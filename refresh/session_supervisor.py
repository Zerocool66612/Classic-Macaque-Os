"""Bounded recovery of the desktop process without restarting the compositor."""
import signal
import subprocess


def supervise(argv, env, log, *, allow_recovery=True, spawn=subprocess.Popen):
    child = None
    stopping = False
    def stop(*_):
        nonlocal stopping
        stopping = True
        if child is not None and child.poll() is None:
            child.terminate()
    old = {sig: signal.signal(sig, stop) for sig in (signal.SIGTERM, signal.SIGINT, signal.SIGHUP)}
    try:
        current = dict(env)
        for attempt in range(2):
            if stopping:
                return 0
            child = spawn(argv, env=current, stdout=log, stderr=log)
            if stopping and child.poll() is None:
                child.terminate()
            code = child.wait()
            if stopping:
                return 0
            if (code in (0, -signal.SIGTERM, -signal.SIGINT, -signal.SIGHUP) or not allow_recovery
                    or current.get('MACAQUE_SAFE_SESSION') == '1' or attempt):
                return code
            log.write(('Desktop exited unexpectedly (%s); attempting one safe-session restart.\n' % code).encode())
            current = dict(current, MACAQUE_SAFE_SESSION='1')
        return code
    finally:
        try:
            if child is not None and child.poll() is None:
                child.terminate()
                try:child.wait(timeout=4)
                except subprocess.TimeoutExpired:child.kill();child.wait()
        finally:
            for sig, handler in old.items():signal.signal(sig, handler)
