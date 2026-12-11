# Prompt to continue after a reboot

Paste this into a new Claude Code session opened in the suite fork (`<DATA>/DATA/DEV/git/ag.granular.suite-fork`).
Updated 2026-12-11: test 6 evaluated (windows, light style, refpages and help, jcom.place); old-code audit done
(Max 5 leftovers fixed, dead 32-bit audio code removed after proof); waiting for test 7.

---

Continue the Jamoma057 port (Jamoma 0.5.7 for 64-bit Max 9, Windows first) for ag.granular.suite.

State: user tests 2-5 are evaluated (crash in jcom.return, help, media, the suite's package layout:
the suite fork's `scripts/make_package.py` builds `ag.granular.suite`; FTM needs the VC++ 2010 runtime, now
installed; low-contrast module labels: both package scripts give labels on jcom.ui the background behind
them and black text, `port-tools/check_label_colors.py`; demo samples: Max did not index a samples folder
in the suite's patchers/, so `make_package.py --samples DIR` puts them into the package's media/samples).
Test 6 (2026-12-11): windows off the screen fixed in both packages (`check_windows.py`), the 2014 light
look through a package style (`check_light_style.py`), jcom.hub's "Open Reference Page" fixed, the suite
package has reference pages and help files of its modules (suite `scripts/module_docs.py`). The suite
package with samples is in the suite fork's `build/package/ag.granular.suite` (built with --samples from my
installed samples folder; to rebuild: the same option with the samples from the Readme's download). The
Jamoma057 package to install comes from the latest green CI run (see step 3).
New external `jcom.place` puts windows opened with thispatcher "front" on the parent window's display (both
package scripts, `check_window_place.py`).
Old-code audit (first-test-windows.md History): rule "nothing with a working function is removed; dead code
only after proof"; the 32-bit audio code is gone (proof there), `check_methods.py` keeps it out.
Windows-only link errors (removed names still in jamoma.def): `check_def_exports.py`.
DictionaryLib and MidiLib (PortMidi from vcpkg) are built now: jcom.append# and jcom.midi.*# work (three
MidiLib fixes, among them a crash without a MIDI device under PortMidi 2.x); the two 0.5.7 tutorials are in
patchers/documentation/tutorials;
`class_closure.py` fails CI on any class the built objects create but no built code defines.
**Waiting for my test 7** (first-test-windows.md History). Known small to-do: jcom.hub.presets.cpp
hub_preset_interpolate prints the wrong preset number when the second is missing (message only). Open
decision for me (ask, do not decide): interfaces/ obj-qlookup.json in the package.

Paths: `<DATA>`, `<WINDOWS>` and `<user>` are placeholders (no private data in the repos); their real values
are in the memory note `local-paths`. Resolve them yourself; never write the real values into a repo. If the
Windows drive (`<WINDOWS>`) is not mounted, ask me to mount it.

1. Read first, in this order: the memory notes `open-checks` (READ FIRST), `local-paths`, `media-by-filename`,
   `lessons-into-checks` and `prepare-for-restart`, then in
   `<DATA>/DATA/DEV/git/JamomaCore-0.5.7`: `.claude/CLAUDE.md` (state, rules, tools),
   `port-notes/first-test-windows.md`, the end of `port-notes/research.md` §8, `port-notes/max9-review.md`.
2. Check git state there: `git status`, `git log --oneline origin/jamoma057..jamoma057` and `gh run list -R
   seroito/JamomaCore -L 3`. Unpushed commits: check them for private data, build locally in the permanent
   build folders (step 5): `cmake --build build/local/b -j8 -- -k`, `ctest --test-dir build/local/b`; libsndfile and
   PortMidi come from the system packages libsndfile1-dev and libportmidi-dev, which I installed; if a package is
   missing, tell me which one to install, never install it yourself. Also run every CI step that runs on Linux
   (the "Max 9 code checks": the python checks and the format-check build `cmake --build build/local/bfmt -j8 -- -k`,
   no "error:"), then push to origin only and cancel older CI runs whose changes the new run contains. Failed CI
   job: read its log (`gh api repos/seroito/JamomaCore/actions/jobs/<id>/logs`) and fix.
3. When CI is green and I have not tested yet: download the package (`gh run download <id> -R
   seroito/JamomaCore -n Jamoma057-windows-x64 -D build/ci-package/Jamoma057`, delete the folder first), run
   `port-tools/check_patchers.py check build/ci-package/Jamoma057 build/local/max9.json build/local/packages.json`,
   `check_media_refs.py --known port-tools/known/media_refs.known build/ci-package/Jamoma057 "<WINDOWS>/Program
   Files/Cycling '74/Max 9/resources"`, `check_label_colors.py`, `check_windows.py`, `check_light_style.py`,
   `check_window_place.py` and `check_dll_deps.py <WINDOWS> "<WINDOWS>/Program Files/Cycling '74/Max 9"
   "<WINDOWS>/Users/<user>/Documents/Max 9/Packages" build/ci-package/Jamoma057` (`<WINDOWS>` = the drive root;
   without all arguments both only print their usage), and on the suite package `scripts/module_docs.py --check`,
   and give me the steps for the next test (only what changed, plus what I could not test).
4. After my test: read Max.log (`<WINDOWS>/Users/<user>/AppData/Roaming/Cycling '74/Max 9/Logs/`, newest) and,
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
     -DCMAKE_CXX_FLAGS="-fsanitize=address -fno-omit-frame-pointer"` plus the three *_LINKER_FLAGS
     =-fsanitize=address; `ctest --test-dir build/local/basan`.
   - `tidy/`: `python3 -I port-tools/tidy_audit.py build/local/b build/local/tidy -j 4` (needs
     -DCMAKE_EXPORT_COMPILE_COMMANDS=ON in build/local/b, set) IN THE BACKGROUND (~714 sources, long); report.txt and
     summary.txt: hints only, read each code path, one fix per commit, nothing working removed. Reviewed
     2026-12-11 (first-test-windows.md History); rerun after larger changes and compare.
   - minidump reader: `python3 -m venv build/local/venv && build/local/venv/bin/pip install minidump` (when needed).

Rules as always: Windows only (no macOS builds until I say "build for macos, too"); push only to origin;
every fix its own commit; no private data in commits; media by file name only (Max 9 media); I install and
test in Max myself; answer my messages at once, even mid-task: every command longer than ~1 minute runs in the background (a foreground command blocks my messages); store
tools in port-tools/ and commit them at once; every solved problem becomes a check; on "prepare for restart"
save everything and print this prompt.

My test results follow below (if nothing follows, ask me for them).
