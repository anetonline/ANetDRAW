# ANetDRAW v0.3.4 — an empty row stays put (December 2026)

ANetDRAW, the ANSI/ASCII art editor that runs as a BBS door or stand-alone (C / OpenDoors; Linux, FreeBSD, Raspberry Pi, macOS and Windows).

## Fixed

- **A drawing could move up by a row.** When a row filled the whole width and
  the row under it was completely empty, the empty row was gone after saving
  the drawing and opening it again, and everything below moved up. This was so
  in ANSI, ASCII, PCBoard, pipe-code and Ctrl-A files, in older versions too.

To update, replace the program and keep the `anetdraw_data` folder.

# ANetDRAW v0.3.3 — a much faster door (December 2026)

ANetDRAW, the ANSI/ASCII art editor that runs as a BBS door or stand-alone (C / OpenDoors; Linux, FreeBSD, Raspberry Pi, macOS and Windows).

## Faster

- **Drawing keeps up with the caller.** Each small update waited for the
  caller's computer to confirm the one before it. Now it goes out at once.
  In a test with a caller 60 ms away, the same mouse drag went from 23 screen
  updates to 115.
- **Windows: no second copy on the server.** Everything a caller drew was also
  drawn, letter by letter, in a window on the BBS computer, and the caller
  waited for that. That window now stays blank during a call; add `--console`
  to the command line to have it back.
- **Esc answers in about half the time.**

## Fixed

- If the BBS gave the caller's speed as 0 in DOOR32.SYS, ANetDRAW ran on the
  BBS computer's own screen and the caller saw nothing. It now goes to the
  caller.

To update, replace the program and keep the `anetdraw_data` folder.

# ANetDRAW v0.3.2 — ZMODEM and mouse fixes, and a macOS build (December 2026)

ANetDRAW, the ANSI/ASCII art editor that runs as a BBS door or stand-alone (C / OpenDoors; Linux, FreeBSD, Raspberry Pi, macOS and Windows).

## New since v0.3.1

- **macOS build.** `*_macos-universal.tar.gz` holds one program that runs
  natively on Apple silicon and Intel Macs. It's built for macOS 11 and
  later, uses only macOS's own system libraries and is ad-hoc signed.
  It's tested on macOS 15 and macOS 26 (the Intel half through Rosetta);
  older macOS versions haven't been tried.

## Fixed

- **ZMODEM download: nothing typed into the drawing afterwards.** On a
  slow or busy line the end of a download could send several closing
  messages. The caller's terminal answered each one, and the later
  answers were typed onto the canvas as stray characters. ANetDRAW now
  sends one per answer and waits out any late, out-of-date replies.
- **ZMODEM: no runaway resends on a slow or noisy line.** When the
  terminal asked for a resend, or answered late, ANetDRAW could resend
  the file header again and again, each round making more traffic, and
  on a long transfer the error count never reset. Late replies are now
  ignored, and the error count only resets once the transfer gets
  further than it has been, so a transfer either finishes or gives up
  cleanly.
- **Mouse: no stray characters from a slow line.** If a mouse report
  arrived in two pieces with a pause in between, the second piece was
  typed onto the canvas. ANetDRAW now waits longer for the rest of a
  report once it has started.
- Opening the SAUCE dialog or "Publish to the gallery" and leaving the
  title, author and group as they were no longer counts as a change, so
  it can't make a recovery copy of a drawing you chose not to save.

## For people building from source

- GitHub CI now builds and tests Linux and macOS (Apple silicon and
  Intel) on every push; see `docs/BUILDING.md` for the macOS build line.
- `util/ci_tests.sh` runs every end-to-end and C unit test with a time
  limit per test. The ZMODEM test skips its receiver-side CRC check
  when the installed `rz` has no `--errors` option (Homebrew's lrzsz
  0.13).

## Known limits

- A BBS web terminal (fTelnet, a browser telnet page) on an iPad
  decides for itself what a finger drag does. The ANetDRAW website's
  web studio draws properly with a finger or Apple Pencil.
- There is no FreeBSD ARM build yet.

---

# ANetDRAW v0.3.1 — Windows mouse fix and a FreeBSD build (December 2026)

ANetDRAW, the ANSI/ASCII art editor that runs as a BBS door or stand-alone (C / OpenDoors; Linux, FreeBSD, Raspberry Pi and Windows).

## New since v0.3.0

- **FreeBSD build.** A static FreeBSD amd64 build,
  `*_freebsd-x64-static.tar.gz`, made on FreeBSD 15.1. It's the same
  program as the other builds. It was tested on FreeBSD 15.1 amd64 as a
  door, in local mode (`./anetdraw -L` in a terminal) and with the full
  test suite. There is no FreeBSD ARM build yet.
- **Tested on a real Raspberry Pi.** The full test suite now passes on a
  Raspberry Pi 3 Model B running 64-bit Debian 13.

## Fixed

- **Windows: mouse drags keep up.** On Windows each check for waiting
  input cost a whole timer tick (about 15.6 ms), so a fast mouse drag
  fell behind the mouse, dropped parts of the line, and could miss the
  button release, leaving the editor thinking the button was still
  held. Drags are now handled as fast as they arrive and drawn live,
  and an idle door still uses no CPU. (OpenDoors local patch #4, see
  `third_party/OPENDOORS_LOCAL_PATCHES.md`.)

## For people building from source

- The tests run on FreeBSD and on Debian: the idle-CPU check no longer
  needs Linux's `/proc`, the ZMODEM test finds lrzsz's sender as `sz`
  as well as `lsz`, and `test_formats.c`'s build line links `-lm`.
