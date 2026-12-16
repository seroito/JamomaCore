# Max 9 code review of the Jamoma057 externals (started 2026-12-09)

The user asked to check the ported code against what the other Max workspaces learned and against current Max 9
development resources. This file is the checklist with sources and the state of each check; findings and fixes go
into research.md §8 as well.

## Sources

- **Max SDK, 64-bit appendix** (`sdk.cdn.cycling74.com/max-sdk-7.1.0/chapter_appendix_e.html`, Max 6.1 x64, still the
  rules): `long` is 32 bit on Windows x64, 64 bit on macOS. A_LONG/A_DEFLONG arguments (also in constructors) as
  `t_atom_long`; A_FLOAT/A_DEFFLOAT as `double` (not t_atom_float); A_GIMME `long argc` is fine; floats can no
  longer be passed through `object_method()` (use `object_method_direct()` or pointers; same for
  `linklist_methodall`/`hashtab_methodall`); methods called by `object_method()` return pointer-sized values;
  `dictionary_getlong()` wants `t_atom_long*` (casting a `long*` is unsafe); file types `t_fourcc`, paths
  `t_filepath`; check `%ld`/`%lu` formats; the 32-bit `dsp`/perform methods are not called any more (`dsp64`).
- **Cycling '74 forum, "Weird CRASH caused by use of _sym-type symbols in an external on Max 9"**: `_sym_*` globals
  from `commonsyms.c` are NULL unless the external calls `common_symbols_init()` in `ext_main`; using them crashes
  (`object_new(_sym_nobox, ...)`). Each of our externals compiles its own `commonsyms.c` copy.
- **Max user guide, packages** (`docs.cycling74.com/userguide/packages/`): a package's `support` folder is "added to
  the DLL search path on Windows"; DLLs must be directly in `support/`, not in a subfolder (forum). Confirmed by
  test 1 (jcom.loader loaded).
- **SDK, MSP anatomy**: `dsp64` registered `A_CANT`; perform routine of type `t_perfroutine64`; the SDK offers
  `dsp_add64()` besides `object_method(dsp64, gensym("dsp_add64"), ...)`.
- **LitterPower** (`<DATA>/DATA/DEV/git/LitterPower`, CLAUDE.md "Method signatures", rng-fixes items 1, 25):
  `tools/fmtcheck.h` declares post/error/object_post/object_error/object_warn printf-like for a gcc
  `-Werror=format` check (found `%s` without argument = crash risk, 56 size mismatches); a method registered
  A_FLOAT whose function takes a list crashed; buffer~ notify after free; `tests/objrun.h`, `tests/maxcall.h`,
  `tests/fuzz.py` run Max objects on Linux.
- **JamomaMax3** (`docs/conformance/m8-results.md`, `tools/package/test_message_names.py`): Max calls `save`,
  `jsave`, `appendtodictionary` on every box of a saved or copied patcher; a message of that name with another
  signature crashed or froze Max. Never kill Max during tests: it restores the Crash Recovery workspace (what
  happened in our test 1).
- **TapTools-Max** (`REVIVAL.md` §10.1): help files with stale paths from find-and-replace; ship binary + help +
  reference page together.

## Checks (state 2026-12-09)

1. **dsp64** in every audio external: done, all 0.5.7 audio objects have dsp64/perform64 (Max 6 code), except
   jcom.unsig≈ (found when all externals were built, check 12; check_methods.py now reports such a file). The 32-bit
   "dsp" registrations are dead code in 64-bit Max (jcom.in registers it A_GIMME); left, harmless.
   **jcom.send~ / jcom.receive~** (internal classes of Jamoma057Modular) have only the 32-bit dsp: silent in Max 9.
   Not used by the suite or the 0.5.7 modules; the user asked for a careful dsp64 port (in progress).
2. **common_symbols_init()**: done, all 26 externals call it before any `_sym_*` use (19 in ext_main, the others in
   the wrappers MaxAudioGraph.cpp / TTClassWrapperMax.cpp); Jamoma057Modular in jamoma_init.
