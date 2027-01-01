import os,sys,shutil,json,tempfile,xml.etree.ElementTree as ET
from pathlib import Path
root=Path('desktop')
shutil.copyfile('refresh/switcher.py',root/'switcher.py')
sys.path.insert(0,str(root.resolve()))
import switcher
def patch(name,old,new):
    path=root/name
    text=path.read_text()
    assert text.count(old)==1,old
    path.write_text(text.replace(old,new))

# Use the actual native strip cell width for compact and standard layouts.
patch('native/embedded-strip.cpp','    void updateSize() {','    void updateSize() {\n        setProperty("modulePitch",step());')
patch('test_internal.py','QPoint(24+43*index+18,15)','QPoint(24+step*index+step//2,12)')
patch('test_internal.py','        QTimer.singleShot(25,choose);','        step=d.strip.property("modulePitch")\n        assert step in (31,43), (step,d.strip.width())\n        QTimer.singleShot(25,choose);')
patch('input_settings.py',";atomic(dest/'rc.xml',", "\n from switcher import apply\n apply(root,dest)\n atomic(dest/'rc.xml',")
rc=root/'labwc-rc.xml'
tree=ET.parse(rc)
switcher.configure(tree.getroot())
tree.write(rc,encoding='unicode')
p=Path('iso/wayland/themerc')
p.write_text(p.read_text()+'\n'+switcher.style('classic'))
import input_settings
with tempfile.TemporaryDirectory() as tmp:
    os.environ['XDG_CONFIG_HOME']=tmp
    os.environ['XDG_DATA_HOME']=tmp
    folder=input_settings.folder()
    folder.mkdir(parents=True)
    for mode in ('classic','light','dark','classic'):
        (folder/'window-controls.json').write_text(json.dumps({'mode':mode}))
        dest=input_settings.render(rc)
        xml=ET.parse(dest/'rc.xml')
        assert len(xml.findall('windowSwitcher'))==1
        # Titles are authoritative: do not fall back to a shared desktop entry.
        assert [(x.get('content'),x.get('width')) for x in xml.findall('windowSwitcher/fields/field')]==[('title','100%')]
        assert xml.find('windowSwitcher').get('preview')=='yes'
        assert len(xml.findall("theme/font[@place='OnScreenDisplay']"))==1
        assert xml.find("windowRules/windowRule[@skipWindowSwitcher='yes']") is not None
        for key,action in [('A-Tab','NextWindow'),('A-S-Tab','PreviousWindow')]:
            assert xml.find(f"keyboard/keybind[@key='{key}']/action").get('name')==action
        path=dest/'themerc-override'
        text=path.read_text()
        assert text.count(switcher.START)==1 and switcher.style(mode) in text
        if mode=='classic':path.write_text('menu.border.width: 1\n'+text)
        else:assert 'menu.border.width: 1' in text
print('PASS: Alt+Tab and Shift+Alt+Tab, all three themes, preserved overrides')
