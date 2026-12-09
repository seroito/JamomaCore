# Prompt to continue after a reboot

Paste this into a new Claude Code session opened in the suite fork (`<DATA>/DATA/DEV/git/ag.granular.suite-fork`).
Updated 2026-12-10: test 2 fixed, CI green, package ready for user test 3.

---

Continue the Jamoma057 port (Jamoma 0.5.7 for 64-bit Max 9, Windows first) for ag.granular.suite.

State: user test 2 is evaluated and fixed (crash in jcom.return, help, media, the suite's package layout:
the suite fork's `scripts/make_package.py` builds `ag.granular.suite`). CI run 48425135694 (`95c71a520`) is
green, its package is in `build/ci-package/Jamoma057` and checked. **Waiting for my user test 3** (steps in
first-test-windows.md History). Open decision for me (ask, do not decide): optional styles/ and
interfaces/ obj-qlookup.json in the package.

1. Read first, in this order: the memory notes `open-checks` (READ FIRST) and `media-by-filename`, then in
   `<DATA>/DATA/DEV/git/JamomaCore-0.5.7`: `.claude/CLAUDE.md` (state, rules, tools),
   `port-notes/first-test-windows.md`, the end of `port-notes/research.md` §8, `port-notes/max9-review.md`.
2. Check git state there: `git status`, `git log --oneline origin/jamoma057..jamoma057` and `gh run list -R
   seroito/JamomaCore -L 3`. Unpushed commits: check them for private data, build locally (`cmake --build
   <tmp>/b -j8 -- -k`, `ctest`; libsndfile headers: `apt-get download libsndfile1-dev`, `dpkg -x` into the
   scratchpad, `-DJAMOMA057_SNDFILE_ROOT=<that>/usr`), then push to origin only. Failed CI job: read its log
   (`gh api repos/seroito/JamomaCore/actions/jobs/<id>/logs`) and fix.
3. When CI is green and I have not tested yet: download the package (`gh run download <id> -R
   seroito/JamomaCore -n Jamoma057-windows-x64 -D build/ci-package/Jamoma057`, delete the folder first), run
   `port-tools/check_patchers.py check` and `port-tools/check_media_refs.py`, and give me the steps for test 3
   (only what changed, plus what I could not test).
4. After my test: read Max.log (`<WINDOWS>/Users/<user>/AppData/Roaming/Cycling '74/Max 9/Logs/`, newest) and,
   if Max crashed, the dumps in `AppData/Local/CrashDumps` with `port-tools/read_minidump.py`.

Rules as always: Windows only (no macOS builds until I say "build for macos, too"); push only to origin;
every fix its own commit; no private data in commits; media by file name only (Max 9 media); I install and
test in Max myself; answer my messages at once, even mid-task; run long builds in the background; store
tools in port-tools/ and commit them at once.
