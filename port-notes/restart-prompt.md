# Prompt to continue after a reboot

Paste this into a new Claude Code session opened in the suite fork (`<DATA>/DATA/DEV/git/ag.granular.suite-fork`).
The current state is only in the section "State now" below; port-tools/check_restart_prompt.py checks this file.

---

Continue the Jamoma057 port (Jamoma 0.5.7 for 64-bit Max 9, Windows first) for ag.granular.suite.

<!-- STATE NOW: the only place for the current state (user, 2026-12-11). Rewrite it on "prepare for restart" and
"save state"; history goes to first-test-windows.md, never here. At most ~10 lines. -->
State now (2026-12-16):
- PUSHED: JamomaCore to d51c57040, suite to 47d5508, LitterPower to 924257d, TapTools-Max to b59c01f, JamomaMax3 to 4d0361f, oldbus to a70bcbc. NOT PUSHED:
  JamomaCore and suite (ask me); TapTools-Max 229ad50, JamomaMax3 c9b2f3c (I said yes, once TapTools run 49912923998 is finished), JamomaMax3 b1fc10a (ask me).
- DONE, committed: filters, class tests (test-plan.md section 4); cords our scripts add get right-angled bends, hidden ones too (my wish): port-tools/route_cords.py.
- NOW: build_all.sh stopped at basan, test "builtin": 413 leaks, 546 KB, in the newly run class tests (log: build/local/test-audit/leaks-builtin.log). Find the
  owner of each (the test or the class), fix, then build_all.sh again, incl. the package step.
- Small rest of the cords: 13 places where boxes lie on each other, e.g. jmod.edge% help, the hidden loadmess in the jcom.append# help is half under the header.
- TEST 12 = ONE build (my wish), I wait until you say it is ready: ask me for the push, CI green, download, checks (step 3); suite: new package with both options into
  build/package; workbook: CURRENT = the new run, T12-01 to T12-28, check_clean, check_view; tell me the steps. Untested from before: T11-17, 18, 22 to 28.
- OPEN: 13:42 heap crash of test 11 (not proven); `--jcom.wavetable≈` in the jcom.hilbert≈ help; check_argc in other projects; wacom without tablet test.
- QUESTIONS to me: svf above 3500 Hz (test-plan.md)? a jcom.hub in my patcher of TU-02? Test the local Windows randdist? Model of my Intuos? Remove
  spat.matrix's dummyTest, dummyTest2?
<!-- /STATE NOW -->

Paths: `<DATA>`, `<WINDOWS>` and `<user>` are placeholders (no private data in the repos); their real values
are in the memory note `local-paths`. Resolve them yourself; never write the real values into a repo. If the
Windows drive (`<WINDOWS>`) is not mounted, ask me to mount it.

1. Read first, in this order: the memory notes `open-checks` (READ FIRST), `local-paths`, `media-by-filename`,
   `lessons-into-checks` and `prepare-for-restart`, then in
   `<DATA>/DATA/DEV/git/JamomaCore-0.5.7`: `.claude/CLAUDE.md` (lasting facts, rules, tools),
   `port-notes/first-test-windows.md`, the end of `port-notes/research.md` §8, `port-notes/max9-review.md`.
2. Check git state there: `git status`, `git log --oneline origin/jamoma057..jamoma057` and `gh run list -R
   seroito/JamomaCore -L 3`. Unpushed commits: check them for private data, build locally in the permanent
   build folders (step 5): `cmake --build build/local/b -j8 -- -k`, `ctest --test-dir build/local/b`; libsndfile and
   PortMidi come from the system packages libsndfile1-dev and libportmidi-dev, which I installed; if a package is
   missing, tell me which one to install, never install it yourself. Also run every CI step that runs on Linux
   (the "Max 9 code checks": `python3 -I port-tools/run_ci_checks.py`, the format-check build `cmake --build
   build/local/bfmt -j8 -- -k`, no "error:", and `ctest --test-dir build/local/basan`), then push to origin only and cancel older CI runs whose changes the new run contains. Failed CI
   job: read its log (`gh api repos/seroito/JamomaCore/actions/jobs/<id>/logs`) and fix.
3. When CI is green and I have not tested yet: download the package (`gh run download <id> -R
   seroito/JamomaCore -n Jamoma057-windows-x64 -D build/ci-package/Jamoma057`, delete the folder first), run
   `port-tools/check_patchers.py check build/ci-package/Jamoma057 build/local/max9.json build/local/packages.json`,
   `check_media_refs.py --known port-tools/known/media_refs.known build/ci-package/Jamoma057 "<WINDOWS>/Program
   Files/Cycling '74/Max 9/resources"`, `check_label_colors.py`, `check_windows.py`, `check_light_style.py`, `package_layout.py`,
   `check_window_place.py` and `check_dll_deps.py <WINDOWS> "<WINDOWS>/Program Files/Cycling '74/Max 9"
   "<WINDOWS>/Users/<user>/Documents/Max 9/Packages" build/ci-package/Jamoma057` (`<WINDOWS>` = the drive root;
   without all arguments both only print their usage), and on the suite package `scripts/module_docs.py --check`,
   and give me the steps for the next test (only what changed, plus what I could not test).
