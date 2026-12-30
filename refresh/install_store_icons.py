"""Install original store icons after the preceding Software Center overlays."""
from pathlib import Path
import shutil
import sys
from generate_store_icons import generate

root=Path(sys.argv[1]) if len(sys.argv)>1 else Path('desktop')
here=Path(__file__).resolve().parent

def patch(file,old,new):
    path=root/file
    text=path.read_text()
    if text.count(old)!=1:
        raise ValueError('Missing or ambiguous store artwork anchor: '+old)
    text=text.replace(old,new,1)
    compile(text,str(path),'exec');path.write_text(text)

shutil.copyfile(here/'store_icons.py',root/'store_icons.py')
generate(root/'store-icons')
path=root/'macaque_extras/__init__.py'
text=path.read_text()
assert text.count('def badge(k):')==1 and text.count('def manifest(k):')==1
start=text.index('def badge(k):')
end=text.index('def manifest(k):',start)
text=text[:start]+"""def badge(k):
    from store_icons import extra_icon
    return extra_icon(k, APPS[k][0])

"""+text[end:]
compile(text,str(path),'exec');path.write_text(text)
patch('finish_panels.py','from system_tasks import Task','from system_tasks import Task\nfrom PySide6.QtCore import QSize\nfrom store_icons import flathub_icon')
patch('finish_panels.py',
      'self.items=QListWidget();self.items.setWordWrap(True);self.v.addWidget(self.items,1)',
      'self.items=QListWidget();self.items.setWordWrap(True);self.items.setIconSize(QSize(48,48));self.items.setSpacing(3);self.v.addWidget(self.items,1)')
patch('finish_panels.py',
      "item=QListWidgetItem(title+(' · '+info if info else ''));item.setToolTip(appid)",
      "item=QListWidgetItem(flathub_icon(appid,title),title+(' · '+info if info else ''));item.setToolTip(appid)")
patch('appimage_store.py','from PySide6.QtCore import Qt, QThread, Signal, QUrl','from PySide6.QtCore import Qt, QThread, Signal, QUrl, QSize')
patch('appimage_store.py','from appimage_install import install_image, validate_image','from appimage_install import install_image, validate_image\nfrom store_icons import appimage_icon')
patch('appimage_store.py','self.items=QListWidget();v.addWidget(self.items,1)','self.items=QListWidget();self.items.setIconSize(QSize(48,48));self.items.setSpacing(3);v.addWidget(self.items,1)')
patch('appimage_store.py','QListWidgetItem(QIcon.fromTheme(key),','QListWidgetItem(appimage_icon(key,name),')
print('PASS: artwork integrated into Macaque Extras, Flathub and AppImages.')
