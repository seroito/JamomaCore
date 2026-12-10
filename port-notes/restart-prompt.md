# Prompt to continue after a reboot

Paste this into a new Claude Code session opened in the suite fork (`<DATA>/DATA/DEV/git/ag.granular.suite-fork`).
Updated 2026-12-10 afternoon: test 5 partly evaluated (samples into the suite package); waiting for test 6.

---

Continue the Jamoma057 port (Jamoma 0.5.7 for 64-bit Max 9, Windows first) for ag.granular.suite.

State: user tests 2-5 are evaluated (crash in jcom.return, help, media, the suite's package layout:
the suite fork's `scripts/make_package.py` builds `ag.granular.suite`; FTM needs the VC++ 2010 runtime, now
installed; low-contrast module labels: both package scripts give labels on jcom.ui the background behind
them and black text, `port-tools/check_label_colors.py`; demo samples: Max did not index a samples folder
in the suite's patchers/, so `make_package.py --samples DIR` puts them into the package's media/samples).
The suite demo opens without crash. Latest green CI run 48529653479; its package is in
`build/ci-package/Jamoma057` and checked (installed, current); the suite package with samples is in the
suite fork's `build/package/ag.granular.suite` (built with --samples from my installed samples folder; to
rebuild: the same option with the samples from the Readme's download).
**Waiting for my test 6** (first-test-windows.md History: new suite package installed, old `Jamoma` moved
out, labels, sample loading, /mixpad preset mixing and the "preset 0" / "view/highlight" messages; after
it check with max_file_index.py that media/samples is indexed; the open test 3 steps 2-7, jcom.ui menu,
m/b buttons). Known small to-do: jcom.hub.presets.cpp hub_preset_interpolate prints the wrong preset number
when the second is missing (message only). Open decision for me (ask, do not decide): optional styles/ and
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
   `port-tools/check_patchers.py check`, `check_media_refs.py`, `check_label_colors.py` and `check_dll_deps.py`,
   and give me the steps for the next test (only what changed, plus what I could not test).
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
