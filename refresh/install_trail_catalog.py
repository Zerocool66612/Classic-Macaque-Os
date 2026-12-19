"""Add the optional standalone Macaque Trail game to the existing Extras shelf."""
from pathlib import Path
import sys
root=Path(sys.argv[1]) if len(sys.argv)>1 else Path('desktop')
p=root/'macaque_extras'/'__init__.py'
s=p.read_text()
def patch(old,new):
    global s
    if s.count(old)!=1:raise ValueError('Missing or ambiguous Extras catalog anchor: '+old)
    s=s.replace(old,new,1)
patch("APPS={","""TRAIL_RELEASE='https://github.com/Zerocool66612/Classic-Macaque-Os/releases/tag/macaque-trail-v1.0.0'
TRAIL_LAUNCHER=Path('/usr/bin/macaque-trail')
APPS={""")
patch('colors=[',"APPS['trail']=('Macaque Trail','Games','Original frontier survival, five routes including secret horror expeditions, saves and sandbox cheats. Optional separate download.','Macaque Trail 1.0.0','',0,'','',[])\ncolors=[")
patch("'#45516c']","'#45516c','#60763d']")
patch("dict(pdf='PDF'","dict(trail='MT',pdf='PDF'")
patch("def installed(k):return manifest(k).is_file()","def installed(k):return TRAIL_LAUNCHER.is_file() if k=='trail' else manifest(k).is_file()")
patch("def register(k,on):\n    target=manifest(k)","def register(k,on):\n    if k=='trail':return # The standalone Debian package owns this app.\n    target=manifest(k)")
patch("def launch(d,k):\n    if installed(k):","""def launch(d,k):
    if k=='trail':
        if installed(k):
            result=QProcess.startDetached(str(TRAIL_LAUNCHER),[])
            if not (result[0] if isinstance(result,tuple) else result):d.error('Macaque Trail could not be launched.')
        return
    if installed(k):""")
patch("        self.details.setText('Macaque 1.0","""        if k=='trail':
            self.toggle.setText('Package installed' if on else 'Get game…')
            self.toggle.setEnabled(not on)
            self.details.setText('Macaque Trail 1.0.0 · Optional offline game. Download its .deb from the official project release and install it. Saved journeys remain when the package is removed.')
            return
        self.details.setText('Macaque 1.0""")
patch("        if not k:return\n        if installed(k)","""        if not k:return
        if k=='trail':
            if not installed(k):
                try:
                    browser=self.d.launch('Macaque Web')
                    if browser is not None and getattr(browser.content,'available',False):
                        browser.content.load(TRAIL_RELEASE);return
                except (AttributeError,RuntimeError):pass
                from PySide6.QtGui import QDesktopServices
                from PySide6.QtCore import QUrl
                if not QDesktopServices.openUrl(QUrl(TRAIL_RELEASE)):
                    self.d.error('Open this official download page in your browser: '+TRAIL_RELEASE)
            return
        if installed(k)""")
patch("if QMessageBox.question(self,'Install collection','Add all 14 apps to your account?')","if QMessageBox.question(self,'Install collection',f'Add all {len(APPS)-1} included tools to your account? Macaque Trail is a separate download.')")
patch("            for k in APPS:register(k,True)","            for k in APPS:\n                if k!='trail':register(k,True)")
compile(s,str(p),'exec');p.write_text(s)
print('PASS: Macaque Trail optional Games entry; game payload stays outside the ISO.')
