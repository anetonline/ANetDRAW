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
