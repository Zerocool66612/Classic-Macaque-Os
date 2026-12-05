"""Original Macaque appearance preset tests: no Qt, desktop session or root access required."""
import json
import os
import tempfile
import unittest
from pathlib import Path
from appearance_presets import FORMAT, SUFFIX, snapshot, export_preset, read_preset, validate


class AppearancePresetTests(unittest.TestCase):
    def test_roundtrip_and_no_private_state(self):
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / ("My Style" + SUFFIX)
            state = {
                "mode": "dark", "accent": "#AABBCC", "color": "#123abc",
                "window_buttons": "Traffic lights", "window_button_side": "Right",
                "pattern": "Grid", "sounds_enabled": False,
                "wifi_password": "do not export", "recent": ["/home/example/private"],
            }
            export_preset(target, state, "My Style")
            name, loaded = read_preset(target)
            self.assertEqual(name, "My Style")
            self.assertEqual(loaded["mode"], "dark")
            self.assertEqual(loaded["window_button_side"], "Right")
            self.assertNotIn("recent", loaded)
            self.assertNotIn("wifi_password", loaded)
            self.assertNotIn("do not export", target.read_text())
            self.assertEqual(os.stat(target).st_mode & 0o777, 0o600)
            with self.assertRaises(FileExistsError):
                export_preset(target, {}, "No overwrite")

    def test_invalid_inputs(self):
        doc = snapshot({}, "Default")
        self.assertEqual(doc["format"], FORMAT)
        for key, value in (
            ("accent", "not a color"),
            ("mode", "execute"),
            ("window_buttons", ["Classic"]),
            ("sounds_enabled", 1),
            ("wallpaper", "../outside.png"),
        ):
            bad = json.loads(json.dumps(doc))
            bad["settings"][key] = value
            with self.subTest(key=key), self.assertRaises(ValueError):
                validate(bad)
        bad = json.loads(json.dumps(doc))
        bad["settings"]["startup_command"] = "rm -rf something"
        with self.assertRaises(ValueError):
            validate(bad)

    def test_no_large_files_or_duplicate_keys(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / ("Untrusted" + SUFFIX)
            path.write_text("X" * 16385)
            with self.assertRaises(ValueError):
                read_preset(path)
            path.write_text('{"format":"macaque-classic-appearance","version":1,"name":"A","name":"B","settings":{"mode":"light"}}')
            with self.assertRaises(ValueError):
                read_preset(path)

    def test_reject_unexpected_extension(self):
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaises(ValueError):
                export_preset(Path(folder) / "settings.sh", {}, "No")


if __name__ == "__main__":
    unittest.main()
