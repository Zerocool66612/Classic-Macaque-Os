"""No real power actions or desktop processes are invoked by these tests."""
import io
import signal
import subprocess
import unittest
from types import SimpleNamespace
from unittest.mock import Mock
from power_request import argv, request
from session_supervisor import supervise

NATIVE={'MACAQUE_NATIVE_SESSION':'1'}
class PowerTests(unittest.TestCase):
    def test_allowlisted_actions(self):
        for name, method in [('reboot','Reboot'),('poweroff','PowerOff')]:
            runner=Mock(return_value=SimpleNamespace(returncode=0,stdout='',stderr=''))
            request(name,NATIVE,runner)
            runner.assert_called_once_with(argv(name,NATIVE),capture_output=True,text=True,timeout=50)
            self.assertEqual(argv(name,NATIVE)[-3:],[method,'b','true'])
            self.assertIn('--allow-interactive-authorization=yes',argv(name,NATIVE))
    def test_refuse_preview_and_unknown(self):
        runner=Mock()
        for action,env in [('reboot',{}),('poweroff',dict(NATIVE,MACAQUE_PREVIEW_SESSION='1')),('halt',NATIVE)]:
            with self.assertRaises(ValueError):request(action,env,runner)
        runner.assert_not_called()
    def test_denial_and_timeout_no_retry(self):
        for runner,pattern in [(Mock(return_value=SimpleNamespace(returncode=1,stdout='',stderr='Access denied')), 'Access denied'), (Mock(side_effect=subprocess.TimeoutExpired('busctl',50)), 'Could not confirm')]:
            with self.assertRaisesRegex(RuntimeError,pattern):request('reboot',NATIVE,runner)
            self.assertEqual(runner.call_count,1)

class RecoveryTests(unittest.TestCase):
    def simulate(self,codes,env=None,allowed=True):
        spawned=[];log=io.BytesIO()
        def spawn(argv,**kw):
            spawned.append(dict(kw['env']))
            code=codes[len(spawned)-1]
            return SimpleNamespace(wait=lambda **kwargs:code,poll=lambda:code)
        result=supervise(['fake'],env or NATIVE,log,allow_recovery=allowed,spawn=spawn)
        return result,spawned,log.getvalue()
    def test_crash_recovers_once(self):
        code,attempts,log=self.simulate([-signal.SIGSEGV,0]);self.assertEqual(code,0)
        self.assertEqual(len(attempts),2);self.assertNotIn('MACAQUE_SAFE_SESSION',attempts[0]);self.assertEqual(attempts[1]['MACAQUE_SAFE_SESSION'],'1');self.assertIn(b'one safe-session restart',log)
    def test_repeated_crash_is_bounded(self):
        code,attempts,_=self.simulate([1,2]);self.assertEqual(code,2);self.assertEqual(len(attempts),2)
    def test_no_restart_on_normal_exit_or_signal_or_safe_or_preview(self):
        for code,env,allowed in [(0,NATIVE,True),(-signal.SIGTERM,NATIVE,True),(-signal.SIGINT,NATIVE,True),(-signal.SIGHUP,NATIVE,True),(1,dict(NATIVE,MACAQUE_SAFE_SESSION='1'),True),(1,NATIVE,False)]:
            actual,attempts,_=self.simulate([code],env,allowed);self.assertEqual(actual,code);self.assertEqual(len(attempts),1)
    def test_supervisor_stop_does_not_restart(self):
        child=Mock();child.poll.return_value=None
        def first_wait(*a,**kw):
            signal.getsignal(signal.SIGTERM)(signal.SIGTERM,None)
            child.wait.side_effect=None;child.wait.return_value=-signal.SIGTERM
            raise subprocess.TimeoutExpired('fake',0.5)
        child.wait.side_effect=first_wait
        spawn=Mock(return_value=child)
        self.assertEqual(supervise(['fake'],NATIVE,io.BytesIO(),spawn=spawn),0);spawn.assert_called_once();child.terminate.assert_called_once()

if __name__=='__main__':unittest.main()
