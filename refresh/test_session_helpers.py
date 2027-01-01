"""Regression checks with mocked helpers; do not manipulate a real session."""
import io
import os
import sys
import tempfile
from pathlib import Path
import signal
import subprocess
import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch
from session_helpers import run_optional, start_optional, stop_child, stop_children
from session_supervisor import supervise

class StartupTests(unittest.TestCase):
    def setUp(self):
        self.log = io.BytesIO()
    def test_optional_command_timeout_or_missing(self):
        for error in (subprocess.TimeoutExpired('helper', 10), FileNotFoundError()):
            runner = Mock(side_effect=error)
            self.assertFalse(run_optional('DBus', ['helper'], {}, self.log, 10, runner=runner))
            runner.assert_called_once()
        self.assertIn(b'continuing startup', self.log.getvalue())
    def test_optional_command_nonzero_and_success(self):
        for code in (0, 1):
            runner = Mock(return_value=SimpleNamespace(returncode=code))
            self.assertEqual(run_optional('Display', ['helper'], {}, self.log, 60, runner=runner), code == 0)
    def test_optional_spawn_missing_then_next_service_starts(self):
        children = []
        self.assertFalse(start_optional('Bluetooth', ['helper'], {}, self.log, children, spawn=Mock(side_effect=FileNotFoundError())))
        child = Mock()
        self.assertTrue(start_optional('Power', ['helper'], {}, self.log, children, spawn=Mock(return_value=child)))
        self.assertEqual(children, [child])
    def test_stop_race(self):
        child = Mock()
        child.poll.return_value = None
        child.terminate.side_effect = ProcessLookupError()
        self.assertTrue(stop_child(child, self.log))
        child.wait.assert_called_once_with(timeout=4)
    def test_stubborn_child_cannot_block_other_cleanup(self):
        stubborn, other = Mock(), Mock()
        for child in (stubborn, other):
            child.poll.return_value = None
        stubborn.wait.side_effect = subprocess.TimeoutExpired('stubborn', 4)
        stop_children([other, stubborn], self.log)
        stubborn.kill.assert_called_once()
        self.assertEqual([call.kwargs['timeout'] for call in stubborn.wait.call_args_list], [4, 2])
        other.terminate.assert_called_once()
        self.assertIn(b'cleanup incomplete', self.log.getvalue())
    def test_stop_during_spawn_has_no_recovery(self):
        child = Mock()
        child.poll.return_value = None
        def spawn(*args, **kwargs):
            signal.getsignal(signal.SIGTERM)(signal.SIGTERM, None)
            return child
        self.assertEqual(supervise(['fake'], {}, self.log, spawn=spawn), 0)
        child.terminate.assert_called_once()
        child.wait.assert_called_once_with(timeout=4)
    def test_stubborn_desktop_is_killed_after_stop(self):
        child = Mock()
        child.poll.return_value = None
        def wait(timeout):
            if timeout == 0.5:
                signal.getsignal(signal.SIGTERM)(signal.SIGTERM, None)
                raise subprocess.TimeoutExpired('desktop', timeout)
            if timeout == 4:
                raise subprocess.TimeoutExpired('desktop', timeout)
            return -signal.SIGKILL
        child.wait.side_effect = wait
        spawn = Mock(return_value=child)
        self.assertEqual(supervise(['fake'], {}, self.log, spawn=spawn), 0)
        spawn.assert_called_once()
        child.terminate.assert_called_once()
        child.kill.assert_called_once()
        self.assertEqual([c.kwargs['timeout'] for c in child.wait.call_args_list], [0.5, 4, 2])

class LauncherIntegrationTests(unittest.TestCase):
    def test_helper_failure_does_not_prevent_desktop_launch(self):
        import wayland_session as launcher
        import session_helpers
        with tempfile.TemporaryDirectory() as temp:
            log = Path(temp) / '.local/state/macaque/session.log'
            recovery = SimpleNamespace(consume=lambda env, path: False)
            appearance = SimpleNamespace(apply=lambda mode: None, saved_mode=lambda: 'classic')
            failures = Mock(side_effect=FileNotFoundError())
            failed_run = Mock(side_effect=subprocess.TimeoutExpired('helper', 10))
            # Exercise real helper handling, inject failures only at process boundaries.
            def run(*args, **kwargs):
                return session_helpers.run_optional(*args, **kwargs, runner=failed_run)
            def start(*args, **kwargs):
                return session_helpers.start_optional(*args, **kwargs, spawn=failures)
            with patch.dict(os.environ, {'WAYLAND_DISPLAY':'test-wayland', 'XDG_RUNTIME_DIR':temp}, clear=True), \
                 patch.object(sys, 'argv', ['wayland_session.py']), \
                 patch.dict(sys.modules, {'recovery_mode':recovery, 'appearance_sync':appearance}), \
                 patch.object(launcher.Path, 'home', return_value=Path(temp)), \
                 patch.object(launcher.shutil, 'which', return_value='/fake/helper'), \
                 patch.object(launcher, 'run_optional', side_effect=run), \
                 patch.object(launcher, 'start_optional', side_effect=start), \
                 patch('session_supervisor.supervise', return_value=0) as desktop:
                self.assertEqual(launcher.main(), 0)
                desktop.assert_called_once()
                self.assertEqual(failed_run.call_count, 2)
                self.assertEqual(failures.call_count, 4)
            self.assertEqual(log.read_bytes().count(b'continuing startup'), 6)

if __name__ == '__main__':
    unittest.main()
