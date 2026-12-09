# Prompt to continue after a reboot

Paste this into a new Claude Code session opened in the suite fork (`<DATA>/DATA/DEV/git/ag.granular.suite-fork`).
Updated 2026-12-09 late, after all externals were built.

---

Continue the Jamoma057 port (Jamoma 0.5.7 for 64-bit Max 9, Windows first) for ag.granular.suite.

1. Read first, in this order: the memory note `open-checks` (READ FIRST), then in
   `<DATA>/DATA/DEV/git/JamomaCore-0.5.7`: `.claude/CLAUDE.md` (state, rules, tools),
   `port-notes/max9-review.md` (checks 1-14), the end of `port-notes/research.md` §8 (progress log) and
   `port-notes/first-test-windows.md` (user test steps).
2. Check git state there: `git status`, `git log --oneline origin/jamoma057..jamoma057` (local commits not
   pushed yet?) and `gh run list -R seroito/JamomaCore -L 3`. If commits are unpushed: check them for private
   data and identity, build locally (`cmake --build <tmp>/b -j8 -- -k`, `ctest`), then push to origin only.
3. CI: if a job failed, read its log with `gh api repos/seroito/JamomaCore/actions/jobs/<id>/logs` and fix
   the cause (a runner shutdown signal is infrastructure: `gh run rerun <id> --failed`). The Windows job is
   the first MSVC build of the ~80 newly added externals: fix every compile/link error, then look at new
   MSVC warnings (C4477 formats, C4311/C4312 pointers, C4244/C4838 conversions) as in max9-review.md.
4. When CI is green: download the package (`gh run download <id> -R seroito/JamomaCore -n
   Jamoma057-windows-x64 -D build/ci-package/Jamoma057`), run `python3 -I port-tools/check_patchers.py check
   build/ci-package/Jamoma057 <tmp>/max9.json` (survey the Windows Max 9 install first if the json is gone),
   and give me the test steps of first-test-windows.md (test 2: steps 1-7 incl. 5b-5e).
5. After my test, read Max.log from the Windows drive (`<WINDOWS>/Users/<user>/AppData/Roaming/Cycling
   '74/Max 9/Logs/`), and crash dumps if Max crashed (method in research.md §8).

Done since: libsndfile (vcpkg x64-windows DLLs in support/, licences in licenses/, LGPL) for
jcom.soundfile.player≈/recorder≈; history rewritten once (private path removed, user's OK 2026-12-09).
Open decisions for me (ask, do not decide): optional styles/ and interfaces/ obj-qlookup.json in the package.
Rules as always: Windows only (no macOS builds until I say "build for macos, too"); push only to origin;
every fix its own commit; no private data in commits; I install and test in Max myself; answer my messages
at once, even mid-task; run long builds in the background.
