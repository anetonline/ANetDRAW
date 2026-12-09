#!/usr/bin/env python3
"""v0.3.0: keys with modifiers, Shift+arrow selection, Ctrl+C/X, and the
recovery copy (hang-up, idle timer), over the real DOOR32.SYS socket path.

Usage: tests/v030_session.py path/to/anetdraw [--slow]
  --slow also runs the idle-timer test (about 2.5 minutes).
"""
import os
import shutil
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from phase1_session import Session, check, FAILS, answer_canvas_choice  # noqa: E402
from phase2_tools import ctrl  # noqa: E402

ESC = b"\x1b"
S_RIGHT, S_DOWN = b"\x1b[1;2C", b"\x1b[1;2B"


class Door(Session):
    def __init__(self, binary, keep_dir=None, extra_args=()):
        self._keep = keep_dir
        super().__init__(binary, extra_args=extra_args)

    def _start_posix(self, binary, extra_args):
        if self._keep:
            shutil.rmtree(self.dir, ignore_errors=True)
            self.dir = self._keep
        super()._start_posix(binary, extra_args)

    def status(self):
        return self.row(self.screen.lines - 1)

    def text(self, y, n=20):
        return self.row(y)[:n]

    def has(self, t):
        return any(t in self.row(y) for y in range(self.screen.lines))

    def hang_up(self, wait=5.0):
        self.sock.close()
        try:
            self.proc.wait(wait)
        except Exception:
            self.proc.kill()
        return self.proc.returncode


def start(binary, keep=None, args=()):
    d = Door(binary, keep, args)
    d.read(d.startup_secs)
    d.send(b" ", 1.0)          # past the splash
    return d


