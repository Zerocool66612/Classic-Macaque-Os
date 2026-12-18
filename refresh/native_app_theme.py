"""Use the installed platform theme for native Linux desktop-entry launches.

Do not inject a stylesheet or alter an application's settings: custom skins
can still take precedence. The Qt platform theme is not a display backend.
"""
import configparser
from pathlib import Path
import shlex

THEMES = {'classic': 'Macaque Classic', 'light': 'Macaque Light', 'dark': 'Macaque Dark'}
EXCLUDED = {'steam', 'steam-launcher', 'flatpak', 'snap', 'env', 'sh', 'bash',
            'dash', 'zsh', 'wine', 'wine64', 'wine-stable', 'lutris',
            'heroic', 'gamescope', 'bottles', 'proton', 'umu-run'}

def native_entry(item):
    """Avoid sandbox exports, games and ambiguous launch wrappers."""
    path = Path(item.get('path', ''))
    try:
        resolved = path.resolve()
        if any(part.casefold() in ('flatpak', 'snap') for part in resolved.parts + path.parts):
            return False
        parser = configparser.ConfigParser(interpolation=None, strict=False)
        with path.open(encoding='utf-8') as f:
            parser.read_file(f)
        entry = parser['Desktop Entry']
        if entry.getboolean('DBusActivatable', fallback=False):
            # A pre-existing D-Bus service cannot inherit launch-local variables.
            return False
        args = shlex.split(entry['Exec'])
        if not args:
            return False
        executable = Path(args[0])
        name = executable.name.casefold()
        if (name in EXCLUDED or name.endswith('.appimage') or
                name.startswith(('steam-', 'wine-', 'proton-')) or
                any(part.casefold() in ('snap', 'flatpak') for part in executable.parts) or
                any(a.startswith(('steam://', 'com.valvesoftware.Steam')) for a in args[1:])):
            return False
        return True
    except (OSError, ValueError, KeyError, configparser.Error):
        return False

def launch_environment(state, key, item, env):
    """Apply the selected theme without changing QT_QPA_PLATFORM or arguments."""
    cfg = state.get('external544', {})
    profile = cfg.get('apps', {}).get('linux:' + str(key), 'auto')
    if (not cfg.get('on', True) or not cfg.get('native_theme', True)
            or profile in ('original', 'electron') or not native_entry(item)):
        return env
    mode = cfg.get('mode', 'desktop')
    if mode == 'desktop':
        mode = state.get('mode', 'classic')
    result = dict(env)
    # Preserve a per-app Macaque GTK override already created by external544.
    if not result.get('GTK_THEME', '').startswith('Macaque544-'):
        result['GTK_THEME'] = THEMES.get(mode, THEMES['classic'])
    # The same plugin key is supported by both Debian Qt 5 and Qt 6.
    # Preserve explicit platform-theme selections made by the caller.
    if not result.get('QT_QPA_PLATFORMTHEME'):
        result['QT_QPA_PLATFORMTHEME'] = 'gtk3'
    return result
