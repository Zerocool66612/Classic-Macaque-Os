"""Integrate panel sources in both the live ISO and installed update."""
from pathlib import Path
import shutil
def replace(path,old,new):
    p=Path(path)
    s=p.read_text()
    assert s.count(old)==1,(path,old)
    p.write_text(s.replace(old,new))

for name in ('panels.py','test_panels.py','panel_bridge.cpp'):
    shutil.copyfile('refresh/'+name,'desktop/'+('native/' if name.endswith('.cpp') else '')+name)
replace('desktop/desktop.py','        try:self.native_strip=NativeStrip(self);','''        import panels
        self.panels=panels.start(self)
        try:self.native_strip=NativeStrip(self);''')
replace('desktop/desktop.py',"        return self.window('Appearance Manager',tabs,(740,650))", """        import panels
        tabs.insertTab(1,panels.settings(self),'Menu Bar && Control Strip')
        return self.window('Appearance Manager',tabs,(740,650))""")
replace('desktop/desktop.py','self.desktop_tabs.shutdown();self.persist();event.accept()', '''self.desktop_tabs.shutdown();self.persist()
        if self.panels:self.panels.stop()
        event.accept()''')
replace('desktop/native_strip.py','pointer=self.lib.classic_strip_create(getCppPointer(self.desktop.area.viewport())[0])','''panels=getattr(self.desktop,'panels',None)
            parent=panels.strip.canvas if panels else self.desktop.area.viewport()
            pointer=self.lib.classic_strip_create(getCppPointer(parent)[0])''')
replace('desktop/native_strip.py','            w.destroyed.connect(self.lost)','''            w.destroyed.connect(self.lost)
            if panels:QTimer.singleShot(0,panels.update)''')
deps=['layer-shell-qt','liblayershellqtinterface-dev','wlrctl']
p=Path('iso/packages.txt')
p.write_text(p.read_text()+'\n'+'\n'.join(deps)+'\n')
deb='build-desktop-deb.py'
replace(deb,'dependencies=[','dependencies='+repr(deps)+'+[')
build='g++ -std=c++17 -shared -fPIC -O2 $(pkg-config --cflags Qt6Widgets) native/panel_bridge.cpp $(pkg-config --libs Qt6Widgets) -lLayerShellQtInterface -o native/libmacaque-panels.so.new && mv native/libmacaque-panels.so.new native/libmacaque-panels.so'
build=build.replace(' && mv ','\n mv ')
replace(deb,' mv native/libclassic-strip-embedded.so.new',' '+build+'\n mv native/libclassic-strip-embedded.so.new')
replace(deb,'rm -f /opt/macaque-classic/native/libclassic-strip-embedded.so ', 'rm -f /opt/macaque-classic/native/libmacaque-panels.so /opt/macaque-classic/native/libmacaque-panels.so.new /opt/macaque-classic/native/libclassic-strip-embedded.so ')
replace('iso/0100-macaque.hook.chroot','python3 native/prepare.py','python3 native/prepare.py\n'+build)
replace('iso/test-installer-graphics.py',' from PySide6.QtQuickWidgets import QQuickWidget',""" panel=subprocess.run(['/usr/bin/python3','/opt/macaque-classic/test_panels.py'],env=dict(env,WAYLAND_DEBUG='client',QT_QPA_PLATFORM='wayland'),stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,timeout=15)
 if panel.returncode or panel.stdout.count('get_layer_surface(')<2:
  raise RuntimeError('Expected two working Wayland panels: '+panel.stdout[-4000:])
 print('PASS: two layer surfaces in labwc')
 from PySide6.QtQuickWidgets import QQuickWidget""")

# Keep native hit testing local to the strip. Only the layer surface moves.
cpp='desktop/native/embedded-strip.cpp'
replace(cpp,'        move(x, qMax(0, host->height() - height() - bottom));','''        if (host->property("floatingStrip").toBool()) {
            move(0, 0);
            setProperty("panelOffset", QPoint(x, bottom));
            update();
            return;
        }
        move(x, qMax(0, host->height() - height() - bottom));''')
replace(cpp,'        moveWithinHost(previewOffset, previewBottomOffset);','''        // Keep a stable pointer origin until the Wayland implicit grab ends.
        if (!parentWidget() || !parentWidget()->property("floatingStrip").toBool())
            moveWithinHost(previewOffset, previewBottomOffset);''')
replace(cpp,'    void configureLayerShell() {','''    bool event(QEvent *ev) override {
        if (ev->type()==QEvent::DynamicPropertyChange && property("resetPanelPosition").toBool()) {
            setProperty("resetPanelPosition",false);
            dragging=false;
            leftOffset=bottomOffset=freeLeftOffset=freeBottomOffset=0;
            applyPosition();
            savePosition();
        }
        return QWidget::event(ev);
    }
    void configureLayerShell() {''')
# Live and upgrade builds must use the same maintained embedded implementation.
replace('iso/0100-macaque.hook.chroot','python3 native/prepare.py','test -s native/embedded-strip.cpp')
