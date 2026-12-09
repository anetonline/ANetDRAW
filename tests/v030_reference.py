#!/usr/bin/env python3
"""Reference image: the main menu's R line, the toolbox's Ref button and
Image import's choice (A art / R reference), for a caller and the sysop,
over the real DOOR32.SYS socket path.

Usage: tests/v030_reference.py path/to/anetdraw
"""
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from phase1_session import check, FAILS  # noqa: E402
from phase2_tools import Door, ESC  # noqa: E402

CAN = b"\x18" * 8   # ZMODEM cancel


def screen_has(d, text):
    return any(text in d.row(y) for y in range(d.screen.lines))


def main():
    binary = os.path.abspath(sys.argv[1])
    root = tempfile.mkdtemp(prefix="anetdraw_ref_")
    data = os.path.join(root, "data")

    # ---------------- a caller
    d = Door(binary, extra_args=("--data", data))
    d.read(d.startup_secs)
    d.send(b" ", 1.0)
    d.send(ESC, 1.2)
    check(screen_has(d, "R Reference image (trace a picture)"), "main menu: R Reference image")
    check(screen_has(d, "J Shared wall     V Revert to saved"), "main menu: Revert still there, beside the wall")
    check(not screen_has(d, "Tracing"), "no 'Tracing' wording left in the menu")
    d.send(b"m", 1.2)
    check(screen_has(d, "Import an image") and screen_has(d, "A Turn it into ANSI art")
          and screen_has(d, "R Reference image: draw over it"), "Image import asks: art or reference image")
    d.send(ESC, 1.0)
    check(not screen_has(d, "Import an image") and not screen_has(d, "ZMODEM"), "Esc cancels the question")
    d.send(ESC, 1.2)
    d.send(b"m", 1.2)
    d.send(b"r", 1.5)
    check(screen_has(d, "upload of your image now"), "caller: Import, R starts a reference image upload")
    d.send(CAN, 2.0)
    d.send(ESC, 1.2)
    d.send(b"m", 1.2)
    d.send(b"a", 1.5)
    check(screen_has(d, "Start the ZMODEM upload"), "caller: Import, A starts an image upload")
    d.send(CAN, 2.0)
    d.send(ESC, 1.2)
    d.send(b"r", 1.2)
    check(screen_has(d, "Reference image (to draw over)") and screen_has(d, "L Load an image"),
          "Esc R opens the reference image menu")
    d.send(ESC, 1.0)
    d.sock.close()
    d.proc.wait(5)

    # ---------------- the sysop: Image import, R browses disk for a reference image
    s = Door(binary, extra_args=("--data", data, "--sysop-level", "100"))
    s.read(s.startup_secs)
    s.send(b" ", 1.0)
    s.send(ESC, 1.2)
    s.send(b"m", 1.2)
    s.send(b"r", 1.5)
    check(screen_has(s, "Reference image") and screen_has(s, "(up a folder)"), "sysop: Import, R browses for a reference image")
    s.send(ESC, 1.2)
    s.send(ESC, 1.2)
    s.send(b"m", 1.2)
    s.send(b"a", 1.5)
    check(screen_has(s, "Import an image") and screen_has(s, "(up a folder)"), "sysop: Import, A browses for an image to convert")
    s.send(ESC, 1.0)
    s.sock.close()
    s.proc.wait(5)

    print("\n%d failure(s)" % len(FAILS))
    sys.exit(1 if FAILS else 0)


if __name__ == "__main__":
    main()
