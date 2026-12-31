"""Keep real progress feedback and animate a separate pulse during the splash hold."""
from pathlib import Path
import sys
root=Path(sys.argv[1]) if len(sys.argv)>1 else Path('.')
old='Plymouth.SetBootProgressFunction(progress_callback);\nprogress_callback(0,0);'
new='''Plymouth.SetBootProgressFunction(progress_callback);
progress_callback(0,0);
# True boot progress is still drawn by progress_callback. This independent
# sweeping accent is activity feedback, not an invented completion percentage.
bar.SetOpacity(0.78);
pulse_image = bar_source.Scale(Math.Max(1,42*scale),16*scale);
pulse = Sprite(pulse_image);
pulse.SetPosition(x+91*scale,y+304*scale,2);
pulse.SetOpacity(0.95);
global.pulse_phase = 0;
fun refresh_activity() {
 global.pulse_phase = global.pulse_phase + 1;
 if (global.pulse_phase >= 100) global.pulse_phase = 0;
 travel = global.pulse_phase / 50;
 if (travel > 1) travel = 2 - travel;
 pulse.SetPosition(x+91*scale+416*scale*travel,y+304*scale,2);
}
Plymouth.SetRefreshFunction(refresh_activity);'''
paths=[root/'iso/startup/macaque.script']+[root/'desktop/boot-themes'/mode/'plymouth/macaque.script' for mode in ('classic','light','dark')]
for path in paths:
    s=path.read_text()
    assert s.count(old)==1,(path,'boot progress anchor missing')
    assert 'Plymouth.SetRefreshFunction' not in s,(path,'existing refresh callback')
    # A real boot/password/question callback must remain intact.
    required=('Plymouth.SetBootProgressFunction','Plymouth.SetDisplayPasswordFunction','Plymouth.SetDisplayQuestionFunction','Plymouth.SetDisplayNormalFunction','458*scale*progress')
    assert all(k in s for k in required)
    patched=s.replace(old,new,1)
    assert all(k in patched for k in required)
    path.write_text(patched)
print('PASS: activity pulse added to Classic, Light, Dark and installer boot artwork; genuine progress and prompt callbacks preserved.')
