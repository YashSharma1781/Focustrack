# FocusTrack
A local Python desktop focus timer and productivity analytics application. No database or third-party packages.

## Run
Use Python 3.10+ with Tkinter installed (included with standard Windows Python installations).

```bash
python focustrack.py
python -m unittest -v
```

Enter a task and duration, start, pause/resume, or finish and save. Completed sessions populate the history and seven-day chart. Export CSV using the button. Sessions are saved locally in `~/.focustrack/sessions.json`. Only one running instance is supported. This app tracks manually started sessions, not other applications or idle time.

## Learning guide
1. SessionStore: JSON persistence, atomic replacement and CSV export.
2. FocusTimer: monotonic clock, elapsed time and pause/resume state.
3. FocusTrack: Tkinter widgets, callbacks and event loop (`after`), without blocking the UI.
4. Analytics: group sessions by date and draw scaled bars on a Canvas.
5. Tests: temporary directories and mocked clocks.

Try adding a break timer, daily goal or task filters yourself. Core tests cover storage and timer behavior; GUI and Windows behavior require manual testing.
