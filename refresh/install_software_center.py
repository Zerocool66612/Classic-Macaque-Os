"""Patch the verified 0.54.15 Software Center without replacing other panels."""
from pathlib import Path
import shutil
import sys
root=Path(sys.argv[1]) if len(sys.argv)>1 else Path('desktop')
here=Path(__file__).resolve().parent

def patch(file,old,new):
    path=root/file
    text=path.read_text()
    if text.count(old)!=1:
        raise ValueError('Missing or ambiguous Software Center anchor: '+old)
    text=text.replace(old,new,1)
    compile(text,str(path),'exec');path.write_text(text)

for name in ('software_search.py','appimage_catalog.py','appimage_store.py'):
    shutil.copyfile(here/name,root/name)
patch('desktop_services.py',
      "            return {'rows':['\\t'.join(row.split('\\t')[:3]) for row in rows if len(row.split('\\t'))>=4 and 'flathub' in [v.strip() for v in row.split('\\t')[3].split(',')]]}",
      "            from software_search import app_results\n            return {'rows':app_results(rows,query,p.get('related') is True)}")
patch('finish_panels.py',
      "        self.items=QListWidget();self.items.setWordWrap(True);self.v.addWidget(self.items,1)",
      """        self.related=QCheckBox('Show related apps and add-ons')
        self.related.setToolTip('Normal search prefers the main application. Enable to see related packages.')
        self.related.toggled.connect(lambda checked:self.search() if self.query.text().strip() else None)
        self.v.addWidget(self.related)
        self.items=QListWidget();self.items.setWordWrap(True);self.v.addWidget(self.items,1)""")
patch('finish_panels.py',
      "            fields=line.split('\\t');appid=fields[0].strip();item=QListWidgetItem(' · '.join(f.strip() for f in fields));item.setData(Qt.UserRole,appid);self.items.addItem(item)",
      """            fields=line.split('\\t');appid=fields[0].strip()
            title=fields[1].strip() if len(fields)>1 else appid
            info=fields[2].strip() if len(fields)>2 else ''
            item=QListWidgetItem(title+(' · '+info if info else ''));item.setToolTip(appid)
            item.setData(Qt.UserRole,appid);self.items.addItem(item)
        if self.items.count():self.items.setCurrentRow(0)""")
patch('finish_panels.py',
      "    def search(self):self.request({'action':'flatpak-search','query':self.query.text()},self.loaded)",
      "    def search(self):self.request({'action':'flatpak-search','query':self.query.text(),'related':self.related.isChecked()},self.loaded)")
patch('finish_panels.py',
      "        self.tabs.addTab(self.remote,'Flathub')",
      """        self.tabs.addTab(self.remote,'Flathub')
        from appimage_store import AppImageStore
        self.appimages=AppImageStore(d)
        self.tabs.addTab(self.appimages,'AppImages')""")
patch('finish_panels.py',
      "            self.tabs.setCurrentWidget(self.remote)\n            return False\n        return True",
      """            self.tabs.setCurrentWidget(self.remote)
            return False
        if not self.appimages.can_close():
            self.tabs.setCurrentWidget(self.appimages)
            return False
        return True""")
print('PASS: AppImages tab and application-first search integrated.')
