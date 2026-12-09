# Prompt to continue after a reboot

Paste this into a new Claude Code session opened in the suite fork (`<DATA>/DATA/DEV/git/ag.granular.suite-fork`).
Updated 2026-12-09 night: libsndfile added, CI green, package ready for user test 2.

---

Continue the Jamoma057 port (Jamoma 0.5.7 for 64-bit Max 9, Windows first) for ag.granular.suite.

State: all 107 externals and 18 extensions build, incl. jcom.soundfile.player≈/recorder≈ with vcpkg's
libsndfile DLLs in support/ (LGPL, licences in licenses/). CI run 48386625889 (`d6e4f567e`) is green on
Windows and Linux (5/5 tests incl. the soundfile round trip). Its package is unpacked in
`build/ci-package/Jamoma057`. **Waiting for my user test 2** (first-test-windows.md steps 1-7 incl. 5b-5e).

1. Read first, in this order: the memory note `open-checks` (READ FIRST), then in
   `<DATA>/DATA/DEV/git/JamomaCore-0.5.7`: `.claude/CLAUDE.md` (state, rules, tools),
   `port-notes/max9-review.md` (checks 1-14), the end of `port-notes/research.md` §8 (progress log) and
   `port-notes/first-test-windows.md` (user test steps).
2. Check git state there: `git status`, `git log --oneline origin/jamoma057..jamoma057` (local commits not
   pushed yet?) and `gh run list -R seroito/JamomaCore -L 3`. If commits are unpushed: check them for private
   data and identity, build locally (`cmake --build <tmp>/b -j8 -- -k`, `ctest`), then push to origin only.
   If a CI job failed, read its log with `gh api repos/seroito/JamomaCore/actions/jobs/<id>/logs` and fix the
   cause (a runner shutdown signal is infrastructure: `gh run rerun <id> --failed`).
3. If I have not tested yet: remind me of test 2 (first-test-windows.md; install = copy
   `build/ci-package/Jamoma057` into Max 9's Packages folder, replacing the old copy). If the package there is
   older than the latest green run, download it again (`gh run download <id> -R seroito/JamomaCore -n
   Jamoma057-windows-x64 -D build/ci-package/Jamoma057`, delete the folder first) and run
   `python3 -I port-tools/check_patchers.py check build/ci-package/Jamoma057 <tmp>/max9.json` (survey the
   Windows Max 9 install first if the json is gone; expected: no findings in the suite's patchers, 21 unknown
   third-party objects only in Jamoma's own help/demo modules).
4. After my test, read Max.log from the Windows drive (`<WINDOWS>/Users/<user>/AppData/Roaming/Cycling
   '74/Max 9/Logs/`), and crash dumps if Max crashed (method in research.md §8). Fix what fails, each fix its
   own commit.

Done: libsndfile for jcom.soundfile.*; history of `jamoma057` rewritten once with git-filter-repo
(private path removed, my OK 2026-12-09), force-pushed; local backup branch, reflog and filter-repo data
deleted (no trace of the path left locally; old SHAs may linger on GitHub until it cleans up).
Open decisions for me (ask, do not decide): optional styles/ and interfaces/ obj-qlookup.json in the package.
Rules as always: Windows only (no macOS builds until I say "build for macos, too"); push only to origin;
every fix its own commit; no private data in commits; I install and test in Max myself; answer my messages
at once, even mid-task; run long builds in the background.