3. **Method registrations** (`port-tools/check_methods.py`, in CI): 269 class_addmethod calls compared with their
   functions: no errors (no A_FLOAT with float, no A_GIMME with short argc, every method Max calls itself is A_CANT,
   no typed registration of a list function). 34 warnings: A_LONG/A_DEFLONG with `long` parameters (values above
   2^31 truncated on Windows; numbers from patchers, left). The names the wrappers register at run time
   (`jamoma057_unit_tests audiograph --messages gain limiter audio.offset`: calculate, clear, test,
   getProcessingBenchmark, resetBenchmarking + attributes) collide with nothing Max calls.
4. **Floats through object_method()**: two real bugs in jcom.ui, fixed: `canvastoscreen` with two doubles (menu
   position garbage on Windows; now `jmouse_getposition_global()`, menu at the mouse) and the `float` message for
   gain/mix (`object_method_double()`). Nothing else in the externals, Modular library or Shared/max.
5. **Format strings** (`port-tools/fmtcheck.h`, adapted from LitterPower, with Windows types: intptr_t made long long;
   CMake option JAMOMA057_FORMAT_CHECK, in CI; also MSVC's C4477 in the Windows log): fixed `"% module"` (missing
   s) in jcom.hub, `%s` with a t_symbol* (5x jcom.hub.presets, 1x jcom.parameter), `%ld` with t_atom_long (19
   sites: `%lld` + cast), `%d/%i` with long (macOS), TTValue printing pointers as `%ld` into 16 chars (now `%lld`,
   24), and an **overlapping snprintf** in jcom.hub (`snprintf(namestring, ..., "%s%ld", namestring, ...)`, undefined
   behaviour; now appends). Left: two buffer-size notes (snprintf truncates safely). Later (CI run 48367428548, Ubuntu's GCC
   enables `-Wformat-security`, Debian's does not): 6 log calls passed a built message as the format itself
   (TTObject.cpp, TTUnitTest.cpp; a `%` in an object or message name would be read as a format): now `"%s"`, and
   the check sets `-Wformat-security` explicitly so local and CI builds agree.
6. **Pointers in `long`** (MSVC C4311/C4312 in the Windows CI log, 598 + 6 warnings): **`TTPtrSizedInt` was `long`**
   ("works for both 32 and 64 bit code on the Mac"), i.e. 32 bit on Windows x64: TTHash, TTSymbolTable,
   TTDictionary, TTValue, TTAddress stored pointers in it and turned them back into pointers (crash risk in a large
   process such as Max, addresses above 4 GB). Now `intptr_t`. The other four C4311/C4312 sites were small integers
   passed as void* (error codes, a count): cast through `t_ptr_int`. Other TTBase types are right on Windows.
7. `dictionary_getlong` / `t_atom_long*` out-parameters: to do with the next MSVC log (C4311 gone, then look at
   C4838/C4244).
8. **jcom.send~ / jcom.receive~** (registered by the Modular library in every external; user asked 2026-12-09
   for a careful port). Found: only the 32-bit `dsp` method (Max 9 never calls it), `object_method()` with an
   `int` channel and a `(long)` vector count, no bound on the channel argument (arrays of MAX_NUM_CHANNELS = 32),
   stale hub pointers when a target was renamed or freed, and receive~ left its outlets unwritten. **And the
   peers were empty in 0.5.7**: `jcom.in~`'s `remoteaudio` and `jcom.out~`'s `getAudioForChannel` were commented
   out ("The remote audio from jcom.send~ still needs to be re-implemented"), so neither object ever transmitted
   audio. Two commits: (a) `771cdec4f` dsp64/perform64 (`dsp_add64`), the peer methods looked up once with
   `object_getmethod()` and called with their real types (no varargs), target resolved again at every dsp64,
   channels clamped to 1..32 with a warning, receive~ writes every outlet; (b) `2ca9fc26a` the missing half:
   jcom.in~ sums what jcom.send~ sends (`audioRemote`, allocated and cleared in dsp64) and mixes it into its
   `audioOut` in perform64 (so jcom.out~'s dry/bypass path includes it); jcom.out~ hands out its `audioOut`
   (after mix, gain, mute) with its length. Latency: same vector or one vector later, by the order of the objects
   in Max's DSP chain (fixed per compiled chain); all in the audio thread, no locks; unused it costs one flag
   test per vector. `check_methods.py` now also checks `Modular/library/Internals`. Test: the jcom.send~ help
   with `jmod.degrade~` open (first-test-windows.md step 5b). Seen on the way, not changed (pre-existing):
   jcom.in~/jcom.out~ count connected channels but index them positionally (a module with only its 2nd channel
   connected processes the wrong one), and jcom.out~'s bypass reads `in_object->audioOut` without a NULL check
   (a jcom.out~ without jcom.in~ in bypass would crash). Both fixed later (`75c38d910`, check 12).
9. **Attribute storage** (64-bit: an attribute's accessor reads and writes the size of its type at the offset).
   The SDK's CLASS_ATTR_LONG asserts a C `long` member (CHAR char, ATOM_LONG t_atom_long, ...) at compile time, so
   all macro attributes are checked by the build. Direct `attr_offset_new()` calls in the built externals,
   checked by hand: jcom.in num_inputs, jcom.pass, jcom.route (array + count), jcom.stats are `long` = right;
   **jcom.out~ num_outputs was a TTUInt16** (hub autodoc read channels + vectorSize*65536; setting it overwrote
   vectorSize): now `long` (`131e6f936`). Wrappers use their own accessors (offset unused).
10. **GUI externals** (user asked 2026-12-09: "check all jamoma GUI objects and patchers deeply"; the suite uses
   jcom.ui 10x, jcom.meter~ 32x, jcom.textslider). All three: A_CANT UI methods, CLASS_FLAG_NEWDICTIONARY,
   jbox flags, doubles in t_pt/t_rect, fonts Arial/Verdana (exist on Windows) - fine for Max 9. Fixed:
   jcom.ui (`17738b898`): mute/bypass/freeze/preview sent a 32-bit long through object_method()'s varargs to an
   int method (now object_method_long), main menu pre-selected the other menu's index, NULL item/textfield
   checks. jcom.meter~ (`110d7609a`): gradient surface could be NULL in paint/free (only made in oksize), 0-size
   for 1-pixel boxes, not rebuilt on orientation change, saved orientation applied before the attributes.
   jcom.textslider (`2a1f7f179`): getters wrote 2 atoms into memory of unknown size (now atom_alloc_array),
   oksize limits never applied (TTClip instead of TTLimit), uninitialised drag delta, division by zero for a
   zero-width range, NULL textfield checks, 16-char value buffer. To test (cannot be decided from the SDK): on
   Windows, does Ctrl+double-click reset a textslider to its default (code tests eControlKey; Max may report
   Ctrl as eCommandKey there)? Not built (no user of the suite): jcom.paramui, TTGraphicsClassWrapperMax.
   Pre-existing `#pragma mark` lines are the 58 MSVC C4068 warnings (harmless).
11. **Patchers** (`port-tools/check_patchers.py`, survey of the Windows Max 9 install, read-only: 2646 objects,
   278 aliases): 595 package patchers, 592 classes. **The 21 patchers the suite pulls in are clean** (only
   Max's abbreviations t/sel/r/s, one Geneva font in jmod.sur.output~). Fixed: `jcom.js_systeminfo.js` did not
   exist (0.5.7's build.rb made it from a template; jmod.output~ and 6 more load it): make_package.py makes it
   (`38260972e`). Left, outside the suite: 34 unknown classes = Jamoma externals not built (jcom.dataspace 30x,
   jcom.oscinstance 26x, jcom.savebang 9x, jcom.map, jcom.delta, jcom.xfade~, jcom.overdrive~ in jmod.output~,
   ...: built since check 12; rerun check_patchers on the next package) and third-party externals (ICST ambimonitor/ambiencode~, vbap,
   cv.jit, xray, zeroconf, fluidsynth~, wacom, shell); jit.gl.text2d (gone from Max); case-only names (Uzi,
   jalg.sampleplayer~ - fine on case-insensitive file systems, not for kernel objects); audiounit~ -> vst~ on
   Windows; .pct pictures (Max 9 has only SliderDefault*.png; wfknob/wfmodes.pct nowhere); Geneva/Helvetica/
   Lucida Grande (Max 9 maps no Mac font; Windows substitutes). Package layout: Max 9's package documentation
   still lists default-definitions (.maxdefines) and default-settings (colour schemes); no other installed
   package uses them; Max 9 packages also have styles/*.maxstyle and interfaces/*-obj-qlookup.json (optional).

12. **All other externals** (user asked 2026-12-09: "build all the other externals, too and investigate ... so
   the code is working for MAX9"). 105 externals build now (Linux compile check + Windows CI); not built:
   jcom.audiounit≈, jcom.plug.in≈/out≈/parameter# (Mac-only AudioUnit/Plugtastic) ; jcom.soundfile.player≈/recorder≈
   followed later (libsndfile DLLs from vcpkg in support/, LGPL; research.md §8, `9bdf5f710`, `db8a32a27`). Steps, each its own commit:
   `port-tools/add_ext_main.py` (ext_main for 85 externals, `5c91ee27f`), Max 4 names Object/Atom
   (`bba2a2bed`), formats (`4342de90b`, vimic~ `4685cce4f`), method registrations (`eaa23ee9b`), 64-bit
   audio (`264f13caf`), Jitter (`bd5299fd9`), SpatLib (`860332d30`), CMake + 9 extensions (`704c00444`),
   jcom.in~/out~ (`75c38d910`), warning audit (`e992b8d9e`, `056e1f4e4`). Findings that matter in Max:
   - **Registrations** (check_methods.py, 4 new checks): type lists without the closing 0 (jcom.hub
     "algorithm_type:/get" - used by the suite -, jcom.ramp~ "list"): class_addmethod reads past its
     arguments. jcom.pack# "float" registered A_LONG for a double function. "bang" registered A_CANT in
     jcom.return (suite), cubicInterpolate, delta, envexp, push: typed calls do not reach it. New methods of
     class_new with short/int argc (filter~ - demos -, folder, balance~, op~, ramp~, vimic~).
   - **64-bit audio**: jcom.unsig≈ had only the 32-bit dsp (ported). balance~/gain~/op~ and **jcom.in~/
     jcom.out~** (suite) counted connected channels but indexed by position (wrong channel, unwritten outlet,
     setVector past the channel array): all channels now. jcom.out~ bypass without jcom.in~ crashed. jcom.ramp~
     output nothing (getVector(double*) only sets a local pointer). jcom.gain~ attributes at the wrong offset.
   - **Atoms read from the union** (vimic~, 82 places): int-for-float gave garbage; atom_get* now.
   - **Jitter** (jcom.gain%, jcom.stencil%): Max 4 Jitter API -> Max 6+ (class_new, max_jit_class_*);
     gain% ignored dimstride (padded rows).
   - **SpatLib**: spat.matrix/spat.dbap ask for the class "audiomatrix", the mixer's name until 2012-10-12 (113d41744 renamed
     it to "mixer"; SpatLib was forgotten): NULL dereference. Finished 2026-12-14
     (first-test-windows.md).
   - **Build**: sources in folders with % or # compiled through generated wrapper files (Make took % as a
     pattern); Linux compile-check outputs named after the target.
13. **Run-time classes** (class_closure.py): all classes the built code creates by name are defined in a built
   library or extension, except audiomatrix (above). Nine extensions added: AnalysisLib, Clipper, FFTLib,
   ResamplingLib, SpatLib, TrajectoryLib, WindowFunctionLib, MatrixProcessingLib, NetworkLib.
14. **Warning audit** (`-DJAMOMA057_WARNING_AUDIT=ON -DCMAKE_BUILD_TYPE=Release`, Linux): the normal build uses
   `-w`; the audit turns on only bug-indicating warnings (uninitialised, array bounds, restrict, string-literal
   compare, return type, ...). Found and fixed (`056e1f4e4`): TTNodeDirectory::LookFor passed an
   uninitialised depth limit down the recursion for "no limit" (namespace lookups stopped at a random depth),
   another overlapping snprintf in jcom.hub, TTWavetable `!=` on a TTSymbol and a C string (pointer compare),
   jcom.pass/jcom.route/jcom.parameter unset values for unusual atom types, TTFreeHandFunction loop step,
   oscpack's 8-byte swap through a 4-byte array, and small unset values (delta, dbap, TTCount,
   ColorDataspace). Left: argv+offset compared with NULL (harmless), cuemanager tmp_line (false positive).

How to rerun: `python3 -I port-tools/check_methods.py`, `python3 -I port-tools/class_closure.py`,
`cmake -S . -B <tmp>/wa -DJAMOMA057_WARNING_AUDIT=ON -DCMAKE_BUILD_TYPE=Release && cmake --build <tmp>/wa -j8 -- -k` (then grep
`maybe-uninit|array-bounds|Wrestrict|Waddress|return-type` in the log),
`cmake -S . -B <tmp>/fmt -DJAMOMA057_FORMAT_CHECK=ON && cmake --build <tmp>/fmt` (Linux), and the MSVC warnings:
`gh api repos/seroito/JamomaCore/actions/jobs/<windows job id>/logs | grep -oE 'warning C[0-9]+' | sort | uniq -c`
(`gh run view --log` returned nothing for a finished job; the API works).
Patchers: `python3 -I port-tools/check_patchers.py survey "<WINDOWS>/Program Files/Cycling '74/Max 9" <tmp>/max9.json`,
then `python3 -I port-tools/check_patchers.py check <package> <tmp>/max9.json [-v]`; the suite's patchers:
`scripts/jamoma_closure.py` in the suite fork. Git: folders ending in `~` (jcom.meter~) match `*~` in
.gitignore: stage their tracked files with `git add -u <path>`.

## Message types and missing arguments, 2026-12-16 (fixed, not yet tested in Max)

Checks taken over from LitterPower (user's wish): message types, security check, statements without effect and variables used before
they are set as errors (format-check build; MSVC /we4700), CI actions pinned, read-only rights.

1. Handlers registered with the wrong type: jcom.gang (`int`, `float` without a type), jcom.dataspace (`int`, `float` as A_GIMME),
   jcom.plug.parameter# (`float` as A_LONG, not built), the suite's randdist (`short argc`, loadbang without A_CANT).
   `check_methods.py` and the suite's `check_method_types.py`: 0 errors (old sources: 4 and 5).
2. Arguments read but not sent (`check_argc.py`, 96 places in the old source, read one by one, every caller followed):
   - a missing value now counts as 0 or the empty name, which is what Max's atom_get... return for NULL (read in Max.exe 9);
   - direct reads that would crash are guarded (jcom.hub feedback/return/private, jcom.in, jcom.return, jcom.pass, jcom.folder);
   - jcom.cueManager: the search for "ramp"/"comment" read one atom past every cue line; a line ending in "ramp" or "comment"
     without a value took whatever lay behind it;
   - jcom.pass: more than 100 arguments wrote past its lists (as jcom.oscroute once did).
3. jcom.parameter, found while following the callers: after a message without a value list_size stayed 0 for integer, decimal, boolean
   and string, so every later value reached the hub without the value. Fixed in param_dispatched.
4. Must NOT test the count (port-tools/known/argc.known): jcom.ui's ui_gain, ui_mix, ui_bypass, ui_freeze, ui_preview, attr_set_mute
   and hub_ui_freeze get count 0 together with the valid current value.
Proof without Max: `check_values.py` (right now; `--git a91be91f3` = WRONG). No patcher, help or module sends one of the changed
messages without a value.

Still open: `check_argc.py` also reports places in LitterPower (52), oldbus (600, mostly
third-party sources?), TapTools-Max (2) and JamomaMax3 (4), not looked at. `--jcom.wavetable≈` in the jcom.hilbert≈ help: switched off
by the authors on 2012-12-02 (abfe8b594, "changing buggy jcom.wavetable≈ ... so that the helpfiles don't crash"; in four other helps
they put jcom.phasor≈ in its place). To decide: switch it on again in the package copy, if our jcom.wavetable≈ works there.
Looked at and left: the 185 warnings of check_methods.py (133 outlet numbers in TTUInt16, the others `long` for A_LONG).

## Extreme values, 2026-12-16 (fixed, not yet tested in Max)

`port-tools/extreme_tests.cpp` sets every numeric attribute of all 130 audio classes to 11 values from -1000000 to 1000000. 24 classes gave NaN,
hung, crashed or used other memory; now 8, all mathematically right (`known/extremes.known`). "Newer" = what newer code does about it
(JamomaCore master, JamomaMax3, TapTools), looked up for every fault (user's rule).

| Fault | Objects | Newer | Fix |
|---|---|---|---|
| **Delay memory one sample short: one sample outside it read and written in every round, with normal values** | jcom.delay~/≈, jcom.average~/≈, allpass.1, jcom.hilbert≈ (2012 already) | still there; TapTools delay.h reserves more | N+1 places, the round stays as long as it was |
| delayMax below 0 or huge: endless memory; below the delay: reads outside | the same | still there; TapTools: at least 0 | limited or refused, the delay follows |
| average: maxInterval > 2000 had no effect, < interval read outside; after a change the old sum stayed in the output | jcom.average | still there | range and interval follow, sum cleared |
| work memory half as long as needed; real part of channel 2, 3 ... from the wrong channel in the inverse | jcom.fft≈ | still there | length * 2, channel * 2 |
| more outlets than groups: read past the list; 0 channels = all | jcom.split≈ | still there | no channels |
| padding, numPoints: wrote past the table; an input of 1 read past it | jcom.function~, jcom.window≈ | still there | 64 bits, limits |
| Kaiser: beta over 713 never ended | jcom.window≈ | still there | limit 700 |
| midiGain below 0: NaN | jcom.gain, dataspace gain, jcom.out | both: 0 | taken (not the new volume curve) |
| exponential base 1: 0/0 | jcom.function~, jcom.map, ramps | JamomaMax3: straight line | the same |
| logarithm, power, tanh without a result: NaN | the same | JamomaMax3: 0 | taken |
| interpolation overwrote mode; a random value until the first round was over | jcom.wavetable≈ | both fixed in master (15e6d9cf0) | taken |
| size refused: length and memory differed; new size without a waveform; tables never freed | jcom.wavetable≈, buffer | still there | refused as a whole, drawn again, freed |
| 4 GB and more: too little memory | matrix | still there | error, 1 x 1 |
| b = 0 (as created): NaN | gear.2D | still there | its limit, sin(c * phi) |
| size below 0 = 65535 instances; size 0: NaN | array, jcom.zerox~ | still there | limited |
| a message registered again was lost and leaked | samplematrix "fill" only | still there | the own version counts |
| **cords: an object deleted while audio runs silenced other cords or crashed Max (see below)** | all ≈ and # objects | half fixed in master | list instead of vector |
| instances never freed | jcom.array~/≈ | still there | freed |
| copied texts owned twice, both freed them; overwritten ones never freed; toString: "5u", long numbers cut off | TTValue (NetworkLib; not in the Max objects) | master: TTElement::chuck | the same rule |
| never freed: freehand's sections, dictionary.append's value, names of the dataspace units | jcom.function~, jcom.append#, jcom.dataspace | still there | freed |

Memory that the audio thread reads is now changed under a `ProcessPause` (TTAudioObject.h): silence, and the current vector is finished first.
Before, `delayMax` in the jcom.delay~ help could change the memory during a vector. Lock counter atomic on Linux too.
The jcom.wavetable faults may be why the authors took it out of the helps ("buggy", see above); not proven.
Cords (TTAudioGraphSource/Inlet, TTGraphSource/Inlet): every inlet registers a callback at its source object, with the address of the cord. The cords
were in a std::vector, which moves its members when one is removed, so a callback reached another cord, or freed memory. The authors knew the
symptom ("crashes when we do something like close a Max patcher after editing connections while running") and left the old callback
registered; master reuses the callback but leaves it at the old object. Now: std::list (addresses stay), one callback per cord, removed from the
old object, copied inlets own their cords, and the audio thread is locked out while a deleted object's cords are removed (like dropAudio). Tests
"signal lists", "control cords": the old source loses cords, then crashes in preprocess(). Candidate for crashes in Max, not proven.

Proof: unit tests "delay", "fft", "limits" (they fail or crash on the old source), AddressSanitizer, and `port-tools/compare_builds.sh OLD NEW`: the
outputs of old and new build are the same except where the old value was wrong.
Result of 2026-12-16: 5153 outputs compared, 136 differ: hangs, crashes, infinite or refused values of the old build, and these, looked at sample by
sample (`--extremes --dump ATTRIBUTE CLASS`): WindowFunction with its defaults: only where the input is exactly 1.0 (the old one read past its table: 0 in
place of 1). allpass.1 with a maximum delay of 1 or 2 samples: 4e-16, rounding (delay 0: output = input in both). wavetable: the first round (100
samples at 440 Hz) was random memory, mostly silence, and after a new `size` it stayed silent; now the waveform from the first sample.
jcom.wavetable's "linear" read without interpolation (`peek`); since 2026-12-16 `peeki`, as master (048a5b53b; user's OK): a little cleaner sound.
Left, to decide by the user: `gain` below -96 dB: master gives
silence, we keep the exact value.

## Dead links (2026-12-16)

The user reported that most links in the overview, helps and demos are broken and decided per link (replace or remove; no Internet Archive copies).
Jamoma's old wiki, bug tracker, mailing lists, donation page and many outside pages no longer answer. Now:
- Help header (`jcom.maxhelpui`, in 306 helps): overview, credits, report. "report" names https://www.jamoma.org/community/; bug tracker and donation are gone.
- `jamoma-tutorials` starts with the packaged qmetro tutorial (`readfile`, as Cycling '74's own jweb patchers do), its menu has only pages that answer, and the
  video tutorials by Garth Paine (YouTube, 2014; user's hint), each by name: the playlist there is incomplete. Videos open in the browser (`route browser`).
- `ModuleAliasDemo`: its video is also on Vimeo (34630592, by Trond Lossius), so the link is back.
- Local pages open through `conformpath slash boot` and `regexp ^/?(.*)$ @substitute file:///%1 @tosymbol 1` (user test T10-05).
- jamoma.org/download no longer offers the UserLib installer: the overview says so. RACE: the paper at ResearchGate (a browser opens it, scripts get 403).
- wacom: the external is no longer offered anywhere for Windows (now our own, see below); the help names s2m.wacom (Mac only).
- 132 module pages and the pages jcom.hub writes: donation link removed; `modules.html`: three wrong local file names corrected.
Check: `port-tools/check_links.py` (known dead addresses in `known/links.known`, missing local files; `--online` asks every address, before a release).
The package before this had 187 problems, now 0.

## Own object `wacom` for Windows (2026-12-16; the user has a Wacom Intuos)

jmod.wacom needs an external `wacom`, which existed for the Mac only (CNMAT, source `externals/controllers/wacom` in CNMAT-Externs; its licence allows
non-commercial use only). So it is written anew (`Modular/implementations/MaxMSP/wacom/`, BSD) with the same messages, outlets, order and value ranges:
pressure 0 to 65535, tilt 512 per degree (the module scales 30720 = 60 degrees to 1), y from the top edge (the help draws it that way).
- `wacom.tablet.h`: Wintab without Max, through a table of functions; test with a stand-in driver: `port-tools/wacom_test.c` (ctest "wacom").
- `wacom.c`: the Max part, all on the main thread; loads Wintab32.dll from System32 when first needed: no driver = a message, no crash.
- `wintab/`: Wacom's headers (wacom-device-kit-windows, WintabSDK; free to use and distribute, see their heads).
- Rotation: 0 to 65535 for a full turn (the Mac gave degrees * 64), so the module's 0 to 1 is right. "mouse" argument: not supported (mousestate).
Not tested with a tablet: does the driver deliver to a hidden window, does the pointer stand still with nopointer 1, bgrd. The user's Windows had no Wintab
driver (no Wintab32.dll): Wacom's driver must be installed first.
Reference page: `OWN` in `port-tools/make_refpages.py`; the note in the jmod.wacom help names the driver. Open: test with the tablet.
