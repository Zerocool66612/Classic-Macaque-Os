"""Wire prompt ownership and recovery into the verified desktop payload."""
from pathlib import Path
import shutil
import sys
root=Path(sys.argv[1]) if len(sys.argv)>1 else Path('desktop')
here=Path(__file__).resolve().parent

def patch(file,old,new):
    path=root/file;text=path.read_text()
    if text.count(old)!=1:raise ValueError('Missing or ambiguous prompt anchor: '+file+': '+old)
    text=text.replace(old,new,1)
    if path.suffix=='.py':compile(text,str(path),'exec')
    path.write_text(text)

shutil.copyfile(here/'prompt_windows.py',root/'prompt_windows.py')
patch('desktop.py','    desktop=Desktop()\n','    desktop=Desktop()\n    from prompt_windows import install as install_prompts\n    install_prompts(desktop)\n')
patch('desktop.py','    def closeEvent(self,e):\n','''    def closeEvent(self,e):
        prompts=getattr(self.d,'prompts',None)
        if prompts is not None and prompts.raise_for(self):
            e.ignore();return
''')
patch('desktop.py','    def closeEvent(self,event):\n','''    def closeEvent(self,event):
        prompts=getattr(self,'prompts',None)
        if prompts is not None and prompts.records():
            prompts.recover();event.ignore();return
''')
patch('desktop.py','        w=self.area.activeSubWindow();return w.content if w else None','''        w=self.area.activeSubWindow()
        prompts=getattr(self,'prompts',None)
        return w.content if w and not (prompts and prompts.for_owner(w)) else None''')
patch('desktop.py','        for window in self.area.subWindowList():\n            action=m.addAction(self.workspace_names()', '''        if getattr(self,'prompts',None):self.prompts.menu(m)
        for window in self.area.subWindowList():
            action=m.addAction(self.workspace_names()''')
patch('classic_files.py','    menu.clear();active=d.area.activeSubWindow()','''    menu.clear();active=d.area.activeSubWindow()
    if getattr(d,'prompts',None):d.prompts.menu(menu)''')
patch('workspaces.py','        if window.property(\'desktop_tabbed\'):self.desktop_tabs.open(window);return\n        window.showNormal();window.raise_();self.area.setActiveSubWindow(window)', '''        if window.property('desktop_tabbed'):self.desktop_tabs.open(window)
        else:window.showNormal();window.raise_();self.area.setActiveSubWindow(window)
        if getattr(self,'prompts',None):self.prompts.raise_for(window)''')
# A root-level confirmation can remain open while files are moved into or out
# of Trash. Never empty a different set from the one the user confirmed.
patch('desktop.py','        count=len(self.disk.trash_items())\n','        confirmed=self.disk.trash_items();count=len(confirmed)\n')
patch('desktop.py',"==QMessageBox.Yes:self.operation(self.disk.empty_trash,'empty')",'''==QMessageBox.Yes:
            if self.disk.trash_items()!=confirmed:
                self.error('The Trash changed while the confirmation was open. Review it and try again.')
                return
            self.operation(self.disk.empty_trash,'empty')''')
patch('session_control.py','ACTIONS=(',"ACTIONS=('return-prompt',")
patch('session_control.py','                def launch():\n', '''                def launch():
                    if action=='return-prompt':
                        if getattr(desktop,'prompts',None):desktop.prompts.recover()
                        return
''')
patch('labwc-rc.xml','</keyboard>','<keybind key="C-A-p"><action name="Execute" command="/usr/local/bin/macaque-action return-prompt" /></keybind>\n </keyboard>')
patch('chrome.py','        used=sum(b.sizeHint().width() for i,b in enumerate(self.buttons) if i not in hidden)',"""        prompts=getattr(self.d,'prompts',None)
        prompt_button=getattr(prompts,'button',None)
        if isinstance(prompt_button,QToolButton) and not prompt_button.isHidden():
            available-=prompt_button.sizeHint().width()
        used=sum(b.sizeHint().width() for i,b in enumerate(self.buttons) if i not in hidden)""")
print('PASS: scoped prompts, Window menu, running apps, Ctrl+Alt+P and guarded close wired into desktop.')
