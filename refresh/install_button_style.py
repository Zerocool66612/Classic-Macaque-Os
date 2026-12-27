"""Integrate rounded Macaque buttons into the common Classic/Light/Dark theme."""
from pathlib import Path
import shutil
import sys
root=Path(sys.argv[1]) if len(sys.argv)>1 else Path('desktop')
here=Path(__file__).resolve().parent

def patch(file,old,new):
    p=root/file;s=p.read_text()
    if s.count(old)!=1:raise ValueError('Missing button style anchor: '+file+': '+old)
    s=s.replace(old,new,1);compile(s,str(p),'exec');p.write_text(s)

shutil.copyfile(here/'button_style.py',root/'button_style.py')
p=root/'theme.py';s=p.read_text()
start=s.index(' QPushButton {{background:{c[\'panel\']};color:')
end=s.index(' QLineEdit,QTextEdit,QPlainTextEdit,QListWidget',start)
s=s[:start]+" {button_css(c,accent)}\n"+s[end:]
# The 0.55 refinement wraps stylesheet() and moves its actual renderer to
# _base_style(). Import inside the renderer, not its wrapper. Fail fast if
# the packaged structure changes again instead of silently skipping this.
renderer="_base_style" if "def _base_style(" in s else "stylesheet"
anchor=f"def {renderer}(mode,accent='#a9d7ff'):\n c=colors(mode)"
assert s.count(anchor)==1, 'Button renderer anchor not found: '+renderer
s=s.replace(anchor, f"def {renderer}(mode,accent='#a9d7ff'):\n from button_style import button_css\n c=colors(mode)",1)
old=" QPushButton:default {{border:2px solid {c['text']};}}\n QPushButton:focus,QToolButton:focus {{outline:1px dotted {c['text']};}}\n"
assert s.count(old)==1;s=s.replace(old,'')
compile(s,str(p),'exec');p.write_text(s)
patch('desktop.py',"app.setStyle('Fusion');app.setStyleSheet(STYLE)","app.setStyle(__import__('button_style').ButtonStyle('Fusion'));app.setStyleSheet(STYLE)")
for file in ('desktop.py','chrome.py'):
    p=root/file;s=p.read_text()
    s=s.replace('border:1px dotted','border:1px solid')
    compile(s,str(p),'exec');p.write_text(s)
print('PASS: integrated rounded beveled buttons with solid keyboard focus in all themes.')
