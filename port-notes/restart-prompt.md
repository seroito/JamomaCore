# Prompt to continue after a reboot

Paste this into a new Claude Code session opened in the suite fork (`<DATA>/DATA/DEV/git/ag.granular.suite-fork`).
Updated 2026-12-10: user test 3 running (5c ok); package of CI run 48432836458 checked.

---

Continue the Jamoma057 port (Jamoma 0.5.7 for 64-bit Max 9, Windows first) for ag.granular.suite.

State: user test 2 is evaluated and fixed (crash in jcom.return, help, media, the suite's package layout:
the suite fork's `scripts/make_package.py` builds `ag.granular.suite`). User test 3 is running: 5c works
(meter orientation, textslider reset); the jcom.send~/receive~ help menu fix came after the test 3 package.
Latest green CI run 48432836458 (`3324e1843`); its package is in `build/ci-package/Jamoma057` and checked.
**Waiting for the rest of my user test 3** (steps in first-test-windows.md History; still open: steps 1-8
and the jcom.ui menu and m/b buttons). Open decision for me (ask, do not decide): optional styles/ and
interfaces/ obj-qlookup.json in the package.

Paths: `<DATA>`, `<WINDOWS>` and `<user>` are placeholders (no private data in the repos); their real values
are in the memory note `local-paths`. Resolve them yourself; never write the real values into a repo. If the
Windows drive (`<WINDOWS>`) is not mounted, ask me to mount it.

1. Read first, in this order: the memory notes `open-checks` (READ FIRST), `local-paths`, `media-by-filename`,
   `lessons-into-checks` and `prepare-for-restart`, then in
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
5. The scratchpad is empty after a reboot; rebuild only when needed: minidump venv (`python3 -m venv <scratch>/venv
   && <scratch>/venv/bin/pip install minidump`), libsndfile headers (step 2), the Max 9 object survey for
   check_patchers (`check_patchers.py survey "<WINDOWS>/Program Files/Cycling '74/Max 9" <scratch>/max9.json`
   and `survey "<WINDOWS>/Users/<user>/Documents/Max 9/Packages" <scratch>/packages.json`; read-only).

Rules as always: Windows only (no macOS builds until I say "build for macos, too"); push only to origin;
every fix its own commit; no private data in commits; media by file name only (Max 9 media); I install and
test in Max myself; answer my messages at once, even mid-task; run long builds in the background; store
tools in port-tools/ and commit them at once; every solved problem becomes a check; on "prepare for restart"
save everything and print this prompt.

My test results follow below (if nothing follows, ask me for them).
