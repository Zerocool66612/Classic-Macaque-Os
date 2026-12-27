"""Scope Macaque's own synchronous prompts instead of locking the desktop.

Only installed in the desktop process; external programs and the session
locker/authentication agents retain their own Qt/compositor policies.
"""
from PySide6.QtCore import Qt, QObject, QEventLoop, QProcess
from PySide6.QtGui import QColor, QAction, QKeySequence
from PySide6.QtWidgets import (QApplication, QDialog, QMessageBox, QInputDialog,
    QFileDialog, QColorDialog, QLineEdit, QWidget, QToolButton)
from shiboken6 import isValid

class Prompts(QObject):
    def __init__(self, desktop):
        super().__init__(desktop)
        self.desktop=desktop
        self.pending=[]
        self.focusing=False
        self.serial=0
        shortcut=QAction(desktop);shortcut.setShortcut(QKeySequence("Ctrl+Alt+P"))
        shortcut.setShortcutContext(Qt.ApplicationShortcut);shortcut.triggered.connect(self.recover)
        desktop.addAction(shortcut)
        self.button=None
        bar=getattr(desktop,'top_bar',None)
        if bar is not None:
            self.button=QToolButton(bar)
            self.button.setAccessibleName('Outstanding prompts')
            self.button.setToolTip('Bring back a prompt · Ctrl+Alt+P')
            self.button.clicked.connect(self.recover)
            bar.row.insertWidget(max(0,bar.row.indexOf(bar.switch)),self.button)
            self.update_button()

    def owner(self,parent):
        if not isinstance(parent,QWidget) or not isValid(parent):return None
        d=self.desktop
        windows=d.area.subWindowList()+list(getattr(getattr(d,'secondary_displays',None),'detached',[]))
        current=parent
        dialog=None
        while current is not None:
            # A child dialog may open a further prompt (e.g. a delete button).
            if isinstance(current,QDialog) and dialog is None:dialog=current
            if current is d or current in windows:
                if dialog is not None:return dialog
                if current is d:
                    # Desktop helper methods sometimes use the shell as parent
                    # even when a native app button initiated the operation.
                    focus=QApplication.focusWidget()
                    while focus is not None:
                        if focus in windows:return focus
                        if focus is d:break
                        focus=focus.parentWidget()
                return current
            current=current.parentWidget()
        return None

    def records(self):
        return [r for r in self.pending if isValid(r['dialog']) and not r['done']]

    def for_owner(self,owner):
        return next((r for r in reversed(self.pending) if r['owner'] is owner),None)

    def update_button(self):
        if self.button is not None and isValid(self.button):
            n=len(self.records())
            self.button.setText('Prompts ('+str(n)+')')
            self.button.setVisible(bool(n))
            if hasattr(self.desktop.top_bar,'update_layout'):self.desktop.top_bar.update_layout()

    def focus(self,dialog,explicit=True):
        if not isValid(dialog) or self.focusing:return
        self.focusing=True
        try:
            # Restore an owner hidden by workspace changes before its prompt.
            record=next((r for r in self.records() if r['dialog'] is dialog),None)
            if record is not None:
                owner=record['owner']
                if isValid(owner) and owner is not self.desktop and not isinstance(owner,QDialog):
                    if owner.isMinimized() or not owner.isVisible():
                        self.desktop.activate_window(owner)
            if dialog.isMinimized():dialog.showNormal()
            elif not dialog.isVisible():dialog.show()
            dialog.raise_();dialog.activateWindow()
            if dialog.windowHandle() is not None:dialog.windowHandle().requestActivate()
            # Qt activation may be denied by Wayland when a global shortcut
            # fired outside our process. Use the existing wlroots utility only
            # for an explicit recovery, with this exact unique dialog title.
            if explicit and record and QApplication.platformName().startswith('wayland'):
                app_id=QApplication.desktopFileName()
                if app_id:
                    QProcess.startDetached('/usr/bin/wlrctl',['toplevel','focus','app_id:'+app_id,'title:'+dialog.windowTitle()])
        finally:self.focusing=False

    def raise_for(self,owner):
        record=self.for_owner(owner)
        if record is None:return False
        if record['done']:self.recover()
        else:self.focus(record['dialog'])
        return True

    def recover(self,*args):
        rows=self.records()
        if rows:self.focus(rows[-1]['dialog'])

    def menu(self,menu):
        rows=self.records()
        if not rows:return
        menu.addAction('Return to Prompt (Ctrl+Alt+P)',self.recover)
        for row in reversed(rows):
            dialog=row['dialog']
            menu.addAction('Prompt: '+(row['title'] or 'Confirmation'),
                           lambda checked=False,d=dialog:self.focus(d))
        menu.addSeparator()

    def exec(self,dialog,owner):
        # Duplicate actions cannot stack another confirmation for the same
        # owner. The new caller receives cancellation, never authorization.
        if self.raise_for(owner):
            return int(QDialog.Rejected)
        root=owner is self.desktop
        native=not root and owner.isWindow()
        content=getattr(owner,'content',None) if not root else None
        original_enabled=content.isEnabled() if content is not None else None
        if dialog.parentWidget() is not owner:
            dialog.setParent(owner,dialog.windowFlags())
        # Native apps use a true window-modal transient. For embedded MDI
        # apps, disable only their contents; root desktop prompts are modeless.
        dialog.setWindowModality(Qt.WindowModal if native else Qt.NonModal)
        dialog.setWindowFlag(Qt.WindowCloseButtonHint,True)
        if not native:dialog.setModal(False)
        title=dialog.windowTitle()
        if QApplication.platformName().startswith('wayland'):
            self.serial+=1
            dialog.setWindowTitle((title or 'Confirmation')+' — Macaque Prompt '+str(self.serial))
        record={'dialog':dialog,'owner':owner,'title':title,'done':False,'result':int(QDialog.Rejected)}
        self.pending.append(record)
        loop=QEventLoop()
        def finished(result=0):
            record['done']=True
            record['result']=int(result)
            loop.quit()
            self.update_button()
        def destroyed(*args):finished()
        dialog.finished.connect(finished)
        dialog.destroyed.connect(destroyed)
        app=QApplication.instance()
        app.aboutToQuit.connect(destroyed)
        try:
            if content is not None:content.setEnabled(False)
            dialog.show()
            self.update_button()
            self.focus(dialog,explicit=False)
            if not record['done']:loop.exec()
            return record['result']
        finally:
            self.pending.remove(record)
            if isValid(dialog):
                dialog.finished.disconnect(finished)
                dialog.destroyed.disconnect(destroyed)
                if dialog.windowTitle()!=title:dialog.setWindowTitle(title)
            app.aboutToQuit.disconnect(destroyed)
            if content is not None and isValid(content):
                content.setEnabled(original_enabled)
            self.update_button()