4. Tests are tracked in the test case workbook `build/local/testcases/test-cases-jamoma057.ods` (`.claude/CLAUDE.md`
   Rules): write each new run's cases there before giving me the steps. After my test: read the workbook (Actual
   result, Status), read Max.log (`<WINDOWS>/Users/<user>/AppData/Roaming/Cycling '74/Max 9/Logs/`, newest) and,
   if Max crashed, the dumps in `AppData/Local/CrashDumps` with `port-tools/read_minidump.py`.
5. Permanent local helpers in `build/local/` (gitignored, survive a reboot; never commit; rebuild a missing one):
   - `b` (normal build), `bfmt` (`-DJAMOMA057_FORMAT_CHECK=ON`), `b208` (`-DJAMOMA057_EXTERNALS=OFF
     -DJAMOMA057_PORTMIDI_ROOT=build/local/portmidi-2.0.8/install`): `cmake -S . -B build/local/<name> -DCMAKE_BUILD_TYPE=Release ...`.
   - `max9.json`, `packages.json`: the survey for check_patchers (`check_patchers.py survey "<WINDOWS>/Program
     Files/Cycling '74/Max 9" build/local/max9.json` and `survey "<WINDOWS>/Users/<user>/Documents/Max 9/Packages"
     build/local/packages.json`; read-only; redo after a Max or package update).
   - `maxstrings.txt`: the strings of the Max 9 program files (`port-tools/max_strings.py "<WINDOWS>/Program
     Files/Cycling '74/Max 9" build/local/maxstrings.txt`), to check whether a Max call still exists.
   - `portmidi-2.0.8/` (src, build, install): PortMidi 2.x with its null backend, no MIDI devices (the CI/Windows
     case; Debian's own PortMidi is 217): `LD_LIBRARY_PATH=build/local/portmidi-2.0.8/install/lib <b208 runner>
     audiograph --create midi.in midi.out`. Source: `git clone --depth 1 --branch v2.0.8
     https://github.com/PortMidi/portmidi.git`, `-DLINUX_DEFINES=PMNULL -DBUILD_SHARED_LIBS=ON`.
   - `mingw/` + `bwin`: local Windows test build with MinGW-w64 (Debian mingw-w64; finds Windows-only compile/link
     errors before CI, not the CI compiler): `port-tools/mingw_deps.sh build/local/mingw` (libxml2 2.15.4, PortMidi
     2.0.8, libsndfile 1.2.2 = CI's vcpkg versions), then `D=$PWD/build/local/mingw/install; cmake -S . -B
     build/local/bwin -DCMAKE_TOOLCHAIN_FILE=port-tools/mingw-w64.cmake -DJAMOMA057_MINGW_DEPS=$D
     -DCMAKE_PREFIX_PATH=$D -DJAMOMA057_PORTMIDI_ROOT=$D -DJAMOMA057_SNDFILE_ROOT=$D -DCMAKE_BUILD_TYPE=Release`,
     `cmake --build build/local/bwin -j8 -- -k > build/local/bwin.log 2>&1` IN THE BACKGROUND. State 2026-12-11:
     complete since 2026-12-11 (107 externals, 0 errors; MinGW-only settings: port-tools/mingw-stubs case aliases,
     LIBXML_STATIC + bcrypt, no .def but --export-all-symbols, % names like Linux).
   - `basan`: AddressSanitizer build of the libraries and unit tests (as the CI step): `cmake -S . -B
     build/local/basan -DCMAKE_BUILD_TYPE=Debug -DJAMOMA057_EXTERNALS=OFF -DCMAKE_C_FLAGS=-fsanitize=address
     -DCMAKE_CXX_FLAGS="-fsanitize=address -fno-omit-frame-pointer -D_GLIBCXX_ASSERTIONS"` plus the three *_LINKER_FLAGS
     =-fsanitize=address; `ctest --test-dir build/local/basan`.
   - `tidy/`: `python3 -I port-tools/tidy_audit.py build/local/b build/local/tidy -j 4` (needs
     -DCMAKE_EXPORT_COMPILE_COMMANDS=ON in build/local/b, set) IN THE BACKGROUND (~714 sources, long); report.txt and
     summary.txt: hints only, read each code path, one fix per commit, nothing working removed. Reviewed
     2026-12-11 (first-test-windows.md History); rerun after larger changes and compare.
   - minidump reader: `python3 -m venv build/local/venv && build/local/venv/bin/pip install minidump` (when needed).

Rules as always: Windows only (no macOS builds until I say "build for macos, too"); push only to origin;
every fix its own commit; no private data in commits; media by file name only (Max 9 media); I install and
test in Max myself; answer my messages at once, even mid-task: every command longer than ~1 minute runs in the background (a foreground command blocks my messages); store
tools in port-tools/ and commit them at once; every solved problem becomes a check; all checks and tests, also the security
check, are used always: `port-tools/run_ci_checks.py` here and `scripts/run_checks.py` in the suite before every push, and
`port-tools/check_injection.py --claude` at the start of a session; on "prepare for restart"
save everything and print this prompt; on "save state" (or when the session gets long) save everything without
printing it.

My test results follow below (if nothing follows, ask me for them).
