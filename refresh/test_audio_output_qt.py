"""Offscreen panel smoke test; hardware commands are mocked."""
import os
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
from unittest.mock import Mock, patch
from PySide6.QtWidgets import QApplication
from audio_output_panel import Sound
import system_apps
assert system_apps.Sound is Sound

app = QApplication.instance() or QApplication([])
with patch.object(Sound,'request', autospec=True) as request:
    panel = Sound(Mock())
    request.assert_called_once()
    assert request.call_args.args[1] == {'action':'status'}
    data = {'default_output':'hdmi','outputs':[
        {'name':'speaker','description':'Analog Speakers','muted':False,'percent':35},
        {'name':'hdmi','description':'HDMI Monitor','muted':False,'percent':60},
        {'name':'ps5','description':'DualSense','muted':True,'percent':90}]}
    panel.loaded(data)
    assert panel.output.count()==3 and panel.output.currentData()=='hdmi'
    panel.output.setCurrentIndex(panel.output.findData('speaker'))
    assert panel.slider.value()==35
    panel.use_output.click()
    assert request.call_args.args[1]=={'action':'select','name':'speaker','move':True}
    panel.slider.setValue(55)
    panel.volume_button.click()
    assert request.call_args.args[1]=={'action':'volume','name':'speaker','percent':55}
    panel.output.setCurrentIndex(panel.output.findData('ps5'))
    assert panel.mute_button.text()=='Unmute'
    panel.mute_button.click()
    assert request.call_args.args[1]=={'action':'mute','name':'ps5'}
    panel.loaded({'default_output':'','outputs':[]})
    assert not panel.use_output.isEnabled() and not panel.slider.isEnabled()
    panel.close()
print('PASS: native Sound output selection, live audio option, volume, mute, and no-device state.')
