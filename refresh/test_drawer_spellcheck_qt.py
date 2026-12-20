"""Real Qt drawer and browser menu regressions without disabling the sandbox."""
import os
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock,patch
from PySide6.QtCore import QMimeData,QUrl,QSize
from PySide6.QtWidgets import QApplication,QMainWindow,QMdiArea,QMdiSubWindow,QWidget
from desktop_tabs import DesktopTabs
from browser_app import Browser
from web_spellcheck import DICTIONARY_DIR, available_languages

app=QApplication.instance() or QApplication([])
# Verify package-provided Chromium dictionaries are actually installed in the ISO.
for code in ('en_US','en_GB'):
    dictionary=DICTIONARY_DIR/(code+'.bdic')
    assert dictionary.is_file() and dictionary.stat().st_size>10000, dictionary

class Desktop(QMainWindow):
    def __init__(self,state=None):
        super().__init__()
        self.state=state or {};self.workspace=0;self.strip=None
        self.area=QMdiArea(self);self.area.native=False;self.setCentralWidget(self.area)
        self.persist=Mock()
        self.resize(1200,850);self.show();app.processEvents()
        self.desktop_tabs=DesktopTabs(self)
    def colors(self):
        return {'title':'#282828','text':'#eeeeee','stripe':'#777777'} if self.state.get('mode')=='dark' else {'title':'#ddd','text':'#222','stripe':'#777'}
    def launch(self,name,key=None):
        w=QMdiSubWindow();w.content=QWidget();w.setWidget(w.content);w.shaded=False
        w.setWindowTitle(name);w.setProperty('workspace',0);w.resize(300,240)
        self.area.addSubWindow(w);w.show();return w
    def switch_workspace(self,i):self.workspace=i

d=Desktop();tabs=d.desktop_tabs
first=d.launch('Calculator');second=d.launch('Clockwork')
tabs.attach(first);tabs.attach(second);tabs.open(first);app.processEvents()
assert first.width()>700 and first.height()>450
first.resize(850,510);tabs.layout()
assert d.state['bottom_drawer_tabs'][0]['drawer_size']==[850,510]
tabs.collapse(first)
tabs.bar.moveTab(0,1)
assert [entry['value'] for entry in d.state['bottom_drawer_tabs']]==['Clockwork','Calculator']
tabs.open(first);assert first.size()==QSize(850,510)
tabs.resize_drawer(first,(0.98,0.98));assert first.width()>1000
d.state['mode']='dark';tabs.layout();assert '#282828' in tabs.bar.styleSheet()
with TemporaryDirectory() as tmp:
    folder=Path(tmp);file=folder/'test.txt';file.write_text('untouched')
    mime=QMimeData();mime.setUrls([QUrl.fromLocalFile(str(folder)),QUrl.fromLocalFile(str(file)),QUrl('https://example.org')])
    assert tabs.folder_drop_paths(mime)==[folder]
    assert file.read_text()=='untouched'
tabs.shutdown()
saved=dict(d.state);d.close()
restored=Desktop(saved);restored.desktop_tabs.restore()
assert [restored.desktop_tabs.bar.tabText(i) for i in range(2)]==['Clockwork','Calculator']
w=restored.desktop_tabs.bar.tabData(1);restored.desktop_tabs.open(w)
assert w.width()>1000
restored.desktop_tabs.shutdown();restored.close()

# Browser menus and normal/private profile preferences. Do not create an
# unsandboxed Chromium process in root CI; the existing private profile
# regression separately verifies the browser activation path.
d=Desktop()
with patch('browser_app.os.geteuid',return_value=0):
    browser=Browser(d)
assert not browser.available
browser.profile=Mock();d.web_profile=browser.profile
browser.refresh_spell_menu()
actions=browser.spell_menu.actions()
assert actions[0].isChecked()
assert actions[2].isChecked() and actions[3].isEnabled()
actions[3].trigger()
assert d.state['web_spellcheck_language']=='en_GB'
browser.profile.setSpellCheckLanguages.assert_called_with(['en_GB'])
browser.profile.setSpellCheckEnabled.assert_called_with(True)
browser.refresh_spell_menu()
browser.spell_menu.actions()[0].trigger()
assert d.state['web_spellcheck_enabled'] is False
browser.profile.setSpellCheckEnabled.assert_called_with(False)
assert d.persist.called
browser.close();d.close()
print('PASS: actual Qt drawer sizing, reorder/restore, themed bar, folder URL safety, installed dictionaries, and spell menu settings.')
