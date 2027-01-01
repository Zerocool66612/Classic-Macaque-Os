"""Style the compositor's own Alt+Tab list, including minimized native apps."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTES={
    'classic':('#d6d6d6','#151515','#494949','#164b9b'),
    'light':('#f3f7fb','#14253a','#64809d','#0067c5'),
    'dark':('#20262f','#f3f7ff','#78899f','#66c9ff'),
}
START='# BEGIN Macaque window switcher'
END='# END Macaque window switcher'

def configure(root):
    old=root.find('windowSwitcher')
    if old is not None:root.remove(old)
    switch=ET.SubElement(root,'windowSwitcher',show='yes',preview='yes',outlines='yes',allWorkspaces='no')
    fields=ET.SubElement(switch,'fields')
    # Shared app IDs (and stale desktop entries) can label unrelated windows
    # with the same application name. Use the compositor's live window title.
    ET.SubElement(fields,'field',content='title',width='100%')
    theme=root.find('theme')
    if theme is None:theme=ET.SubElement(root,'theme')
    for font in theme.findall("font[@place='OnScreenDisplay']"):theme.remove(font)
    ET.SubElement(theme,'font',place='OnScreenDisplay',name='DejaVu Sans',size='12',weight='bold')
    for rule in root.findall('./windowRules/windowRule'):
        if rule.get('title','').endswith('— Macaque Desktop'):
            rule.set('skipWindowSwitcher','yes')

def style(mode):
    bg,fg,border,accent=PALETTES.get(mode,PALETTES['classic'])
    return f"""{START}
osd.bg.color: {bg}
osd.label.text.color: {fg}
osd.border.color: {border}
osd.border.width: 2
osd.window-switcher.width: 48%
osd.window-switcher.padding: 12
osd.window-switcher.item.padding.x: 14
osd.window-switcher.item.padding.y: 8
osd.window-switcher.item.active.border.width: 2
osd.window-switcher.preview.border.width: 4
osd.window-switcher.preview.border.color: {bg},{accent},{bg}
{END}
"""

def apply(root,dest):
    from decoration_settings import saved
    from input_settings import atomic
    configure(root)
    path=Path(dest)/'themerc-override'
    old=path.read_text() if path.is_file() else ''
    prefix,marker,rest=old.partition(START)
    if marker and END in rest:old=prefix+rest.partition(END)[2].lstrip('\n')
    text=(old.rstrip()+'\n' if old.strip() else '')+style(saved()['mode'])
    atomic(path,text)
