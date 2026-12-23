import unittest
from tempfile import TemporaryDirectory
from pathlib import Path
from unittest.mock import patch
from focustrack import SessionStore, FocusTimer

class Tests(unittest.TestCase):
    def test_store(self):
        with TemporaryDirectory() as d:
            p=Path(d)/'sessions.json'; s=SessionStore(p); s.add('Study',60)
            self.assertEqual(SessionStore(p).sessions[0]['seconds'],60)
            self.assertEqual(s.daily(s.sessions[0]['date'][:10]),60)
            s.export(Path(d)/'out.csv'); self.assertIn('Study',(Path(d)/'out.csv').read_text())
    def test_pause_resume(self):
        t=FocusTimer(); t.reset(60)
        with patch('focustrack.time.monotonic',side_effect=[10,20,30,40]):
            t.resume(); t.pause(); t.resume(); t.pause()
        self.assertEqual(t.elapsed,20); self.assertEqual(t.remaining,40)
    def test_completion(self):
        t=FocusTimer(); t.reset(5)
        with patch('focustrack.time.monotonic',side_effect=[10,20]):
            t.resume(); t.update()
        self.assertEqual(t.elapsed,5); self.assertIsNone(t.started)
if __name__=='__main__': unittest.main()
