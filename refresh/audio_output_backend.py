"""Per-user PipeWire/PulseAudio output selection and stream routing."""
import json
import math
import os
import struct
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

from reliability_backend import native

def run(args):
    return subprocess.check_output(args, text=True, stderr=subprocess.STDOUT, timeout=4)

def status():
    sinks = json.loads(run(['pactl', '--format=json', 'list', 'sinks']))
    outputs = []
    for sink in sinks:
        levels = [int(v['value_percent'].rstrip('%')) for v in sink.get('volume', {}).values()]
        outputs.append(dict(name=sink['name'], index=sink['index'],
                            description=sink.get('description') or sink['name'],
                            muted=bool(sink.get('mute')), percent=min(100, max(0, round(sum(levels)/len(levels)) if levels else 0))))
    default = run(['pactl', 'get-default-sink']).strip() if outputs else ''
    return dict(outputs=outputs, default_output=default)

def route(name, index, move=True, command=None):
    """Set the chosen default; optionally move live streams without restarting apps."""
    command = command or run
    command(['pactl', 'set-default-sink', name])
    if not move:
        return 'Output selected. Existing audio left unchanged.'
    try:
        streams = json.loads(command(['pactl', '--format=json', 'list', 'sink-inputs']))
    except (OSError, ValueError, subprocess.SubprocessError):
        return 'Output selected, but playing audio could not be listed.'
    moved = failed = 0
    for stream in streams:
        stream_id = stream.get('index')
        if str(stream.get('sink')) == str(index):
            continue
        if type(stream_id) is not int:
            failed += 1
            continue
        try:
            command(['pactl', 'move-sink-input', str(stream_id), name])
            moved += 1
        except (OSError, subprocess.SubprocessError):
            failed += 1
    if failed:
        return f'Output selected. Moved {moved} audio streams; {failed} could not be moved. Restart those apps if needed.'
    return f'Output selected. Moved {moved} playing audio streams.' if moved else 'Output selected. Audio is ready.'

def test_tone(name):
    fd, filename = tempfile.mkstemp(suffix='.wav')
    os.close(fd)
    try:
        with wave.open(filename, 'wb') as wav:
            wav.setparams((1, 2, 24000, 0, 'NONE', 'not compressed'))
            wav.writeframes(b''.join(struct.pack('<h', int(1800*math.sin(2*math.pi*440*i/24000))) for i in range(12000)))
        run(['paplay', '--device='+name, filename])
    finally:
        Path(filename).unlink(missing_ok=True)

def action(payload):
    op = payload.get('action')
    if op == 'status':
        return status()
    if op not in ('select', 'volume', 'mute', 'test'):
        raise ValueError('Unknown audio output action.')
    native()
    state = status()
    name = payload.get('name')
    device = next((item for item in state['outputs'] if item['name'] == name), None)
    if device is None:
        raise ValueError('That output is no longer available. Refresh the device list.')
    if op == 'select':
        move = payload.get('move', True)
        if type(move) is not bool:
            raise ValueError('Choose whether to move playing audio.')
        message = route(name, device['index'], move)
    elif op == 'volume':
        percent = payload.get('percent')
        if type(percent) is not int or not 0 <= percent <= 100:
            raise ValueError('Volume must be 0–100%.')
        run(['pactl', 'set-sink-volume', name, str(percent)+'%'])
        message = 'Output volume updated.'
    elif op == 'mute':
        run(['pactl', 'set-sink-mute', name, '0' if device['muted'] else '1'])
        message = 'Output mute updated.'
    else:
        test_tone(name)
        message = 'Test tone played on the selected output.'
    return dict(status(), message=message, selected_output=name, operation=op)

if __name__ == '__main__':
    try:
        print(json.dumps(action(json.loads(sys.stdin.read(32768)))))
    except Exception as ex:
        print(str(ex.output).strip() if isinstance(ex, subprocess.CalledProcessError) else str(ex), file=sys.stderr)
        sys.exit(1)
