#!/usr/bin/env python3
"""Run tools/voice.sh for one project under the gpu lock, and restart it if TTS stalls.

Qwen3-TTS occasionally runs away on a clip (no max_new_tokens cap) and never finishes. This wrapper watches the
log; if it shows no new output for 180 s while generate_voiceover.py runs, it kills that python process and
re-runs (finished clips are cached, so only the stuck one is redone). If the same clip hangs twice, reword it.

Usage: python3 tools/voice_guard.py <slug>        log: dev/voice-<slug>.log (truncated at start)
The log always ends with "[guard] done" (exit 0) or "[guard] gave up" (exit 1); wait on those, not on "stalled",
which only means one attempt was killed and retried.
"""
import os
import signal
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
slug = sys.argv[1]
log = ROOT / "dev" / f"voice-{slug}.log"
log.parent.mkdir(exist_ok=True)
log.write_text("")
env = dict(os.environ, PROJECT=slug)


def descendants(pid: int) -> list[int]:
    out = subprocess.run(["pgrep", "-P", str(pid)], capture_output=True, text=True).stdout.split()
    res = []
    for c in out:
        res.append(int(c))
        res += descendants(int(c))
    return res


for attempt in range(8):
    with open(log, "a") as f:
        f.write(f"[guard] attempt {attempt + 1}\n")
        p = subprocess.Popen(["tools/with-lock.sh", "gpu", "tools/voice.sh"], cwd=ROOT, env=env,
                             stdout=f, stderr=subprocess.STDOUT)
    last, size, killed = time.time(), log.stat().st_size, False
    while p.poll() is None:
        time.sleep(10)
        s = log.stat().st_size
        waiting = "waiting for 'gpu'" in log.read_text()[-300:]
        if s != size or waiting:
            size, last = s, time.time()
        elif time.time() - last > 180:
            for d in descendants(p.pid):
                cmd = subprocess.run(["ps", "-o", "command=", "-p", str(d)], capture_output=True, text=True).stdout
                if "generate_voiceover.py" in cmd:
                    os.kill(d, signal.SIGKILL)
                    killed = True
            with open(log, "a") as f:
                f.write("[guard] stalled > 180 s: killed generate_voiceover.py\n")
            last = time.time()
    if "VOICE DONE" in log.read_text() and not killed:
        break
else:
    with open(log, "a") as f:
        f.write("[guard] gave up after 8 attempts\n")
    sys.exit(1)
with open(log, "a") as f:
    f.write("[guard] done\n")
