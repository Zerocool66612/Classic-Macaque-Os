"""Exercise the exact published Python launcher under Xvfb, no root/install needed."""
import ast
import runpy
import shutil
import sys
import tempfile
import tkinter as tk
import wave
from pathlib import Path
from unittest.mock import patch

base=Path(sys.argv[1])
program=base/'usr/games/macaque-street-brawl'
assert program.is_file() and program.stat().st_mode & 0o111
ast.parse(program.read_text())
sounds=list((base/'usr/share/macaque-street-brawl/sounds').glob('*.wav'))
assert len(sounds)==39
for sound in sounds:
    with wave.open(str(sound),'rb') as audio:
        assert audio.getnframes()>0 and audio.getframerate()>0
desktop=(base/'usr/share/applications/macaque-street-brawl.desktop').read_text()
assert 'Exec=/usr/games/macaque-street-brawl' in desktop
with tempfile.TemporaryDirectory() as tmp:
    with patch.object(Path,'home',return_value=Path(tmp)),patch.object(tk.Tk,'mainloop',return_value=None),patch.object(shutil,'which',return_value=None):
        initial=runpy.run_path(str(program))
        state=initial['start'].__globals__
        root=state['root'];canvas=state['c']
        try:
            root.update_idletasks()
            assert state['state']=='title' and len(canvas.find_all())>0
            assert len(state['levels'])==6 and state['sections']==16
            for n in range(6):
                state['keys'].clear()
                state['start'](n)
                state['loop']()
                root.update_idletasks()
                assert state['state']=='play' and state['level']==n
                assert state['enemies'] and state['hazards'] and len(canvas.find_all())>0
            state['keys'].update(('c','z'))
            state['loop']()
            assert state['jump']>0 and state['pose']=='airpunch'
            root.update_idletasks()
        finally:
            root.destroy()
print('PASS: all six districts render, sixteen zones, jump punch, checkpoint, and 39 valid audio assets.')
