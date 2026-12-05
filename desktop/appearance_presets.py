"""Portable, data-only Macaque Classic appearance presets.

This is an original implementation. Presets carry no scripts, paths or executable resources.
"""
import json
import os
import re
from pathlib import Path

FORMAT = "macaque-classic-appearance"
SUFFIX = ".macaque-theme"
DEFAULTS = {
    "mode": "light",
    "accent": "#287f70",
    "color": "#7385b8",
    "pattern": "Solid",
    "wallpaper": "Lagoon",
    "window_buttons": "Classic",
    "window_button_side": "Left",
    "sync_strip": True,
    "compact_bar": True,
    "sounds_enabled": True,
}
CHOICES = {
    "mode": ("light", "dark"),
    "pattern": ("Solid", "Pinstripes", "Dither", "Grid"),
    "wallpaper": ("", "Lagoon", "Afterglow", "Lunar Peaks", "Midnight Orbit", "Platinum Weave", "Macaque Grove"),
    "window_buttons": ("Classic", "Traffic lights"),
    "window_button_side": ("Left", "Right"),
}
COLOR_KEYS = {"accent", "color"}
BOOLEAN_KEYS = {"sync_strip", "compact_bar", "sounds_enabled"}


def validate(data):
    """Return only approved desktop preference keys after strict schema validation."""
    if not isinstance(data, dict) or data.get("format") != FORMAT or type(data.get("version")) is not int or data["version"] != 1:
        raise ValueError("Not a supported Macaque Classic appearance preset.")
    name = data.get("name")
    if not isinstance(name, str) or not 1 <= len(name) <= 60 or any(ord(ch) < 32 for ch in name):
        raise ValueError("Theme name must contain 1–60 printable characters.")
    settings = data.get("settings")
    if not isinstance(settings, dict) or not settings or set(settings) - set(DEFAULTS):
        raise ValueError("Theme contains missing or unrecognized appearance settings.")
    for key, value in settings.items():
        if key in BOOLEAN_KEYS:
            if type(value) is not bool:
                raise ValueError("Invalid boolean setting: " + key)
        elif key in COLOR_KEYS:
            if not isinstance(value, str) or not re.fullmatch(r"#[0-9a-fA-F]{6}", value):
                raise ValueError("Invalid color: " + key)
        elif key in CHOICES:
            if not isinstance(value, str) or value not in CHOICES[key]:
                raise ValueError("Invalid theme selection: " + key)
        else:
            raise ValueError("Unsupported setting: " + key)
    return name, dict(settings)


def snapshot(state, name="Custom Appearance"):
    """Capture only allowlisted preferences; never include user files or secrets."""
    if not isinstance(state, dict):
        raise ValueError("Invalid desktop preference state.")
    settings = {}
    for key, default in DEFAULTS.items():
        candidate = state.get(key, default)
        probe = {"format": FORMAT, "version": 1, "name": "Validation", "settings": {key: candidate}}
        try:
            validate(probe)
            settings[key] = candidate
        except ValueError:
            settings[key] = default
    document = {"format": FORMAT, "version": 1, "name": name, "settings": settings}
    validate(document)
    return document


def export_preset(path, state, name="Custom Appearance"):
    """Write a new private file only; never replace an existing preset."""
    path = Path(path)
    if path.suffix.lower() != SUFFIX:
        raise ValueError("Choose a .macaque-theme filename.")
    document = snapshot(state, name)
    fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            json.dump(document, stream, indent=2, ensure_ascii=False)
            stream.write("\n")
    except BaseException:
        path.unlink(missing_ok=True)
        raise
    return str(path)


def _unique_pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Theme has duplicate JSON fields.")
        result[key] = value
    return result


def read_preset(path):
    path = Path(path)
    if path.suffix.lower() != SUFFIX:
        raise ValueError("Only Macaque appearance presets are accepted.")
    if path.stat().st_size > 16384:
        raise ValueError("Appearance preset exceeds 16 KB.")
    try:
        data = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=_unique_pairs)
    except (UnicodeError, json.JSONDecodeError) as exc:
        raise ValueError("Appearance preset is not valid UTF-8 JSON.") from exc
    return validate(data)
