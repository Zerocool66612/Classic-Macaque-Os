"""Keep built-in applications visible in Macaque Files."""
from pathlib import Path
def edit(module,old,new):
    p=Path('desktop',module+'.py')
    s=p.read_text()
    assert s.count(old)==1,(module,old)
    p.write_text(s.replace(old,new))

edit('applications',"        self.switch=QPushButton('List View')","""        self.all_apps=QPushButton('All Apps')
        self.all_apps.setToolTip('Open the application launcher, including installed Linux apps')
        self.all_apps.clicked.connect(lambda:self.d.launch('Applications'))
        tools.addWidget(self.all_apps)
        self.switch=QPushButton('List View')""")
edit('applications','        self.managed=self.path.resolve()',"""        apps=self.path.resolve()==self.d.disk.root/'Applications'
        entering=apps and not getattr(self,'in_applications',False)
        self.in_applications=apps
        self.all_apps.setVisible(apps)
        if entering:
            blocked=self.filter.blockSignals(True)
            self.filter.clear()
            self.filter.blockSignals(blocked)
        self.filter.setClearButtonEnabled(True)
        self.managed=self.path.resolve()""")
edit('applications','            entries = list(self.path.iterdir())',"""            entries = list(self.path.iterdir())
            if apps:
                # Mirror the built-in registry without writing into the user's folder.
                present={p.name for p in entries}
                for name in dict.fromkeys(APP_NAMES):
                    if name+'.app' not in present:entries.append(self.path/(name+'.app'))""")
edit('applications','        decorate(self)\n    def display_name',"""        decorate(self)
        if apps:
            self.icons.doItemsLayout()
            if entering:
                self.icons.scrollToTop()
                self.list.scrollToTop()
            if self.icons.count()==0 and self.filter.text():
                self.status.setText('No matching applications. Clear the folder filter to see all apps.')
    def display_name""")
edit('classic_files','        if position and f.mode==',"""        if position and not getattr(f,'in_applications',False) and f.mode==""")
edit('classic_files','        if custom and Path(custom).is_file():item.setIcon(QIcon(custom));row.setIcon(0,QIcon(custom))',"""        if custom and Path(custom).is_file():
            image=QIcon(custom)
            if not image.pixmap(48,48).isNull():
                item.setIcon(image)
                row.setIcon(0,image)""")
edit('applications','        item = QListWidgetItem(icon(\'folder\'), title)',"""        item = QListWidgetItem(icon('apps' if path==self.d.disk.root/'Applications' else 'folder'), title)""")
edit('applications','            shared_icon=icon(kind);item=QListWidgetItem(shared_icon,name)',"""            shared_icon=icon(kind)
            if isapp and shared_icon.pixmap(48,48).isNull():shared_icon=icon('apps')
            item=QListWidgetItem(shared_icon,name)""")
