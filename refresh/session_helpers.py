"""Best-effort startup services and bounded cleanup for the native session."""
import subprocess

def note(log, message):
    log.write((message + '\n').encode('utf-8', errors='replace'))

def run_optional(label, argv, env, log, timeout, *, runner=subprocess.run):
    try:
        result = runner(argv, env=env, stdout=log, stderr=log, timeout=timeout, check=False)
    except (OSError, subprocess.SubprocessError) as exc:
        note(log, f'{label} unavailable ({type(exc).__name__}); continuing startup.')
        return False
    if result.returncode:
        note(log, f'{label} exited with status {result.returncode}; continuing startup.')
        return False
    return True

def start_optional(label, argv, env, log, children, *, spawn=subprocess.Popen):
    try:
        child = spawn(argv, env=env, stdout=log, stderr=log)
    except (OSError, subprocess.SubprocessError) as exc:
        note(log, f'{label} unavailable ({type(exc).__name__}); continuing startup.')
        return False
    children.append(child)
    return True

def stop_child(child, log, *, grace=4, kill_grace=2):
    """Stop only an owned child; a disappearing or stubborn helper must not block exit."""
    try:
        if child.poll() is not None:
            return True
        try:
            child.terminate()
        except ProcessLookupError:
            pass
        try:
            child.wait(timeout=grace)
            return True
        except subprocess.TimeoutExpired:
            try:
                child.kill()
            except ProcessLookupError:
                pass
            child.wait(timeout=kill_grace)
            return True
    except (OSError, subprocess.SubprocessError) as exc:
        note(log, f'Session child cleanup incomplete ({type(exc).__name__}).')
        return False

def stop_children(children, log):
    for child in reversed(children):
        stop_child(child, log)
