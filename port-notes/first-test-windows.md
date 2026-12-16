# First test of Jamoma057 in Max 9 on Windows (plan step 4)

The user tests; Claude gives the steps, reads `Max.log` afterwards (from the Windows drive, see
`<WINDOWS>/Users/<user>/AppData/Roaming/Cycling '74/Max 9/Logs/Max.log`) and never writes into the Max
installation or the `Packages` folder.

## Before

- Visual C++ Redistributable 2015-2022 (x64): already installed (System32 has `msvcp140.dll`,
  `vcruntime140.dll`, `vcruntime140_1.dll`, checked 2026-12-09).
- The installed `Jamoma` package is 0.7.0 (`j.*` objects, `jamoma_core.dll`): no name clash with Jamoma057
  (`jcom.*`, `Jamoma057*.dll`). It can stay.
- The package: CI artifact `Jamoma057-windows-x64` of the latest green run
  (`gh run download <id> -R seroito/JamomaCore -n Jamoma057-windows-x64 -D build/ci-package/Jamoma057`).
  Claude unpacks it to `<DATA>/DATA/DEV/git/JamomaCore-0.5.7/build/ci-package/Jamoma057` (gitignored; on
  Windows `<DATA>\DATA\DEV\git\JamomaCore-0.5.7\build\ci-package\Jamoma057`).

## History

- Test 1 (2026-12-09): Max crashed at launch while restoring suite patchers (Crash Recovery): extensions
  AudioGraphUtilityLib, FilterLib, MathLib were missing (research.md §8). Fixed; DLLs in `support/` were found.
