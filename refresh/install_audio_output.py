"""Install into the verified desktop payload during the normal release build."""
from pathlib import Path
import ast
import shutil

root = Path('desktop')
for name in ('audio_output_backend.py', 'audio_output_panel.py', 'test_audio_output.py', 'test_audio_output_qt.py'):
    shutil.copyfile(Path('refresh')/name, root/name)
path = root/'system_apps.py'
text = path.read_text()
start = text.index('class Sound(QWidget):')
end = text.index('\nfrom network_panel import Network', start)
path.write_text(text[:start]+'from audio_output_panel import Sound\n'+text[end:])
# The existing advanced Audio Devices output selection also moves live streams.
path = root/'reliability_backend.py'
text = path.read_text()
anchor = "  if op=='audio-input-volume':\n"
assert text.count(anchor)==1
text = text.replace(anchor, """  if op=='audio-output':
   from audio_output_backend import route
   name_to_index={x['name']:x['index'] for x in json.loads(run(['pactl','--format=json','list','sinks']))}
   if name not in name_to_index:raise ValueError('Choose an available audio device.')
   return {'message':route(name,name_to_index[name],command=run)}
"""+anchor)
path.write_text(text)
# Retain the routing result, including partial stream failures, after refreshing.
path = root/'reliability_panels.py'
text = path.read_text()
anchor = "  if field.currentData():self.request(dict(action=action,name=field.currentData(),**kwargs),lambda _:self.refresh())"
assert text.count(anchor)==1
text = text.replace(anchor, """  if not field.currentData():return
  if action=='audio-output':
   def updated(data):
    def loaded(snapshot):
     self.loaded(snapshot)
     self.status.setText(data.get('message','Output selected.'))
    self.request({'action':'audio-status'},loaded)
   self.request(dict(action=action,name=field.currentData(),**kwargs),updated)
  else:self.request(dict(action=action,name=field.currentData(),**kwargs),lambda _:self.refresh())""")
path.write_text(text)
# Keep the public Sound entry point and provide room for the extra controls.
path = root/'desktop.py'
text = path.read_text()
anchor = "        for title,cls in [('Sound',Sound),('Network',Network),('Storage',Storage),('System Monitor',Monitor),('Display',Display)]:"
assert text.count(anchor)==1
text = text.replace(anchor, "        if name=='Sound':return self.window('Sound',Sound(self),(640,490))\n"+anchor.replace("('Sound',Sound),", ""))
path.write_text(text)
for name in ('system_apps.py','desktop.py','reliability_backend.py','reliability_panels.py','audio_output_backend.py','audio_output_panel.py'):
    ast.parse((root/name).read_text())
print('PASS: native Sound panel and advanced output routing installed.')
