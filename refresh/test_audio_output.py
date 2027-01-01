import json
import os
import subprocess
import unittest
from unittest.mock import patch
import audio_output_backend as audio

SPEAKER = 'alsa_output.pci-0000_0d_00.4.analog-stereo'
CONTROLLER = 'alsa_output.usb-Sony_DualSense-00.analog-surround-40'
HDMI = 'alsa_output.pci-0000_0b_00.1.hdmi-stereo-extra2'
SINKS = [{'name':name,'index':index,'description':label,'mute':muted,'volume':{'front-left':{'value_percent':'60%'},'front-right':{'value_percent':'40%'}}}
         for name,index,label,muted in [(SPEAKER,62,'Speakers',False),(HDMI,61,'HDMI',False),(CONTROLLER,58,'DualSense',True)]]

class BackendTests(unittest.TestCase):
    def setUp(self):
        self.default = HDMI
        self.streams = [{'index':631,'sink':61},{'index':632,'sink':58},{'index':633,'sink':62}]
        self.calls = []
        self.fail_stream = None
        self.guard = patch.dict(os.environ, {'MACAQUE_NATIVE_SESSION':'1','MACAQUE_PREVIEW_SESSION':'0'})
        self.guard.start()
        self.mock = patch.object(audio, 'run', side_effect=self.command)
        self.mock.start()
        self.addCleanup(self.guard.stop)
        self.addCleanup(self.mock.stop)

    def command(self, args):
        self.calls.append(args)
        if args == ['pactl','--format=json','list','sinks']:return json.dumps(SINKS)
        if args == ['pactl','get-default-sink']:return self.default
        if args == ['pactl','--format=json','list','sink-inputs']:return json.dumps(self.streams)
        if args[1] == 'set-default-sink':self.default = args[2]
        if args[1] == 'move-sink-input' and args[2] == self.fail_stream:
            raise subprocess.CalledProcessError(1,args,output='Stream disappeared.')
        return ''

    def test_status_lists_real_devices_and_defaults(self):
        state = audio.action({'action':'status'})
        self.assertEqual(state['default_output'], HDMI)
        self.assertEqual([x['name'] for x in state['outputs']], [SPEAKER, HDMI, CONTROLLER])
        self.assertEqual(state['outputs'][0]['percent'], 50)
        self.assertTrue(state['outputs'][2]['muted'])

    def test_select_routes_active_game_and_skips_already_routed(self):
        state = audio.action({'action':'select','name':SPEAKER,'move':True})
        self.assertEqual(state['default_output'], SPEAKER)
        self.assertEqual([cmd for cmd in self.calls if cmd[1]=='move-sink-input'],
                         [['pactl','move-sink-input','631',SPEAKER],['pactl','move-sink-input','632',SPEAKER]])
        self.assertIn('Moved 2',state['message'])

    def test_failure_message_and_optional_move(self):
        self.fail_stream = '632'
        response = audio.action({'action':'select','name':SPEAKER})
        self.assertIn('1 could not be moved', response['message'])
        self.assertEqual(response['default_output'],SPEAKER)
        self.calls.clear()
        audio.action({'action':'select','name':HDMI,'move':False})
        self.assertFalse(any(c[1]=='move-sink-input' for c in self.calls))

    def test_explicit_volume_and_mute_never_target_another_device(self):
        audio.action({'action':'volume','name':SPEAKER,'percent':35})
        audio.action({'action':'mute','name':CONTROLLER})
        self.assertIn(['pactl','set-sink-volume',SPEAKER,'35%'], self.calls)
        self.assertIn(['pactl','set-sink-mute',CONTROLLER,'0'], self.calls)
        for payload in ({'action':'volume','name':SPEAKER,'percent':101},
                        {'action':'select','name':'missing'}, {'action':'select','name':SPEAKER,'move':'yes'}):
            with self.assertRaises(ValueError):audio.action(payload)

    def test_preview_cannot_modify_audio(self):
        with patch.dict(os.environ, {'MACAQUE_PREVIEW_SESSION':'1'}):
            with self.assertRaises(ValueError):audio.action({'action':'select','name':SPEAKER})
        self.assertEqual(self.calls, [])

    def test_advanced_audio_devices_routes_existing_streams(self):
        import reliability_backend as hardware
        with patch.object(hardware,'audio_status',return_value=audio.status()), patch.object(hardware,'run',side_effect=self.command):
            response = hardware.action({'action':'audio-output','name':SPEAKER})
        self.assertEqual(self.default,SPEAKER)
        self.assertIn('Moved 2',response['message'])
        self.assertIn(['pactl','move-sink-input','631',SPEAKER], self.calls)

    def test_empty_devices(self):
        with patch.object(audio,'run',return_value='[]') as run:
            self.assertEqual(audio.status(), {'outputs':[],'default_output':''})
            run.assert_called_once_with(['pactl','--format=json','list','sinks'])

if __name__ == '__main__':
    unittest.main()