- Test 2 (2026-12-09 evening, CI run 48386625889, `d6e4f567e`): externals load. Found:
  **Max crashed opening the suite's demo** (3 crash dumps, heap corruption 0xC0000374 in jcom.return: a
  sysmem_newptr buffer freed with delete[]; research.md §8); "class jcom.message does not have attr
  priority" at start; jcom.parameter help: twice "Untitled module: preset file not found"; jcom.send~ /
  receive~ help not in help/, silent, empty target menu (no degrade~ module in the help); soundfile player
  help with 2009 Mac paths; the suite's modules not found by the demo's bpatchers ("bpatcher: error loading
  patcher jmod.ag.granular.*": the suite's copy in Packages has the repository layout, whose module folders
  are not on Max's search path). Seen in Max.log: a second Jamoma package (0.7.0, folder `Jamoma`) is
  installed; Max runs under Prism (x64 emulation on Windows on ARM). Fixed, see research.md §8.
- Test 3 (open): package of CI run 48425135694 (`95c71a520`; checks clean: no missing files, no media paths,
  structure ok; the 10 unknown objects are in Jamoma help/demo modules only, not in the suite). Steps:
  1. In `Documents/Max 9/Packages`: replace `Jamoma057` by `build/ci-package/Jamoma057`; replace the folder
     `ag.granular.suite-fork` by the suite package (suite fork: `python3 -I scripts/make_package.py` ->
     `build/package/ag.granular.suite`; only one copy of the suite); move the old `Jamoma` (0.7.0) out.
  2. Start Max: no "class jcom.message does not have attr priority".
  3. `jcom.parameter` help: no "Untitled module: preset file not found".
  4. `jcom.send~` help (now in help/): turn on audio; saw~/tri~ go through the degrade~ module and come out
     of jcom.receive~ (meters move, sound); the button fills the menu with /degrade~.
  5. `jcom.soundfile.player≈` help: drumLoop.aif, jongly.aif, anton.aif, senita-8ch.wav (8 channels) play;
     then a file of your own with umlauts in its folder name (opendialog). `jcom.resample≈` help plays
     jongly.aif at once.
  6. `jcom.soundfile.recorder≈` help: record, stop; the file appears in C:/Users/Public; the save button
     records elsewhere; play the file with the player.
  7. A module with the pictslider pictures (e.g. jmod.samplePlayer~): background and knob pictures show.
  8. The suite's demo (`ag.granular.suite.demo.all`, package homepatcher): no crash, no "error loading
     patcher"; then play with it.
  5c (user, 2026-12-10): jcom.meter~ orientation works, jcom.textslider reset (Ctrl+double-click) works.
  Not tested so far: the jcom.ui menu (left of a module's title bar) and its m/b buttons.
  send~/receive~ help, "prepend target" menu (user question, 2026-12-10): empty in test 2 because no module
  was open (fixed for test 3 by the /degrade~ module in the help). Found then: the umenu's left outlet (item
  number) went into "prepend target", so a choice sent "target 0"; now the middle outlet (3fdfa8bfc), and
  check_patcher_structure.py flags it (3324e1843). Not in the test 3 package: needs the next CI package.
  Next CI package: run 48432836458 (`3324e1843`), green, checked (same results as above; differs from the
  test 3 package only in these two help files and the rebuilt binaries), in build/ci-package/Jamoma057. The
  user may continue test 3 with either; with the new one, step 4 also: choosing /degrade~ in the menu works.
  Step 8 (user, 2026-12-10, console + Max.log): the suite demo opens, **no crash**, no "error loading patcher",
  no "attr priority" error. Jamoma's own info "@type array is deprecated, set to decimalArray" (harmless).
  **FTM failed:** "Error 126 loading external" ftm.mess, gbr.wind=, gbr.timer~, gbr.fire~, gbr.copy,
  gbr.resample, gbr.ola~, then thousands of "ftm.mess: no such object". Cause: FTM's support/pthreadVC2.dll
  needs MSVCR100.dll (Visual C++ 2010 runtime), not installed on the user's Windows; 68 of FTM's 88
  externals import pthreadVC2.dll. Found with the new `port-tools/check_dll_deps.py` (Jamoma057, randdist,
  freeverb~: nothing missing). Fix: the user installs Microsoft's "Visual C++ 2010 SP1 Redistributable x64"
  (vcredist_x64.exe 10.0.40219.325, downloaded by the user into `win/` here, excluded locally by .git/info/exclude).
  Also: FTM warns "incomplete FTM scope information" for jmod.ag.granular.control.maxpat and
  multislider_bpatcher_float.maxpat ("please open and save"); probably a result of the ftm.mess boxes that
  did not load (the files have ftm_scope entries); recheck after the runtime, do not re-save the originals.
  freeverb~ is found twice (max-thirdParty_externals, ppooll): harmless. The old `Jamoma` 0.7.0 package is
  still in Packages: the user moves it out.
  Test 4 (next): install the runtime, move `Jamoma` out, open the demo again: no error 126, no "ftm.mess: no
  such object"; FTM scope warning still there?; then play with the demo; the remaining test 3 steps 2-7 and
  the jcom.ui menu, m/b buttons.
  Test 4 (user, 2026-12-10, console + Max.log): runtime installed: FTM loads (no error 126, no "ftm.mess: no
  such object", the FTM scope warning is gone; check_dll_deps.py: nothing missing). The old `Jamoma` 0.7.0
  was still loaded ("Jamoma 0.7.0 ... loaded"; folder `Jamoma` in Packages). New: "jcom.hub: can't find
  preset 0" once at load: the suite's /mixpad builds `preset/mix` from its FTM matrix, probably still 0 at
  load; harmless if mixing works (ask). Side finding: jcom.hub.presets.cpp hub_preset_interpolate prints the
  first preset's number when the second is missing (argv instead of argv+1 in the 2nd snprintf; message only;
  fix later). "cannot open audio file chain_chucks..." = demo samples not downloaded (not a port problem).
  "@type array is deprecated, set to decimalArray": Jamoma 0.5.7's own info about 5 objects in the suite's
  /mixpad, harmless (jcom.return: type is documentation only; the others carry numbers); user: leave it.
  **Low-contrast labels** (user's screenshot, in `win/`, not committed): module labels had no colour of
  their own; Max 5 drew them black, Max 9's dark theme draws them light grey on jcom.ui's light grey. Fixed
  in the package copies only (sources and suite originals unchanged): each label on jcom.ui gets the
  background behind it (jcom.ui's bgcolor, else the patcher's, else 0.933) and, if none, black text (white
  on dark) - readable in the module and in the dark editing view (user's choice). Jamoma057: 393 labels in
  104 files (`43522f332`, `1c4744ad3`, CI `4dd3a3f12`, background `d6b8f7950`); suite: 25 in 4 files
  (suite `scripts/make_package.py`). Check: `port-tools/check_label_colors.py` (CI on the built package).
  Package: CI run 48529653479, green, checked (labels 0 to fix, structure, media, 10 known unknowns, DLLs
  0 missing), in build/ci-package/Jamoma057.
  Test 5 (next): move `Jamoma` out; replace Jamoma057 and ag.granular.suite; start Max (no "Jamoma 0.7.0");
  demo: labels readable in /mixpad and /multioutput; a module patcher unlocked: labels as light boxes; drag
  the /mixpad dot: preset mixing works? "can't find preset 0" only once?; then test 3 steps 2-7, jcom.ui
  menu, m/b buttons; play with the demo (needs the downloaded samples).
  Test 5 (user, 2026-12-10, partly): (1) /mixpad labels still light grey: the installed ag.granular.suite
  was the older build (its 4 differing files = the 4 colour-fixed ones; installed Jamoma057 = current).
  (2) Samples "cannot open audio file": the user had put them in `patchers/samples_for_ag.granular.suite.demo.all`
  of the installed suite package; all 119 names of example_sample_collection.txt were there (since before Max
  started), but Max's file database (port-tools/max_file_index.py) had every suite folder except that one,
  so FTM's `fmat import` (bare names, resolved via the search path; env.spike.*.wav in engine~ works) found
  nothing; reason not found. The demo's message box is right (upstream Readme: samples "in Max/MSP search
  path"). Fix: suite `scripts/make_package.py --samples DIR` copies them into the package's `media/samples`
  and checks every collection name (119 found). (3) "undefined function 'cols'": follow-up of the failed
  import. Also in Max.log: 429 x "can't find match for parameter view/highlight of preset 0 in preset 1/2/3"
  (same /mixpad preset-0 matter as "can't find preset 0"; investigate after the user's mixing result).
  Old `Jamoma` 0.7.0 was still loaded: no file-name, `jcom.*` or mapping conflict with Jamoma057 (checked);
  moving it out is only a test precaution, a test with both comes later.
  Test 6 (next): with Max closed, delete the installed ag.granular.suite (with the user's samples folder),
  copy in the suite fork's `build/package/ag.granular.suite` (74 MB, media/samples), move `Jamoma` out,
  keep Jamoma057; demo: labels, sample loading (message box), /mixpad mixing, the preset messages; after
  the test, check with max_file_index.py that media/samples is indexed; open test 3 steps 2-7, jcom.ui
  menu, m/b buttons.
- **2026-12-11, test 6** (new suite package with media/samples, old `Jamoma` moved out): (1) the window
  opened with "+" in /control and /modulate sat with its title bar above the screen and could not be moved:
  Mac window rects at top 44 plus saved thispatcher window states (`window size 9 44 1392 783`,
  `savewindow 1`) replayed at load. Fix in both package scripts: rects to top >= 100 / left >= 0, saved
  states removed (`port-tools/check_windows.py`; 1155 windows / 20 states in Jamoma057, 271 / 30 in the
  suite). (2) Number boxes, toggles, menus without own colours drawn deep black by Max 9's dark theme in the
  light panels: user's choice A, the 2014 light look via a package style (`styles/<package>.maxstyle`, class
  sections number/flonum/toggle/button/umenu/textedit, every patcher copy gets it; textbuttons without
  bgcolor get explicit colours; `port-tools/check_light_style.py`). (3) HTML pages but no reference pages or
  help: the suite's `scripts/module_docs.py` writes docs/refpages/ag.granular.suite/<module>.maxref.xml (8,
  from Jamoma's own HTML autodoc plus the patcher) and help patchers for the 7 modules without one; jcom.hub
  `/module/reference` (jcom.ui menu "Open Reference Page") sent Max 5's `max html_ref`, now
  classname_openrefpage. (4) Same-display opening of windows (user's question): LitterPower solved it with
  lp.mrsnorris (its item 32; user confirmed 2026-12-11 that it works with several monitors). Done on the
  user's go: new external `jcom.place` (Jamoma057's own, Max SDK only, written anew) moves the window of
  the patcher it sits in to its parent window's display; both package scripts put a hidden one left of
  every thispatcher that gets "front" (the "+" path: jcom.ui -> /view/panel -> jcom.oscroute -> t front ->
  thispatcher; 45 in Jamoma057, 8 in the suite; `port-tools/check_window_place.py`). Not covered: windows
  Max opens itself (Help menu, Alt-click); a panel moved by hand to another display jumps back on the
  next "+".
  Old-code audit (2026-12-11, user's request; every call checked against the strings of the Max 9 binaries,
  not only the docs): Max 5 leftovers fixed (jcom.in "View internals" and jcom.hub's preset window now open
  on the module window's display, module windows of subpatcher modules stay resizable, an unused
  canvastoscreen call and the Max 5/6 version flags removed); kept because Max 9 still has them:
  db.object_addinternal (jcom.send/receive in the object list), `; max launch_browser`. Rule (user): nothing
  with a working function is removed; dead code only after proof. The 32-bit audio code ("dsp" methods,
  dsp_add/dsp_addv perform routines) of 13 sources (balance~ filter~ gain~ op~ ramp~ vimic~ xfade~ zerox~
  in~ meter~ out~ pack≈ and TTClassWrapperMax for ~26 wrapped externals) was removed on the user's go after
  this proof: every function had exactly 3 references (prototype, definition, its registration/dsp_add), no
  patcher sends "dsp", each dsp64 sets up all its state itself, and each source built before and after
  compiles to the same code for every remaining function (perform64 and dsp64 included; only the class
  registers one method less). The 32-bit perform routines skipped processing when muted (z_disabled); the
  0.5.7 authors left that out of the 64-bit ones on purpose (jcom.gain~: "Max6 takes care of the muting
  now"), so the 64-bit behaviour is unchanged; test 7 checks muting. jcom.in~ registered "dsp" A_GIMME for a
  function taking signals (a "dsp" message would have crashed). `check_methods.py` now fails on any "dsp"
  method or dsp_add/dsp_addv.
  The removal of the Max 5/6 flags broke only the Windows build: jamoma.def still exported `max5` (MSVC
  LNK2001; Linux builds ignore .def files). Fixed, and `check_def_exports.py` (in CI) checks every exported
  name. Lesson: wait for the newest run's Windows job before calling a change done; an older run can be cancelled once a newer run contains all its changes.
  Completeness check (user's question "have we ported everything?", 2026-12-11): every 0.5.7 Max object has a
  binary except the Mac-only jcom.audiounit≈ and jcom.plug.*; all modules, abstractions and help are in the
  package. Gap found: DictionaryLib and MidiLib were never built, so jcom.append# and jcom.midi.in#/out#/
  filter#/format# had no classes (class_closure.py missed it: the Graph objects pass the class name as a
  value; it now sees that and fails CI). Built on the user's go: MidiLib with PortMidi (Windows: vcpkg,
  static; licence in licenses/portmidi.txt). Two 0.5.7 MidiLib bugs fixed on the way: midi.in started its
  polling thread for a device that did not open and then logged an error every millisecond; midi.out
  opened the default INPUT as output (never worked). Tested on Linux with a MIDI keyboard attached and with
  no MIDI device at all. Third fix (CI crash): PortMidi 2.x (Ubuntu 2.0.8, vcpkg on Windows) no longer checks
  the device id in Pm_OpenInput/Output, so "default" without a MIDI device (-1) crashed when midi.in was
  created; the id is checked now (tested with 2.0.8 built with its null backend). The two tutorials of Modular/Resources/Tutorials are in the package now
  (patchers/documentation/tutorials, user's request). Not ported: ChaosLib (an empty placeholder in 0.5.7),
  FutureDev prototypes and deprecated patchers.
  Summary of tests 2-6 (moved from the restart prompt, 2026-12-11): User tests 2-5 are evaluated (crash in jcom.return, help, media, the suite's package layout:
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
  Test 7 (next): install both new packages (Jamoma057 from the CI run, suite from build/package with
  --samples); "+" windows in /control and /modulate (position, movable; with the demo window on a second
  monitor the panel must open on that monitor; also engine~ and mixpad panels, a Jamoma module's panel); the light look of number boxes,
  toggles, menus, buttons (in the suite modules and Jamoma's own modules; patching and presentation
  view); jcom.ui menu "Open Reference Page" and "Open Help Patch" on a suite module; the new help files
  (HTML button, video buttons, demo buttons); still open from test 6: sample loading, /mixpad mixing and
  the "preset 0" / "view/highlight" messages, max_file_index.py on media/samples, test 3 steps 2-7, m/b
  buttons. jcom.ramp~ (user: very important): its help file (ramp to a value over a time, both modes
  sample_accurate/vector_accurate, stop), and in a patch `jcom.ramp~` -> `mute~`-muted subpatcher or
  pcontrol "enable 0" and back: muted it must not glitch or crash, unmuted it ramps again; audio through a
  suite module (jcom.in~ -> jcom.out~, meters move), jcom.xfade~/jcom.filter~/jcom.gain~ help files.
  MIDI and dictionary objects (new, untested in Max): help files of jcom.midi.in#, jcom.midi.format#,
  jcom.iter# and jcom.append#; with a MIDI keyboard: jcom.midi.in# lists it (getAvailableDeviceNames) and
  shows notes; jcom.midi.out# to "Microsoft GS Wavetable Synth" plays notes; without a device one Console
  line "cannot open MIDI input default" and nothing else.
  CI vcpkg cache (2026-12-11): it never saved (actions/cache refuses paths with "..") and its key lacked the image
  version (env.X sees only workflow variables); fixed, cache saved by run 48696566460; `check_workflow.py` in CI.
  Local helpers added: MinGW-w64 Windows test build (`port-tools/mingw-w64.cmake`, `mingw_deps.sh`) and the
  clang-tidy audit (`port-tools/tidy_audit.py`); state and open points in restart-prompt.md step 5.
  clang-tidy review (2026-12-11, build/local/tidy/report.txt, 131 findings): 13 real bugs fixed one commit each:
  jcom.hub presets (garbage "last recalled" pointer read by Store Current Preset / preset/write / preset window,
  preset/copy freed shared items twice, critical region left locked on a read error, value_list bounds and
  optional XML attributes, mix sum, messages name the module and the right preset), TTAddressItem::remove (use
  after free, proven with AddressSanitizer, unit test), TTNode::getAddress leak, TTAudioObject/TTValue undefined
  behaviour, soundfile duration (whole seconds), oscpack leak, Butterfly2D 1/24 (user's decision). About 20 false
  positives checked; left on purpose: ignored err values, jcom.hub.cpp:1567 duplicate condition, MicArray default
  argument (clang only, macOS), object_attr_getvalueof memory never freed (64 calls, SDK says nothing).
  New CI steps: unit tests with AddressSanitizer, check_cli.py, make_qlookup.py --check. Package: interfaces/
  jamoma057-obj-qlookup.json (user's decision; categories Jamoma057 + library). make_package.py rebuilds only a
  folder whose package-info.json says Jamoma057 (CMake writes it first). MinGW test build complete (107 externals).
  A unit test landed in the wrong commit (`git commit -a`); the unpushed commits were rewritten on the user's OK
  (trees identical). The local private-data hooks failed open in a git worktree (`--git-dir`); fixed outside the
  repository (`--git-common-dir`, refuse when the pattern file is missing).
  CI run 48767919376 failed on Linux only (dsp unit test abort): TTAudioObjectArray::setSize (behind jcom.array≈)
  sized its instance vector sizeof(TTPtr) = 8 instead of the channel count (0.5.7 bug): more than 8 channels were
  indexed past the vector's end (inside its capacity, so AddressSanitizer saw nothing), fewer got 8 instances.
  CI's GCC 15 checks std::vector bounds in debug builds by default, the local GCC 14 does not; the CI ASan step
  and build/local/basan now set -D_GLIBCXX_ASSERTIONS. Fixed with a unit test (fails on the old code). Test 7:
  jcom.array≈ (help patcher) with its default and with more than 8 channels.
  Tests ported from Jamoma 1.0 (port-notes/test-plan.md item 1; port-tools/foundation_tests.cpp, ctest group
  "ported", 27 assertions on TTDictionary, TTList, TTObject, TTAddress) found two 0.5.7 bugs, fixed on the user's
  OK: TTDictionary::getKeys crashed (keys stored as symbol ids, read back as pointers; upstream ece4e95f6 did the
  same fix; jcom.iter# calls it) and TTString's range constructor kept the NULL of a 1-character range (loop
  i>0), so "a" from an address became a second symbol "a" (not fixed upstream). Test 7: jcom.iter# (help patcher).
  Test 7 additions: presets in a module (store, Store Current Preset from the jcom.ui menu right after opening,
  preset/copy, preset/write, preset window, interpolation, /mixpad mixing; "can't find preset" now names the
  module), object box autocomplete shows jcom.* and jmod.ag.* with descriptions and categories.
  Tutorials (new in the package): patchers/documentation/tutorials/qmetroTutorial (jmod.qmetroTutorial,
  testingTheModule, the HTML page) and MetaModules (the "example - ..." patchers): open, no dashed boxes.
  Test 7 results (user, 2026-12-11; package CI 48773729647): passed: audio through a suite module, the meters,
  jcom.xfade~/filter~/gain~ help (6), autocomplete (9); presets later (4). Found, analysed 2026-12-11:
  - "+" windows open on the other monitor the first time, right the second: jcom.place runs before Max has made the
    new window's view (jamoma057_window_place returns without a view). Fix: defer and retry until the view exists.
  - Controls pitch black: the user's Max 9 follows the Ableton Live theme (followlivetheme 1), whose control
    background (0.08) is darker than any Max theme (default 0.26, dark-over-medium 0.37); new object boxes and help
    frames come from the theme too. Our style names are right: the Max 9 toggle refpage maps checkedcolor to the
    style slot "color" and uncheckedcolor to "elementcolor" (an earlier claim that they were Max 6 names was wrong;
    test patcher: port-tools/make_style_test.py, theme vs style vs box colours). Light grey text on light grey in the control
    panel-algorithm presentation and engine~: a contrast check of all GUI elements is proposed.
  - Reference pages: 282 "See the help file." placeholders in 42 Jamoma057 pages; inlets/outlets in 17/118 pages
    (Max 9: 454/473), no examples (Max 9: 472/473).
  - jcom.ramp~ does not ramp: TTRamp's "vector" mode (default) writes only the first sample of each vector, the
    other samples stay 0 (shown with the Linux build); "sample" mode works. 0.5.7 code.
  - jcom.array≈ help: gain's default linearGain is 0 (silence until set); the graph grows the array's channels
    while processing (adaptMaxNumChannels) and setSize then replaces all instances with defaults, so earlier
    "set" values are lost (0.5.7 design, TODO in the code). The class's set message works on Linux.
  - jcom.midi.in#: its help sends to jcom.log#, which never existed in 0.5.7 (graph.connect <nogood_object>); a
    print at a Graph (#) outlet gets nothing; the help's subpatcher (jcom.iter# -> print RAW) is the way to see notes.
  - "can't find preset 0" at opening: the mixpad mixes from its preset matrix before it is filled (2014 behaviour).
  - mixpad "+" (pad window) looks different and does not work: package changes since test 6 are the style and a
    hidden jcom.place in "p pad"; cause not found yet (needs the user's description).
  - Max crashed when quitting, in Max's own sfrecord~ (Jamoma's jalg.sur.output~), no Jamoma code on the stack.
  - "p: doesn't understand enable": "enable" goes to a pcontrol, not to a p.
  Test 7 fixes (2026-12-11/12, user's order 1-6): jcom.place waits for the window; TTRamp vector mode; package
  style embedded in every patcher as Max 9 saves it (survey: 1050 of 1073 patchers naming a style carry it) and
  check_contrast.py (WCAG 4.5:1 in five Max 9 themes incl. the user's follow-live); jcom.midi.in# help through
  jcom.iter# (jcom.log# never existed; check_patchers.py own); TTAudioObjectArray keeps instances on resize (+ no
  read past the instances); refpages with inlets/outlets/examples. Found by the local MinGW build: TTInt32 is long
  on Windows, TTValue has no long constructor (unit test code, MSVC accepted it).
  Mixpad (2026-12-12): the 2011 videos (user's folder, see the suite's CLAUDE.md; frames with ffmpeg) show the
  working pad: default 2x2 zones, black lines from the dot to its zone's corners while dragging, /control follows.
  In test 7: COLUMNS 28, ROWS ?9 (user did not set them; every preset file and the demo's cue list say 2x2, nothing
  else feeds the mixpad), so zones of 9 px: the corner lines vanish under the dot. Cause of 28 not found yet: user
  test asked (values right after opening, after "preset mixing demo", help patch alone). Package bug found on the
  way: labels with color_labels' opaque background covered overlapping number boxes ("column:", "ROWS:"): fixed,
  overlapping labels get text colour only (check_label_colors.py reports it). The contrast fix still gives 10
  overlapping comments a background (theme-dependent place: sur.speaker.delay~ "Bypass on" letters, ...): open.
  User: keep Max 9's toolbars in the pad window.
  Test case workbook (2026-12-12, user's request): the user tests are tracked from test 8 on in
  build/local/testcases/test-cases-jamoma057.ods (gitignored; rules in .claude/CLAUDE.md): 24 cases for test 8,
  37 backlog cases (everything still untested or open from tests 3-7). Lesson: CSV exports lose colours and layout;
  render with soffice to PDF and pdftoppm to see a document as the user does.
  Test 8 results (user, 2026-12-13, workbook): passed: style test patcher, /engine~ texts, first "+" panel on the
  demo's monitor, mixpad labels, mouse wheel (no change: the 28 columns stay unexplained), jcom.array≈ signal and
  levels. Failed: jcom.ramp~ (no ramp in either mode). Readability: light grey controls with too little contrast,
  subpatcher object text too light, orange/grey object text (jcom.oscroute in the demo), "List Generators", mixed
  font sizes, overlapping boxes, Jamoma help backgrounds too dark for black text (user: design guidelines first).
  - jcom.ramp~: "list" was A_FLOAT, A_FLOAT; in Max 9 on Windows the list did nothing (values arrived as 0, by
    every symptom; not provable without Max). Now A_GIMME; check_methods.py flags >1 typed float (self-test).
    Found reading the code: TTRamp advanced once per channel (2 channels = twice as fast, channels unequal; unit
    test) and only outlet 1 was filled. Upstream history checked: their #185 (output before advancing) is NOT
    taken: extensions.known records the decision to keep the original sound. jcom.out~ creates ramps but never
    processes them. Mixing a commit by `git add` of the `*~` folder happened again (fixed with the user's OK by a
    local split; always `git add -f` there).
  - Preset messages: "of preset 0 in preset N" = positions in the mix list (0.5.7 wording); only preset 1 of
    jmod.ag.granular.control has view/highlight (author's data), reported at every mouse move. Now named and once
    per preset set (jcom.hub), check_preset_items.py lists such gaps (suite 24, Jamoma 151). "can't find preset 0"
    once per demo opening = 2014 behaviour (left). Mixpad help: load its presets first (help step 1).
  - User question: why the same ramp on both jcom.ramp~ outlets? Nothing documents it: the argument sets the
    channels (default 2), TTRamp fills every channel with its one ramp, the 0.5.7 wrapper (also 32-bit) filled
    outlet 1 only; no patcher uses outlet 2. User: keep, document. Its refpage was wrong ("%ld", inlet 2 among the
    outlets): make_refpages.py split assist texts at the first "else"; now evaluates the if chain per port, and
    --check fails on a "%" placeholder (39 in the test 8 package).
  - Fix 3 (readability, user's notes from test 8): design survey with the new port-tools/patcher_design.py (user:
    a tool for other workspaces too, checked deeply). First draft wrong twice, both plausible: object box "color"
    is the outline (jbox refpage), not the text; a later box in the file is drawn further BACK (Max 9 help files:
    582 of 582 panels after their text). check_contrast.py had that order backwards and missed 10 suite and 22
    Jamoma057 presentation texts (fixed, counter-test). Overlaps measured with the real Windows font widths
    (rectangles alone: 880 false alarms in Jamoma help). Found: suite 1265 hard-to-read texts in patching views
    (subpatchers saved white/light, theme text on light panels), 46 overlaps, up to 10 font sizes per file;
    Jamoma057 616 / 585. Results in build/local/design/.
  - Fonts (user: port them): Max 9 maps only generic names (resources/init/max-fontmappings.txt); 200 boxes + 7
    patcher defaults in Helvetica (Neue), Geneva, Lucida Grande (help examples, 5 presentation text fields; the
    jcom.maxhelpui header's are hidden) -> Arial / Verdana / Tahoma where Verdana would not fit
    (port-tools/check_fonts.py, make_package.py, CI). Pushed 2026-12-13, CI 49115794343.
  - CI hole: the Windows step "Assemble package" ran in PowerShell (no shell given), which only judges the last
    command: make_qlookup.py --check failed there unseen (stale object browser file after the refpage fixes). Now
    shell: bash; check_workflow.py rule PWSH-EXIT (self-test, finds the 3 old steps). Also: rebuilding the suite
    package without --samples drops media/samples (rebuild with --samples build/local/samples).
  - Test 9 (user, 2026-12-13, partly done): T9-02/03 passed (jcom.ramp~ ramps in both modes). Calibration screenshots
    (Max 9, theme dark-lazurite: measured background #28333e, object fill #17242e = theme bgcolor, NOT bgfillcolor):
    C1 syntax colours; C2 "color" = outline; C3 "textcolor" does not win over syntax colouring, and the box became
    white; C4/C5 light "bgcolor": light fill, text stays in syntax colours (arguments vanish), also with black
    "textcolor"; C6 theme text; C7 black comment unreadable on the dark background; C8 message with light bgcolor:
    black text; C9 a Max 5/6 "bgcolor" IS painted (white window, theme comment hardly readable); C11 later in the
    file = further back, confirmed; C12 the Mac-only fonts are drawn like Verdana on Windows, Arial is narrower.
    The calibration patcher itself had a cord into "p legacy_bg", which has no inlet ("patchcord inlet out of range").
  - jcom.ramp~ help unreadable (user's screenshot): comments carry the authors' textcolor 0.0039 (black on Max 5's
    light patcher) on the theme's dark background; jcom.ramp~ and line~ are filled #dedede = 0.87, the grey of our
    package style Jamoma057, under orange syntax text. The style has no newobj section: cause of the fill not proven
    yet. Compared: of the styles Max saved in the user's reference files nearly all have a "default" section, but
    class-only ones (e.g. number + umenu) exist too.
    Max's user guide ("Styles"): a style made from a single object applies its colours to all objects, one made from
    several objects only to their classes; ours says "multi" 0. Likely the cause, but saved class-only styles come
    with 0 (34) and 1 (31), so a test in Max must decide. A style can set the syntax colours (syntax_objectcolor ...
    in "default", 220 saved styles): the only way found to give object boxes dark text (C3/C5: textcolor does not).
  - Test 9, second part (user, 2026-12-13): look B readable. Found and fixed (package copies, jcom.place): "bad number" = the
    help patcher jmod.attr_params sent `:/ramp/function/parameter powerValue`, 0.5.7 wants `:/ramp/function:/powerValue`
    (`fix_help.py`); a window saved at left 0 hangs over onto the display to the left, as "rect" is the page and Max draws
    its left tool bar outside (`check_windows.py`, LEFT 60); tabs without a tabcolor are dark (0.39) in spite of the
    style; a cord between hidden boxes needs "hidden" itself; a comment is drawn with as many lines as linecount says.

  - Test 10 (user, 2026-12-13; CI 49139176649): passed T10-01 (windows), T10-05 (videos), T9-05/09/10, BL-01; T10-06/07 not
    run. Findings, nothing fixed yet:
    1. CRASH in Max's own sfplay~ (minidump: read past its buffer, sfplay~+0x9546). Step per sample on the stack 7270933.3
       = transposition 275.0 semitones for a 44.1 kHz file at 48 kHz: jmod.input~ soundfile/transpose has range -12..12
       but clipmode none, and sfplay~ wraps its read position only once. Fix: limit the speed in jmod.input~.
    2. Silent /degrade~: muted. Its default preset (2012, unchanged) has audio/mute 1 and audio/gain 0, like 14 other audio
       modules and the templates: a deliberate quiet start, not a port fault. Not proven: the red frozen /input~ meter after
       the restart (transpose was 1. there, so sfplay~ probably ran on a broken position again).
    3. Help windows too small: the Max 5 key "defrect" wins over "rect" in Max 9 (screenshots: page 1162 and 378 wide =
       defrect). 550 of 685 patchers have it, in 259 the size differs, so help_design's larger windows had no effect.
    4. jcom.ramp~ "stop": the object sends "stop", TTRamp registers "Stop" (names are case-sensitive); same pattern in
       TTZerocross ("Clear"). An original fault. The user's own "stop" box in the installed help is wired correctly.
    5. jcom.parameter help -> "No message or parameter named my_menu (in jcom.hub module)": both help files use the global
       "r incoming"; with the jcom.hub help open its hub gets the messages too. Needs a name per help file.
    6. simpleRecorder~: only channel 1 is cabled, since the first version in git.
    7. jcom.hub help: the message box of my_message is wider than the jcom.ui frame.
    8. Live demo: the two grey livebuffer displays get data only with Display = "external" (the test step said
       "internal"); their ftm.editor is 123 x 101 in the original, the bpatchers are 628 and 927 wide.
    9. jcom.array≈ help: checked with the help's network rebuilt on the Linux library (noise, gain array, info, filter
       array, two ends): at gain 0 (default) all eight are silent; with linearGain 0.5 all carry signal and type and
       frequency work, for all and for one instance. Only the help needs a start value. T8-17: Failed without a remark.
    10. Found on the way (4.): jcom.zerox~ "clear" and its default size, jcom.xfade~ "mode" never reached the library;
       13 groups of help files share a send/receive name; 375 help number boxes show 0 although the object has a value.
    Fix plan for test 10 (user's go, 2026-12-13; package copies, each with a check and its own commit).
    DONE:
    - jmod.input~ transpose limited to -64..64 semitones, clipmode both, number box and html page (`fix_modules.py`)
    - "defrect" = "rect" (help_design, check_windows, suite make_package)
    - jcom.ui draws whole units of 150 x 35 only: help_design gives it that size, so my_message stays inside the frame
    - `fix_help.py`: own send/receive names (13 shared groups); simpleRecorder~ right channel; "stop" in the jcom.ramp~
      help, cords clear of 0.7; a check that the modules in a help know every "/name $1" it sends. That found controls
      without effect, each proven with all versions of module and help since 2005: chromakey% (names changed
      2009-09-03), edge% (/thresh; no receive at all), motion2% (/edge/threshold, /edge/algorithm; wrong since 2008),
      fluoride% (/bleed /gain /normalize were never its own, copied from the wake% help 2006; now /mode, two rows
      hidden), panpot~ (no receive at all), sur.ambi.adjust~ (/orderWeights list since 2009-12-02, /preset/...)
    - patcher_design.py render finds the real Arial itself (a picture drawn with a substitute showed texts cut off)
    - `help_defaults.py` + `known/help_defaults.txt`: 382 number boxes, 268 get their start value (hidden "loadmess set",
      nothing sent), the rest a reason for none; gain 0.5 really sent in the jcom.array≈ and jcom.unpack≈ helps
    - hint "starts muted, with gain 0" in the help of the 20 modules with audio/mute 1 (`fix_help.py`)
    - T8-17: a wrong entry of the user's (2026-12-13), no fault; look again briefly in the next test
    - help files and reference pages for jcom.unfocus and jcom.place; pictures of hints and number boxes looked at
    - suite: the live demo's waveforms fill their displays, both the same size (`scripts/live_display.py`)
    - 13 DSP classes started with random values (jcom.pick≈, jcom.hmlshelf~, jcom.pulsesub≈, jcom.ramp≈, jcom.trajectory≈,
      jcom.spat≈ ...): `port-tools/class_members.py`, ctest "members" (every class twice with other bytes in fresh memory)
    - jcom.pick≈ read a channel past the input; jcom.pack# sent the word "message"/"attribute" instead of a symbol argument
      and shifted lists by one; the boundary menu of jcom.push had "fold" (refused) instead of "wrap"
    - jcom.stencil%: each cell becomes the average of its four neighbours at distance stepSize (columns, rows), like
      jit.avg4 (class header, 2011-04-19); bounds were from the time when matrix cells were counted from 1 (first row and
      column never used, one row past the end read). x/y in its help drive the jit.avg4 beside it; "stencil $1" and
      "@stencil 0.5" never existed (gain help copied with gain -> stencil, hence also "astencilst")
    - waveform tables: sawtooth wrote one sample past its table and never the first (a click per period), triangle left out
      its peak. The test first saw only -1: the message "fill" reaches TTMatrix::fill; it now calls the C++ method
    - the limiter (user's go, 2026-12-13): never looked ahead since 2008 (an impulse came out undelayed with any lookahead):
      the playback position wrapped at the look-ahead, so it read the sample just written; and the gain recovered to the
      threshold instead of 1, so threshold -6 made everything 6 dB quieter, +6 louder. Now like tap.limi~ and the newer
      j.limiter~: output `lookahead` samples later, sound below the threshold unchanged. Tests fail on the old code
      (3 of 5). echo~, multidelay~, spectralShift~ have it in the feedback path: @lookahead 1 in the package copies
      (`fix_modules.py`). Levels change: jmod.output~ (threshold -1) quiet sound +1 dB, jmod.limiter~ (-6) +6 dB, the suite's
      misc/fx_routing_cuelist.txt (threshold 6) -6 dB
    - jcom.trajectory≈ lost its frequency attribute by chance: TTAttribute's constructor for extended attributes never set
      "hidden". Found because class_members.py dropped it; that check now also compares with untouched memory
    - reference pages: 90 of 118 had empty or general texts, ~45 wrapped objects listed no message or attribute. Now every
      message, attribute, inlet and outlet has its own text, written after the source (`reference_texts.py`), names, types
      and start values from the classes (`known/class_members.txt`). `make_refpages.py --check` fails on empty or general
      texts, on a digest copied from another object and on texts for names the object does not have (found 30 of mine).
      Facts found: jcom.spat≈ only had spat.thru, dbap and matrix were never finished (silent)
    - jcom.spat≈ (user's go, 2026-12-13/14): spat.matrix and spat.dbap work, spat.snap is new. "audiomatrix", which they
      asked for, is the old name of the class "mixer" (113d41744, 2012-10-12). Formulas: jcom.dbap and Jamoma 2015 (clone
      JamomaMax, TTSpatDBAPRenderer/TTSpatSnapRenderer); its division by zero (source exactly on a loudspeaker) is not
      taken over, and not its ambipanning (unfinished: skips loudspeaker 1, uses only x). Base class SpatRenderer: gains
      are calculated in the control thread, handed over without waiting, glide over one vector. Own mixing instead of
      TTMixer, which resizes its matrix while the audio reads it. spat.matrix's dummyTest stays (placeholder, no function)
    - slots without a signal (user's question, 2026-12-14): TTAudioSignalArray looped over all slots, not the filled ones
      (clearAll and 5 others). The whole code searched for the pattern; fixed: generators (phasor≈, noise≈ ...) wrote into a
      list with 0 slots on every vector; an inlet kept the pointer to its source after the cord was removed (last vector
      repeated, freed memory); two sources of which one is not ready; 32 (16) outlets or an argument of 0 in the graph
      wrappers; jcom.oscroute with over 100 arguments; channel counts 0/negative in pack≈, unpack≈, filter~, ramp~ and the
      ~ wrapper; jcom.hub meters above 32. Not reachable: trajectory rose.3D (never registered by its authors)
    - Windows only: TTFold (range/clipmode fold of jcom.parameter, jcom.return, jcom.push) did not add the lower limit. Found
      because the MinGW build did not compile the new test: run bwin before every commit of C++ code
    - the build notices new files in a .yml (CMAKE_CONFIGURE_DEPENDS)
    - help headers of append#, pack#, unpack#, midi.filter#, midi.out# named jcom.op# (and opened its page), 7 others had a
      wrong name; jcom.stencil% help without its copied gain control (`fix_help.py`)
    - suite: 57 entries of its pages only repeated their name (`scripts/module_docs.py`, TEXTS); for three the author's text
      stood in the box without the word @description
    DONE 2026-12-14: pushed, CI 49178003611 green, package checked, cases T11-01 ... T11-22 in the workbook. OPEN: test 11

  - Fixed light look and package layout (user's choice B and request, 2026-12-13; model: only Cycling '74's own packages
    in Max 9's resources/packages). Every style shipped there has a "default" section; ours had class sections only, and
    Max then also filled object boxes with its grey. Now: "default" section, page colours ("bgcolor" locked,
    "editing_bgcolor" unlocked) and the patcher attributes syntax_objectcolor/objargcolor/attributecolor/attrargcolor
    ("overrides the current theme's ... for this patcher", patcher reference page) on every patcher, fills on panels,
    light cords on dark pages. By the model: unreadable texts 538 -> 0 in Jamoma057, 0 in the suite, the same in all 30
    themes (texts that are pale only while a patcher is edited: 15, kept for the presentation view). Not yet seen in Max.
    Pictures found what the numbers missed: cords vanishing on the demo's dark page, a help text cut off.
    Layout: start page in extras/ = homepatcher, demos in examples/, media/, icon.png, forcerestart (Jamoma057 has
    extensions). Templates and html stay in patchers/documentation (they use paths). Check: package_layout.py.

## Steps

1. Quit Max. Delete an older `Packages\Jamoma057` first (replace the whole folder). Copy the folder `Jamoma057` into `Documents\Max 9\Packages\` (the whole folder; afterwards
   `Packages\Jamoma057\externals\jcom.hub.mxe64` must exist).
2. Start Max 9. In the Max Console, look for lines with `Jamoma`, `jcom` or `Error` right after start
   (`jcom.loader` runs at launch). Note any message.
3. **Single objects.** New patcher, create object boxes: `jcom.parameter`, `jcom.hub`, `jcom.ui`,
   `jcom.meter~`, `jcom.gain≈` (the `≈` name tests UTF-8 file names; copy it from this text). A box with
   a dashed border = not loaded; the Console says why.
4. **Help files.** Right-click → Open Help on `jcom.parameter` and `jcom.hub`.
5. **A Jamoma module.** Open `Packages\Jamoma057\patchers\modules\audio\filter~\jmod.filter~.maxhelp`, switch
   audio on, play a sound through it.
5b. **jcom.send~ / jcom.receive~** (new in Max 9: they never transmitted audio in 0.5.7). Open
   `jmod.degrade~.maxhelp` (in `patchers\modules\audio\degrade~`), keep it open, then open the help of
   `jcom.send~`. Audio on: the `saw~`/`tri~` sent with `jcom.send~ /degrade~` should be heard degraded through
   `jcom.receive~ /degrade~` and the `ezdac~`. A bang fills the menu with the module names.
5c. **GUI details** (fixed in code, please watch): `jcom.meter~` with orientation Vertical in the inspector (the
   gradient should turn at once); a `jcom.textslider`: Ctrl+double-click should reset it to its default value
   (tell Claude if it does not: Windows key mapping); the `jcom.ui` menu (left of the title bar) and the m/b
   buttons of a module.
5d. **All other externals** (new: built since 2026-12-09, ~105 of 0.5.7's objects; untested in Max). Create a
   few boxes and open their help: `jcom.dataspace`, `jcom.oscinstance`, `jcom.savebang`, `jcom.map`,
   `jcom.xfade~`, `jcom.overdrive~`, `jcom.unsig≈`, `jcom.pack#`, `jcom.gain%` (Jitter). Then
   `jmod.output~` (uses jcom.xfade~, jcom.overdrive~): no dashed boxes. Not in the package on purpose:
   jcom.audiounit≈, jcom.plug.* (Mac-only).
5e. **Soundfiles** (libsndfile DLLs in `support/`): `jcom.soundfile.player≈` with `open <a .wav or .aif>`
   and `play`, then a file in a folder with umlauts in its name; `jcom.soundfile.recorder≈` writes a file
   that the player can open again. Max.log: "sndfile.dll" or "module could not be found" means a DLL
   is missing from `support/`.
6. **The suite.** Open the suite's demo patcher (from the `ag.granular.suite-fork` package).
7. After each step, or at the first failure: tell Claude. Claude reads `Max.log`.

## What the messages mean

| Message | Meaning | Next |
|---|---|---|
| `jcom.xxx: No such object` | file not found | check the folder name and place in `Packages` |
| `Error 126 loading external jcom.xxx` | a DLL it needs was not found (unexpected: Max finds DLLs in a package's `support\`, as FTM's `ftmlib64.dll` shows) | fallback: DLL copies next to the externals, or `AddDllDirectory` in `jcom.loader` (research.md §9) |
| `Error 193 ...` | wrong architecture | should not happen (x64 build) |
| Max crashes at launch | `jcom.loader` | move `extensions\jcom.loader.mxe64` out, restart, report |

## Modulation part of the suite's demo (2026-12-14, read, not yet heard)

Traced play -> /modulate -> engine~ against tutorials 01 and 03. The chain and the order are right; faults of the original
files, fixed in the suite's package copies by `scripts/module_fixes.py` (suite repo; its docstring lists them): attack
multiplied by 0 in all 19 cues, stereo-out add/multiply moved the position, `$revese`, `translate Hz`, send2-level computed
from send1-level (also in /control; cues 14 to 19 matched to the same average loudness, the user lets them stay random),
speedTranspose under two names, the minimum view of length and gain. Test cases T11-23 ... T11-28. Since 2026-12-16 (user's
decision) stereo-out add and multiply keep the recorded gain: gain = recorded gain * the module's gain; before, the module's
own gain (default 1) replaced it. replace still does that, as the author made it. Not yet heard in Max.

## Test 11 (2026-12-15): findings and fixes

18 cases passed. The installed packages were identical to the built ones. "Fixed" = in the code or package copy and checked
here, not yet tested in Max.

| Finding | Cause | State |
|---|---|---|
| T11-13 `jcom.stencil%` crashes with a movie (4 dumps 13:00 to 13:06, all at +0x1cb7) | `TTMatrixReferenceJitterMatrix` reads `_sym_lock`, but `common_symbols_init()` was never called: NULL. Same in `jcom.gain%` | DONE bbc7aae8f, rule in check_methods.py |
| The user saw no crash with `jit.movie` in its place | Max 9 maps `jit.qt.movie` to `jit.movie` (jitter-objectmappings.txt), and it is on the stack of all 4 dumps. Max.log 13:09:33: "error connecting outlet 1 to jcom.stencil% inlet 1", so very probably no picture arrived (inferred). Retest both names | retest |
| T11-13 "doesn't understand stencil" | fix_help.py had hidden those controls but left them connected: the hidden loadmess still sent | DONE 645616135 |
| T11-13 cords across pictures | layout | DONE 645616135, check help_contents.across() |
| TU-01 `jcom.degrade~` srRatio | the input moved on only when a sample was kept. Jamoma's later fix is the same (1c9a6a4d2, 2015) | DONE 08f80d1a5, unit test "degrade" |
| T11-12 `jcom.midi.out#` help shows `jcom.op#` (also midi.filter#, append#) | copied helps | DONE 645616135, check own_object() |
| T11-14 `jcom.wavetable≈` help silent | speaker button without a signal. About 40 other helps use it only as the audio switch: left so | DONE 645616135 |
| T11-03 no mute control beside the muted modules | only a text | DONE 645616135: toggle and gain box |
| T11-15 `jcom.spatDisplay` missing | never part of 0.5.7 | DONE 645616135: multislider |
| T11-09 "Sound_processing" opens with `jmod.output~` | saved with `visible 1` (also jalg.motiongram%) | DONE 93a2c4941 |
| Help of `jcom.class.lfoParameters` not found (found here) | file name without the last s | DONE 645616135 |
| BL-23 "No message or parameter named .../random/mode" in /control | presets 25 and 26 name it for 10 units. The author removed the parameter from them on 2011-06-07 (b7523dd; only length kept it, 38 cue lines use that one); all 20 items are 0; no other patcher, cue or run-time name uses it | DONE (suite 006eb23, scripts/module_fixes.py, package copy only) |
| TU-02 `jmod.10harmonics~`: factors and harmonic.N/gain not found, frequency is | An object before jcom.hub in the file is created before it. If the patcher around the module has a jcom.hub too, it subscribed there and stayed there (jcom.core.cpp kept the hub once found). Reproduced without Max: `port-tools/check_hub_subscribe.py --git 76deedf80` gives exactly the reported names. That the tester's patcher had a hub is inferred, to be confirmed by the retest | DONE 535702864 |
| Max.exe.928, 13:42: heap corruption 0xC0000374 | seen in ntdll only, the damage came earlier. Two faults that can do this are fixed since: jcom.stencil% (same session), and the hub's pointers to deleted jcom.in/out/meter/ui (535702864). Not proven to be the cause | OPEN: watch in the next test |
| Log: /control "can't find preset 0", "view/highlight of preset 1 is missing" | The mixpad gets its size before its preset list and sends one mix of four zeros while loading; view/highlight was stored in preset 1 only | DONE b98d34f1a (only an all-0 mix is silent), suite 006eb23 (in all presets) |
| `jcom.userlibpath` (jmod.layout, Jamoma Builder) does not exist | an abstraction of the separate UserLib, never in JamomaCore | DONE 241641d0c (fix_modules.py adds it) |
| Suite's `scripts/patcher_design.py` | copy of the file changed in a224c81c8 | DONE, suite 48b2859 |
| Log: dictionary_read error in package-info.json | IRCAM's SuperVPMaxMSP package (missing comma), not ours | nothing to do |
| check_patchers.py: `--jcom.wavetable≈` in the jcom.hilbert≈ help is no known object | switched off by the authors in 2012 (abfe8b594), see max9-review.md | OPEN |

Test 12 (2026-12-15): CI 49568416585 (c2f6e9a9f, green on Windows and Linux), package checked: 0 problems except the known third-party
names; workbook cases T12-01 to T12-08. Given to the user on 2026-12-15.

Crash dump Max.exe.8372, 2026-12-15 19:22 (after test 11, packages of test 11 installed): access violation in Max.exe+0x4c56ac; on the
stack only Max, its JavaScript engine and text editor, nothing of Jamoma or the suite. No sign of our code, but not proven.

2026-12-16: message types and missing arguments fixed (max9-review.md). The test 12 packages were not installed yet, so test 12
can use the next build.
2026-12-16: extreme values into all sound classes: 16 faults fixed (max9-review.md, last section). Most important: the delay memory of jcom.delay,
jcom.average, jcom.hilbert≈ was one sample short and was exceeded in every round, with normal values. Such a fault can crash Max much
later and somewhere else; whether it was the 13:42 heap crash of test 11 is not proven.
2026-12-16, later: the memory check now also fails on leaks (check_tests.cmake), and that led to the worst fault of the day: deleting a ≈ or # object
could cut other cords or crash Max (max9-review.md, "Cords"). Lesson: follow every leak to its cause, the leaked object may still be in use.

Cases for test 12, written 2026-12-16 as T12-09 to T12-18 (workbook script; check against this list): jcom.delay~/≈ and jcom.average~, also changing delayMax while audio runs;
jcom.hilbert≈, fft≈, wavetable≈, split≈, array≈, jcom.function~, window≈; deleting ≈ and # objects with several cords while audio runs (one source
into several objects, several sources into one); a float and an int into jcom.gang and jcom.dataspace; a value after a message without one;
cue lines ending in "ramp"; randdist (list, nonparametric).