def main():
    binary = os.path.abspath(sys.argv[1])
    slow = "--slow" in sys.argv

    # ---- keys with modifiers never type anything
    d = start(binary)
    answer_canvas_choice(d)
    d.send(ctrl("L"), 0.8)
    for seq in (S_RIGHT, b"\x1b[1;5C", b"\x1b[1;3D", b"\x1b[3;5~",
                b"\x1b[2$", b"\x1b[a", b"\x1bOc", b"\x1b[99X", b"\x1b[1;2;3;4;5;6;7;8;9;10;11Q"):
        d.send(seq, 0.3)
    d.send(ESC, 1.0)   # Esc out of the selection the Shift+Right started
    blank = all(not d.row(y).strip() for y in range(0, 20))
    check(blank, "modifier keys and unknown sequences leave the canvas empty: %r" % d.row(0)[:30])
    d.send(b"\x1b[H\x1b[1;2P\x1b[15;2~", 0.6)     # Shift+F1, Shift+F5: still the F-key glyphs
    check(d.text(0, 2) == "\u2591\u2580", "Shift+F1 / Shift+F5 act as F1 / F5: %r" % d.text(0, 4))
    d.hang_up()

    # ---- Shift+arrow selection from the Draw tool, ^C / ^V, ^X, Del
    d = start(binary)
    answer_canvas_choice(d)
    d.send(b"ABCDEF\r123456", 0.8)
    d.send(b"\x1b[H", 0.4)                  # Home (row 1)
    d.send(b"\x1b[A", 0.4)                  # up to row 0
    d.send(S_RIGHT * 2, 0.6)
    check("Marked 3x1" in d.status(), "Shift+Right x2 marks 3 cells: %r" % d.status()[16:50])
    d.send(S_DOWN, 0.6)
    check("Marked 3x2" in d.status(), "Shift+Down grows it to 3x2: %r" % d.status()[16:50])
    d.send(ctrl("C"), 0.6)
    check("Copied 3x2" in d.status(), "^C copies the block: %r" % d.status()[16:50])
    d.send(b"\x1b[B\x1b[A", 0.5)
    check("Draw" in d.status(), "after the copy it's back in the Draw tool: %r" % d.status()[16:50])
    d.send(b"\x1b[B\x1b[B\x1b[H", 0.5)
    d.send(ctrl("V"), 0.5)
    d.send(b"\r", 0.5)
    d.send(ESC, 0.8)
    check(d.text(3, 3) == "ABC" and d.text(4, 3) == "123", "^V Enter stamps it: %r %r" % (d.text(3, 6), d.text(4, 6)))
    d.send(b"\x1b[A\x1b[A\x1b[A\x1b[A\x1b[H", 0.5)   # top-left
    d.send(S_RIGHT, 0.4)
    d.send(ctrl("X"), 0.6)
    check(d.text(0, 6) == "  CDEF", "^X cuts the marked cells: %r" % d.text(0, 6))
    d.send(b"\x1b[H\x1b[B" + S_RIGHT + S_RIGHT, 0.5)
    d.send(b"\x1b[3~", 0.6)
    check(d.text(1, 6) == "   456", "Del erases the marked block: %r" % d.text(1, 6))
    d.send(b"\x1b[H" + S_RIGHT, 0.4)
    d.send(ESC, 0.6)
    check("Draw" in d.status(), "Esc drops the mark and returns to Draw: %r" % d.status()[16:40])
    d.send(b"Z", 0.5)
    check(d.text(1, 6) == " Z 456", "and typing types again: %r" % d.text(1, 6))
    d.send(ctrl("C"), 0.6)
    check("Mark a block first" in d.status(), "^C with nothing marked explains: %r" % d.status()[16:60])
    d.hang_up()

    # ---- block commands from Moebius: rows left / right, crop
    d = start(binary)
    answer_canvas_choice(d)
    d.send(b"  AB\r   CD", 0.6)
    d.send(b"\x1b[A\x1b[H", 0.4)                     # top-left
    d.send(S_RIGHT * 7 + S_DOWN, 0.8)                 # mark 8x2
    d.send(b">", 0.6)
    check(d.text(0, 8) == "      AB" and d.text(1, 8) == "      CD", "> moves each row to the right edge: %r %r"
          % (d.text(0, 8), d.text(1, 8)))
    d.send(b"<", 0.6)
    check(d.text(0, 8).rstrip() == "AB" and d.text(1, 8).rstrip() == "CD", "< moves them to the left edge: %r %r"
          % (d.text(0, 8), d.text(1, 8)))
    d.send(b"\x1b", 0.5)
    d.send(b"\x1b[A\x1b[H" + S_RIGHT, 0.5)           # mark AB / CD: 2x2
    d.send(S_DOWN, 0.5)
    d.send(b"o", 0.8)
    check(d.has("Crop the canvas to this 2x2 block"), "O asks before cropping")
    d.send(b"y", 1.0)
    check("Cropped to 2x" in d.status(), "Y crops: %r" % d.status()[16:60])
    check(d.text(0, 3).startswith("AB") and d.text(1, 3).startswith("CD"), "the block is the whole drawing: %r %r"
          % (d.text(0, 3), d.text(1, 3)))
    d.hang_up()

    # ---- hang-up keeps the drawing; the next visit offers it back
    d = start(binary)
    keep = d.dir
    answer_canvas_choice(d)
    d.send(b"SAVE ME", 0.8)
    d.hang_up()
    rec = None
    for root, _, files in os.walk(os.path.join(keep, "anetdraw_data")):
        if "recover.ans" in files:
            rec = os.path.join(root, "recover.ans")
    check(rec is not None, "a hang-up writes recover.ans in the caller's folder")
    d = start(binary, keep)
    check(d.has("wasn't saved"), "the next visit asks to bring it back")
    d.send(b"y", 1.2)
    check(d.text(0, 7) == "SAVE ME", "Y brings the drawing back: %r" % d.text(0, 10))
    check("Welcome back" in d.status(), "with a welcome-back message: %r" % d.status()[16:60])
    d.hang_up()
    d = start(binary, keep)
    check(d.has("wasn't saved"), "still unsaved: asked again next time")
    d.send(b"n", 1.2)
    answer_canvas_choice(d)
    check(not rec or not os.path.exists(rec), "N throws the copy away")
    check(not d.row(0).strip(), "and starts a blank drawing: %r" % d.row(0)[:20])
    d.hang_up()

    # ---- quitting with "don't save" leaves no recovery copy behind
    d = start(binary)
    answer_canvas_choice(d)
    d.send(b"THROW AWAY", 0.6)
    d.send(ESC, 1.0)
    d.send(b"q", 1.0)
    check(d.has("Save your drawing before you quit"), "quitting asks to save")
    d.send(b"n", 1.5)
    gone = d.proc.poll() is not None
    left = any("recover.ans" in f for _, _, f in os.walk(os.path.join(d.dir, "anetdraw_data")))
    check(gone and not left, "N quits and keeps no copy (quit=%s, copy=%s)" % (gone, left))
    d.hang_up()

    # ---- idle timer (--idle 2: warning at 1 minute, gone at 2)
    if slow:
        d = start(binary, None, ("--idle", "2"))
        answer_canvas_choice(d)
        d.send(b"IDLE", 0.5)
        d.read(66)
        check("Still there?" in d.status(), "a warning a minute before the idle limit: %r" % d.status()[16:70])
        d.read(60)
        code = d.proc.poll()
        check(code is not None, "the door lets an idle caller go at the limit")
        found = any("recover.ans" in f for _, _, f in os.walk(os.path.join(d.dir, "anetdraw_data")))
        check(found, "and keeps their unsaved drawing")
        d.hang_up()

    print("%d failure(s)" % len(FAILS))
    sys.exit(1 if FAILS else 0)


if __name__ == "__main__":
    main()
