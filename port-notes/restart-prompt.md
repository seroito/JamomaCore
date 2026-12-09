# Prompt to continue after a reboot

Paste this into a new Claude Code session opened in the suite fork (`<DATA>/DATA/DEV/git/ag.granular.suite-fork`).
Updated 2026-12-09 late night: test 2 evaluated, crash fixed, waiting for decisions and user test 3.

---

Continue the Jamoma057 port (Jamoma 0.5.7 for 64-bit Max 9, Windows first) for ag.granular.suite.

State: user test 2 is evaluated (first-test-windows.md History, research.md §8). The crash opening the
suite's demo (jcom.return freed Max memory with delete[]) and the other findings are fixed and pushed
(`68aca7ca6` and the notes after it). Open decisions for me (ask, do not decide):
- the suite's package layout: its module folders are not on Max's search path (the demo's bpatchers print
  "error loading patcher jmod.ag.granular.*"): a script that assembles a proper package with patchers/,
  or adding the folder to Max's File Preferences;
- where jcom.soundfile.recorder≈'s help writes its file (it had `/bubbles.flac`);
- optional styles/ and interfaces/ obj-qlookup.json in the package.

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
