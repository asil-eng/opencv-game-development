"""
live.py - auto-restart a script every time you save it
======================================================
Usage:
    python live.py step1_webcam.py
    python live.py game1_catch.py

Edit the file in VS Code, press Cmd+S, and the window restarts with your change.
If your code has an error, the error is printed and it waits for your next save.
Press Ctrl+C in this terminal to stop.
"""
import os
import subprocess
import sys
import time

if len(sys.argv) != 2:
    raise SystemExit("Usage: python live.py <script.py>")

script = sys.argv[1]
folder = os.path.dirname(os.path.abspath(script))


def last_change():
    """Newest modification time of any .py file in the folder."""
    return max(os.path.getmtime(os.path.join(folder, f))
               for f in os.listdir(folder) if f.endswith(".py"))


print(f"Watching {script} - save to restart, Ctrl+C to stop.")
seen = last_change()
proc = subprocess.Popen([sys.executable, script])

try:
    while True:
        time.sleep(0.3)
        changed = last_change()
        if changed != seen:
            seen = changed
            print("\n--- change saved, restarting ---")
            if proc.poll() is None:          # still running -> stop it
                proc.terminate()
                try:
                    proc.wait(timeout=3)
                except subprocess.TimeoutExpired:
                    proc.kill()
            proc = subprocess.Popen([sys.executable, script])
except KeyboardInterrupt:
    proc.terminate()
    print("\nStopped.")
