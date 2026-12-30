"""Add local optional utilities to the existing Extras store and worker."""
from pathlib import Path
import shutil
import sys

root=Path(sys.argv[1]) if len(sys.argv)>1 else Path('desktop')
here=Path(__file__).resolve().parent
base=root/'macaque_extras'

def patch(file, old, new):
    p=base/file
    s=p.read_text()
    if s.count(old)!=1:
        raise ValueError(f'Expected one anchor in {file}: {old}')
    s=s.replace(old,new,1)
    compile(s,str(p),'exec')
    p.write_text(s)

shutil.copyfile(here/'extras_new_tools.py',base/'new_tools.py')
patch('__init__.py','colors=[','from .new_tools import APPS as NEW_APPS, BADGES as NEW_BADGES\nAPPS.update(NEW_APPS)\ncolors=[')
patch('__init__.py',"GAMES[k]['badge'] if k in GAMES else '')","GAMES[k]['badge'] if k in GAMES else NEW_BADGES.get(k,''))")
patch('__init__.py',"self.go=button('Run',self.run);self.save=button('Save as…',self.export)",
      """self.go=button({'photo_fit':'Resize photos','contact_sheet':'Make sheet','subtitle_sync':'Shift timing','text_workshop':'Process text','file_catalog':'Make catalog','palette':'Generate palette'}.get(k,'Run'),self.run);self.save=button('Save as…',self.export)""")
patch('__init__.py',"        if self.ext=='svg':","        if self.ext in ('svg','png'):")
patch('__init__.py',"        self.result.setPlainText('Ready to save a new document.' if self.ext in ('pdf','xlsx') else",
      """        if self.k=='photo_fit':
            import io,zipfile
            with zipfile.ZipFile(io.BytesIO(data)) as archive:
                self.result.setPlainText('Ready to save '+str(len(archive.namelist()))+' resized photo copies in a ZIP.\\n\\n'+'\\n'.join(archive.namelist()))
            return
        self.result.setPlainText('Ready to save a new document.' if self.ext in ('pdf','xlsx','png','zip') else""")
patch('__init__.py',"        if not name:return\n        f=QSaveFile(name)",
      """        if not name:return
        if self.k in NEW_APPS and self.n:
            originals=[Path(self.files.item(i).text()).resolve() for i in range(self.files.count())]
            if Path(name).resolve() in originals:
                self.status.setText('Choose a new file name. Source files are protected.')
                return
        f=QSaveFile(name)""")
# Isolated worker uses an explicit local import path, not user directories.
patch('worker.py',"sys.path.insert(0,str(Path(__file__).parent/'vendor'))",
      """sys.path.insert(0,str(Path(__file__).resolve().parent))
sys.path.insert(0,str(Path(__file__).parent/'vendor'))
import new_tools""")
patch('worker.py','    paths=list(map(Path,files))\n    out=io.BytesIO()',
      """    paths=list(map(Path,files))
    if key in new_tools.APPS:
        return new_tools.work(key,paths,text,mode)
    out=io.BytesIO()""")
credits=base/'CREDITS.txt'
credits.write_text(credits.read_text()+'\nMacaque Photo Fit and Contact Sheet use Pillow (HPND license), supplied by Debian python3-pil. https://python-pillow.org/\nMacaque Subtitle Sync, Text Workshop, File Catalog and Palette use original Python standard-library code.\n')
print('PASS: six new Macaque Extras utilities integrated.')
