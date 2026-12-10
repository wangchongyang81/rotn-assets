"""Run a command under one of the pod's two GPU slots, taking whichever a lane frees first.
Usage: python slot.py <command> [args...]   (ROTN_POD names the pod's locks, as in run.sh)

A lane frees its slot and takes it again within milliseconds between steps. A one-off that took
turns on the two locks, 20 s each, was served only when it happened to stand at the slot being
freed: half the hand-overs passed it by, and behind two busy lanes it could wait out a training.
Here one waiter blocks on each lock, so the first slot freed is ours; the other waiter lets go of
its slot the moment it gets it."""
import fcntl, os, subprocess, sys, threading

R = "/workspace/rotn"
P = os.environ.get("ROTN_POD", "")
won, one, got = threading.Event(), threading.Lock(), []

def wait(s):
    f = open(f"{R}/logs/gpu{P}-{s}.lock", "a")
    fcntl.flock(f, fcntl.LOCK_EX)
    with one:
        if got:                          # the other slot came first
            fcntl.flock(f, fcntl.LOCK_UN); return
        got.append((s, f))
    won.set()

if len(sys.argv) < 2:
    sys.exit(__doc__)
for s in (1, 2):
    threading.Thread(target=wait, args=(s,), daemon=True).start()
won.wait()
print(f"slot {got[0][0]}", flush=True)
rc = subprocess.call(sys.argv[1:])
sys.stdout.flush(); sys.stderr.flush()
os._exit(rc if rc >= 0 else 1)           # the other waiter may still be blocked: leave without it
