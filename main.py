"""Seven-Day Desk-Break Plan — make.fun entry.

Writes the seven-day desk-break plan to ``entry.txt`` in the directory
named by the ``MAKEFUN_OUTPUT_DIR`` environment variable when set (the
grader sandbox uses ``/output``), falling back to a local ``out/``
directory next to this script for local runs.

Gate (competition.yaml): entry.txt must be UTF-8 text of 1 to 1000
characters, not only white space.
"""

import os
import sys
from pathlib import Path

ENTRY = """SEVEN-DAY DESK-BREAK PLAN: 5 min a day, no equipment, at your desk. Move slowly; stop if it hurts.
MON 10:00 UNFOLD: chin tucks x10 (3s); shoulder rolls x10; stand, reach up, fingers laced, 20s x2; 5 breaths, in 4s out 6s.
TUE 11:00 EAGLE EYES: palms over eyes 20s; gaze far away 20s x3; slow blinks x10; look left, right, up, down, 3s each; shoulder rolls x10.
WED 15:00 SHOULDERS DOWN: squeeze blades, hold 5s x10; ear to shoulder 15s a side x2; hands behind back, lift 20s; wrist circles x10.
THU 10:30 SPINE SAVER: seated twist 20s a side x2, feet flat; chair cat-cow x8; side bend 15s a side; 5 breaths.
FRI 14:00 LEGS AWAKE: calf raises x15, holding desk; seated marching x20; ankle circles x10; quad stretch 15s a side.
SAT MORNING BREATHE OUT: box breathing 4-4-4-4 x5; neck half-circles x5; shoulder rolls x10; look 20 feet away 20s.
SUN EVENING FULL RESET: favourite move from each day, 45s each, then 5 breaths. You survived the week — your chair did not win."""


def validate_entry(text):
    """Enforce the competition gate before writing anything."""
    if not isinstance(text, str):
        raise ValueError("entry must be text")
    if not text.strip():
        raise ValueError("entry must not be only white space")
    if text != text.strip():
        raise ValueError("entry must not have leading or trailing white space")
    if any(ord(ch) < 32 and ch not in "\n\t" for ch in text):
        raise ValueError("entry must not contain control characters")
    if not 1 <= len(text) <= 1000:
        raise ValueError("entry must be 1 to 1000 characters, got %d" % len(text))
    return text


def output_dir():
    """Grader output dir from the environment, else local out/ by the script."""
    env_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if env_dir:
        return Path(env_dir)
    return Path(__file__).resolve().parent / "out"


def main():
    entry = validate_entry(ENTRY)
    dest_dir = output_dir()
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest = dest_dir / "entry.txt"
    # Atomic write: temp file in the same directory, flush + fsync, then
    # replace, so a reader never sees a partial entry.
    tmp = dest_dir / (".entry.txt.tmp.%d" % os.getpid())
    try:
        with open(tmp, "w", encoding="utf-8", newline="\n") as f:
            f.write(entry + "\n")
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, dest)
    except BaseException:
        try:
            tmp.unlink()
        except FileNotFoundError:
            pass
        raise
    # Read-back check: what landed on disk must be exactly the entry.
    written = dest.read_text(encoding="utf-8")
    if written != entry + "\n":
        raise ValueError("read-back mismatch: entry.txt does not match ENTRY")
    return 0


if __name__ == "__main__":
    sys.exit(main())
