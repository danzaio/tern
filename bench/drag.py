"""Passes a frame while a finger drags a phone-sized omp chat, headless.

drag.py TERN_EXE APPEARANCE OUT: starts `tern serve`, plays the scrollback
fixture, drags it 24 steps a round and prints each round's histogram.
"""
import collections
import json
import os
import subprocess
import sys
import time

exe, appearance, out = sys.argv[1:4]
PORT = "7990"
FIXTURE = "goldens/fixtures/omp-scrollback.jsonl"


def ctl(command, check=True):
    run = subprocess.run(
        [exe, "ctl", "--control", PORT, command],
        capture_output=True, text=True, encoding="utf-8", timeout=300,
    )
    text = (run.stdout + run.stderr).strip()
    if check and (run.returncode or '"ok":false' in text):
        raise RuntimeError(f"{command}: {text}")
    return text


def drag():
    ctl("scroll 60")
    ctl("wait 1500")
    passes, backdrops = collections.Counter(), collections.Counter()
    ctl("touch down 1 180 500")
    y = 500
    for step in range(24):
        y += -9 if step < 12 else 9
        ctl("perf mark")
        ctl(f"touch move 1 180 {y}")
        frame = json.loads(ctl("perf since"))
        if frame["frames"]:
            passes[int(frame["passes"]["max"])] += 1
            backdrops[int(frame["backdrops"]["max"])] += 1
    ctl(f"touch up 1 180 {y}")
    return dict(sorted(passes.items())), dict(sorted(backdrops.items()))


os.makedirs(out, exist_ok=True)
server = subprocess.Popen([exe, "serve", "--control", PORT, "--out", out])
started = time.time()
while '"ok":true' not in ctl("ready", check=False):
    if server.poll() is not None or time.time() - started > 3000:
        sys.exit(f"tern did not start: {server.poll()}")
    time.sleep(5)
print(f"ready after {time.time() - started:.0f} s", flush=True)
for command in (f"appearance {appearance}", "size 393 873 2.75", "phone", "home-indicator 24", "ready"):
    ctl(command)
try:
    ctl(f'surface-play "{FIXTURE}" until s:1#138')
except RuntimeError as error:
    ctl("shot failed", check=False)
    ctl("quit", check=False)
    sys.exit(str(error))
ctl("scroll 60")
ctl("wait 500")
ctl("perf on")
for round_ in range(6):
    passes, backdrops = drag()
    print(f"round {round_}: passes {passes} backdrops {backdrops}", flush=True)
    print(ctl(f"shot {appearance}-{round_}"), flush=True)
ctl("quit", check=False)
