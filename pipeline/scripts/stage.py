"""Which stage a character's live lock is at, and the expression bar that follows from it.

A retrained lock installed by idcheck.py keeps the first lock beside it as <trigger>-v1.safetensors, so:
  v1      no -v1 file (no retrained lock was ever installed), or a -v1 file byte-identical to the live
          lock (a retrained lock was installed and then reverted: 18 Vama)
  stage2  a -v1 file that differs from the live lock
On 2026-12-12 this matched the known split exactly: 13 v1 (07 08 09 12 15 16 18 21 22 23 25 29 32), 21 stage 2.

The expression bar (owner, 2026-12-12 03:55, "narrower, strict"):
  stage2  the new lock holds at least HELD of the eight AND no fewer than the first lock (unchanged)
  v1      the new lock holds no fewer than the live lock; no tolerance. HELD is not lowered globally:
          stage 2 keeps its bar. 18 Vama's 4 to 2 is refused under both."""
import filecmp, pathlib

HELD = 5


def live_is_v1(live: pathlib.Path, v1: pathlib.Path) -> bool:
    if not live.exists():
        raise SystemExit(f"no live lock at {live}")
    return not v1.exists() or filecmp.cmp(live, v1, shallow=False)


def expr_need(v1_live: bool) -> int:
    """The minimum number held before the no-regression half of the check."""
    return 0 if v1_live else HELD


def expr_ok(held_new: int, held_first: int, v1_live: bool) -> bool:
    return held_new >= expr_need(v1_live) and held_new >= held_first


def expr_rule(v1_live: bool) -> str:
    return "no_regression" if v1_live else f"held_{HELD}_and_no_regression"