- The upload test follows v0.3.0's Image import question (A or R).

## Known limits

- A BBS web terminal (fTelnet, a browser telnet page) on an iPad
  decides for itself what a finger drag does. The ANetDRAW website's
  web studio draws properly with a finger or Apple Pencil.

---

# ANetDRAW v0.3.0 — drawing-program update (December 2026)

ANetDRAW, the ANSI/ASCII art editor that runs as a BBS door or stand-alone (C / OpenDoors; Linux, Raspberry Pi and Windows).

## New since v0.2.0

- **No more idle timeout in local mode.** `-L` now behaves like any
  desktop drawing program. (OpenDoors' 200-second inactivity timer used
  to end local sessions too.)
- **Callers keep their work.** The door's own idle limit (`--idle N`
  minutes, default 20, `0` = never) warns a minute before it closes.
  If the line drops or the idle limit runs out, the unsaved drawing is
  kept in the artist's folder and offered back on the next visit. A
  copy is also written every two minutes while there are unsaved
  changes.
- **Keyboard selection.** Shift+arrows (and Shift+Home/End/PgUp/PgDn)
  mark a block from any tool; Ctrl+C copies, Ctrl+X cuts, Del erases,
  Esc goes back to the tool you were using. Shift+click stretches a
  marked block. On Linux terminals these keys used to type `1;2C` onto
  the canvas.
- **Keys with modifiers are understood.** Shift/Ctrl/Alt + arrows,
  Home/End, PgUp/PgDn, Delete, the F-keys and Shift+Tab, in the xterm
  and rxvt forms. Unknown escape sequences are ignored instead of being
  typed onto the canvas.
- **Reference image** (a tracing image): Esc R, the toolbox's Ref
  button, or Image import then R loads a PNG,
  JPEG, GIF or BMP behind the canvas. It shows through the empty cells
  as a light or medium shade, or in full color. You can move and resize
  it live (Esc R M), and show or hide it with ^T R. It is only on your
  screen: never saved and never sent to the shared wall. Callers upload
  their image by ZMODEM; the sysop and local mode pick a file.
- **More block commands from Moebius:** `<` / `>` move each row to the
  block's left or right edge, and O crops the canvas to the block.
- **Revert to saved** (Esc V) goes back to the last saved copy.
- The file browser jumps to the first entry starting with a typed
  letter.

## Fixed

- Clicking the right-hand item of a two-item line in the main menu
  (for example "O Open...") ran the left-hand one.

## Known limits

- The Raspberry Pi build hasn't been run on real hardware yet.
- A BBS web terminal (fTelnet, a browser telnet page) on an iPad
  decides for itself what a finger drag does. The ANetDRAW website's
  web studio now draws properly with a finger or Apple Pencil.

---

# ANetDRAW v0.2.0 — second private beta: formats, uploads, wall, docs (September 2026)

ANetDRAW, the ANSI/ASCII art editor that runs as a BBS door or stand-alone (C / OpenDoors; Linux, Raspberry Pi and Windows).

## New since v0.1.0

- Insert/delete lines and columns (^D).
- BBS color-code formats: PCBoard @X, Renegade/Mystic pipe codes,
  Synchronet Ctrl-A (save and open), plus ASCII, BIN, XBin and PNG.
- ZMODEM upload, working behind ANetBBS and Synchronet telnet.
- Image import (PNG/JPEG/GIF/BMP to half-block ANSI).
- Block extras: flips, FG/BG swap, color replace, centering.
- F-key set editor (saved per caller) and TheDraw's 19 outline styles.
- The shared wall: one canvas every node draws on together.
- Windows: double-clicking `anetdraw.exe` opens the editor.
- Full documentation in `docs/`: user guide, stand-alone use, sysop
  setup for Synchronet/Mystic/ANetBBS, building, credits.

## Everything in this build

- Drawing tools: text, F-key glyph sets (editable, saved per caller),
  line, box, ellipse, fill, shade, half-block pixels, Colorize; mirror
  mode; undo/redo.
- Mouse support over the BBS and locally; a docked, collapsible toolbox
  on wide screens; any screen from 80x10 to 400x200.
- Blocks: mouse selection, right-click block menu, copy/cut/move/delete/
  fill, flips, FG/BG swap, color replace, centering, transparent paste.
  Insert/delete lines and columns (^D).
- TheDraw fonts (separate font pack, 3,716 fonts) with TheDraw's 19
  outline styles.
- Formats: ANSI + SAUCE, ASCII, BIN, XBin, PNG, PCBoard @X, pipe codes,
  Synchronet Ctrl-A. TheDraw-style save options (clear screen, display
  speed).
- Image import (PNG/JPEG/GIF/BMP to half-block ANSI).
- ZMODEM download and upload built in. Uploads work behind ANetBBS
  (which drops 0x03 bytes) and Synchronet telnet (which drops LF/NUL
  after CR) by asking the terminal to escape control bytes.
- Shared gallery and a live multi-node shared wall.
- Windows: its own window with the IBM VGA font, zoom (50-600%), full
  screen; double-clicking `anetdraw.exe` opens the editor.

## Known limits

- The Raspberry Pi build hasn't been run on real hardware yet.

---

# ANetDRAW v0.1.0 — first private beta (September 2026)

First test build: drawing tools, mouse, TheDraw fonts, SAUCE save/open with TheDraw-style options, ZMODEM downloads, the gallery, and the Windows local window.