# Qt convenience methods call C++ exec internally, so wrap only the signatures
# used by Macaque. Unowned dialogs fall back to the original implementation.
def install(desktop):
    manager=Prompts(desktop)
    desktop.prompts=manager
    originals={}
    descriptors={}
    def replace(cls,name,fn):
        originals[(cls,name)]=getattr(cls,name)
        descriptors[(cls,name)]=cls.__dict__.get(name)
        setattr(cls,name,fn)
    def owner(parent):return manager.owner(parent)
    def run(dialog):
        scope=owner(dialog.parentWidget())
        if scope is None:return original_exec(dialog)
        return manager.exec(dialog,scope)
    original_exec=QDialog.exec
    # Some Qt subclasses override exec in C++; retain the original for unowned
    # objects and use our scoped loop only for Macaque-owned dialogs.
    exec_classes=(QDialog,QMessageBox,QFileDialog,QInputDialog,QColorDialog)
    original_execs={cls:getattr(cls,'exec') for cls in exec_classes}
    for cls in exec_classes:
        original=original_execs[cls]
        def scoped(dialog,original=original):
            scope=owner(dialog.parentWidget())
            return manager.exec(dialog,scope) if scope is not None else original(dialog)
        replace(cls,'exec',scoped)

    def message(name,kind,default_buttons):
        original=getattr(QMessageBox,name)
        def show(parent,title,text,buttons=default_buttons,defaultButton=QMessageBox.NoButton):
            if owner(parent) is None:return original(parent,title,text,buttons,defaultButton)
            box=QMessageBox(kind,title,text,buttons,parent)
            if defaultButton!=QMessageBox.NoButton:box.setDefaultButton(defaultButton)
            elif buttons & QMessageBox.No:box.setDefaultButton(QMessageBox.No)
            if buttons & QMessageBox.Cancel:box.setEscapeButton(QMessageBox.Cancel)
            elif buttons & QMessageBox.No:box.setEscapeButton(QMessageBox.No)
            run(box)
            chosen=box.clickedButton() if isValid(box) else None
            result=box.standardButton(chosen) if chosen is not None else QMessageBox.NoButton
            if result==QMessageBox.NoButton:
                result=QMessageBox.Cancel if buttons & QMessageBox.Cancel else QMessageBox.No if buttons & QMessageBox.No else QMessageBox.NoButton
            box.deleteLater()
            return result
        replace(QMessageBox,name,staticmethod(show))
    for name,kind,buttons in (
        ('question',QMessageBox.Question,QMessageBox.Yes|QMessageBox.No),
        ('information',QMessageBox.Information,QMessageBox.Ok),
        ('warning',QMessageBox.Warning,QMessageBox.Ok),
        ('critical',QMessageBox.Critical,QMessageBox.Ok)):
        message(name,kind,buttons)

    def text(parent,title,label,echo=QLineEdit.Normal,text='',flags=Qt.Dialog,inputMethodHints=Qt.ImhNone):
        original=originals[(QInputDialog,'getText')]
        if owner(parent) is None:return original(parent,title,label,echo,text,flags,inputMethodHints)
        dialog=QInputDialog(parent,flags);dialog.setWindowTitle(title);dialog.setLabelText(label)
        dialog.setTextEchoMode(echo);dialog.setTextValue(text);dialog.setInputMethodHints(inputMethodHints)
        accepted=run(dialog)==QDialog.Accepted
        result=dialog.textValue() if accepted else ''
        dialog.deleteLater();return result,accepted
    replace(QInputDialog,'getText',staticmethod(text))

    def item(parent,title,label,items,current=0,editable=True,flags=Qt.Dialog,inputMethodHints=Qt.ImhNone):
        original=originals[(QInputDialog,'getItem')]
        if owner(parent) is None:return original(parent,title,label,items,current,editable,flags,inputMethodHints)
        dialog=QInputDialog(parent,flags);dialog.setWindowTitle(title);dialog.setLabelText(label)
        dialog.setComboBoxItems(items);dialog.setComboBoxEditable(editable)
        if 0<=current<len(items):dialog.setTextValue(items[current])
        dialog.setInputMethodHints(inputMethodHints)
        accepted=run(dialog)==QDialog.Accepted
        result=dialog.textValue() if accepted else ''
        dialog.deleteLater();return result,accepted
    replace(QInputDialog,'getItem',staticmethod(item))

    def file_method(name,mode,accept,multiple=False,directory=False):
        original=getattr(QFileDialog,name)
        def pick(parent=None,caption='',dir='',filter='',selectedFilter='',options=QFileDialog.Options()):
            # getExistingDirectory has a different positional signature.
            if directory:
                options=filter if isinstance(filter,QFileDialog.Option) else options|QFileDialog.ShowDirsOnly
                if owner(parent) is None:return original(parent,caption,dir,options)
            elif owner(parent) is None:return original(parent,caption,dir,filter,selectedFilter,options)
            dialog=QFileDialog(parent,caption,dir,'' if directory else filter)
            dialog.setOptions(options|QFileDialog.DontUseNativeDialog)
            dialog.setFileMode(mode);dialog.setAcceptMode(accept)
            if selectedFilter and not directory:dialog.selectNameFilter(selectedFilter)
            accepted=run(dialog)==QDialog.Accepted
            files=dialog.selectedFiles() if accepted else []
            selected=dialog.selectedNameFilter() if accepted else ''
            dialog.deleteLater()
            if directory:return files[0] if files else ''
            return (files if multiple else files[0] if files else ''),selected
        replace(QFileDialog,name,staticmethod(pick))
    file_method('getOpenFileName',QFileDialog.ExistingFile,QFileDialog.AcceptOpen)
    file_method('getOpenFileNames',QFileDialog.ExistingFiles,QFileDialog.AcceptOpen,True)
    file_method('getSaveFileName',QFileDialog.AnyFile,QFileDialog.AcceptSave)
    file_method('getExistingDirectory',QFileDialog.Directory,QFileDialog.AcceptOpen,directory=True)

    def color(initial=QColor(),parent=None,title='',options=QColorDialog.ColorDialogOptions()):
        original=originals[(QColorDialog,'getColor')]
        if owner(parent) is None:return original(initial,parent,title,options)
        dialog=QColorDialog(initial,parent);dialog.setWindowTitle(title);dialog.setOptions(options|QColorDialog.DontUseNativeDialog)
        result=dialog.selectedColor() if run(dialog)==QDialog.Accepted else QColor()
        dialog.deleteLater();return result
    replace(QColorDialog,'getColor',staticmethod(color))
    def uninstall():
        for (cls,name),descriptor in reversed(list(descriptors.items())):
            if descriptor is None:delattr(cls,name)
            else:setattr(cls,name,descriptor)
    manager.uninstall=uninstall
    return manager
