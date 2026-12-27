#!/usr/bin/env bash
# Runs every end-to-end and C unit test that needs nothing but the
# program, lrz and lsz, and reports each one; fails if any failed.
#   util/ci_tests.sh path/to/anetdraw path/to/lrz path/to/lsz
set -uo pipefail
bin=$1 lrz=$2 lsz=$3
failed=()
# Each test gets 10 minutes, so a hang fails that test (and its log
# shows) instead of holding the job. macOS has no timeout(1); perl's
# alarm works on both.
limit() { perl -e 'alarm shift; exec @ARGV or die "exec $ARGV[0]: $!\n"' 600 "$@"; }
run() {   # run NAME COMMAND...
    echo "::group::$1"
    if limit "${@:2}"; then echo "PASS $1"; else echo "FAIL $1 (exit $?)"; failed+=("$1"); fi
    echo "::endgroup::"
}
for t in phase1_session phase2_tools phase3_pickers_undo phase4_files phase8_edit \
         phase8_formats phase8_wall esc_burst screen_size_test select_test \
         mouse_test latency_test v030_session v030_reference; do
    run "$t" python3 "tests/$t.py" "$bin"
done
run fuzz_keys python3 tests/fuzz_keys.py "$bin" 1 2000
run phase6_zmodem python3 tests/phase6_zmodem.py "$bin" "$lrz"
run phase6_gallery python3 tests/phase6_gallery.py "$bin" "$lrz"
run phase8_upload python3 tests/phase8_upload.py "$bin" "$lsz"

# C unit tests, as each file's header comment builds them.
out=$(mktemp -d)
# The TheDraw font pack (committed beside the release archives).
unzip -q ANetDRAW-fonts.zip -d "$out"
run phase5_fonts python3 tests/phase5_fonts.py "$bin" "$out/fonts"
san=(-O1 -g -fsanitize=address,undefined)
cc_run() {   # cc_run NAME ARGS... -- RUN-ARGS...
    local name=$1; shift
    local args=() ; while [ "$1" != -- ]; do args+=("$1"); shift; done; shift
    run "$name" sh -c 'cc "$@"' _ "${san[@]}" -o "$out/$name" "${args[@]}" \
        && run "$name (run)" "$out/$name" "$@"
}
cc_run test_fileio tests/test_fileio.c src/fileio.c src/canvas.c src/formats.c src/font8x16.c -lm --
cc_run test_formats tests/test_formats.c src/formats.c src/fileio.c src/canvas.c src/font8x16.c -lm --
cc_run test_imgimport tests/test_imgimport.c src/imgimport.c src/canvas.c -lm --
cc_run test_tdf tests/test_tdf.c src/tdf.c src/tools.c src/files.c src/canvas.c src/undo.c -- all "$out/fonts"
cc_run test_undo -DAD_UNDO_MAX_CELLS=40 -DAD_UNDO_MAX_ACTIONS=6 tests/test_undo.c src/undo.c src/canvas.c --
cc_run test_wall tests/test_wall.c src/wall.c src/fileio.c src/formats.c src/canvas.c src/files.c src/font8x16.c -lm --
cc_run test_zmodem tests/test_zmodem.c src/zmodem.c -- "$lrz"

if [ ${#failed[@]} -gt 0 ]; then
    echo "Failed: ${failed[*]}"; exit 1
fi
echo "All tests passed"
