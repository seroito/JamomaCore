# Jamoma057: porting Jamoma 0.5.7 to 64-bit Max 9 — research (2026-12-09)

Goal (user, 2026-12-09): a running Max 9 version of Jamoma 0.5.7, package name **Jamoma057**, so that
ag.granular.suite (seroito/ag.granular.suite, branch `dev`), its demo patchers, the Jamoma modules they load
and the old GUI objects work unchanged. Earlier research: `notes/jamoma-0.5.7-research.md` and
`notes/jcom-inventory.md` in the suite fork (`<DATA>/DATA/DEV/git/ag.granular.suite-fork`).
Status: research only; the plan at the end waits for the user's OK.

## 1. Which code is 0.5.7

- Umbrella repo `jamoma/Jamoma`, tag `0.5.7.rc3` (2013-01-11), pins Core **`a3a4e3a2`** and Modular
  **`99c36245`**; both commits are in JamomaCore (this repo). The separate JamomaModular repo is gone.
- The umbrella's next pin (2013-02-16: Core `4f30f1b`, Modular `f0ca14f`) already lacks the classic hub
  (`jcom.hub.internals.cpp` gone). **rc3 is the last consistent release pair with the classic `jcom.hub`.**
- Core tag `v0.5.7` (2013-02-05, `8f1663d2`) is 113 commits after rc3 (Linux build work, TTNodeDirectory
  changes); Modular `3f4790f0` (2013-02-07) is 7 commits after rc3 with fixes #1318, #1301. Candidates to
  cherry-pick later, not the base.
- Modular was merged into JamomaCore only on 2013-03-17 (`e3287e8b`, folder `Modular/`), after the hub was
  removed. So no existing commit combines Core and Modular with the classic hub.
- The suite itself dates from 2011 (first commit 2011-01-02); its README names Jamoma 0.5.7.
- Licence: New BSD. Docs: `jamoma/JamomaDoc` tag `0.5.7.rc3`.

## 2. How 0.5.7 is built and loaded

- Five shared libraries: JamomaFoundation, JamomaDSP, JamomaGraph, JamomaAudioGraph, JamomaModular
  (`.dylib`, `.dll`); run-time **extensions** (`.ttdylib` / `.ttdll` / `.ttso`) loaded by
  `TTFoundationLoadExternalClasses()` (Foundation/library/source/TTFoundation.cpp).
- Extension search paths in 0.5.7: Mac: `TTFoundationInit(path)` + "/Extensions" if a path is given, else the
  host app bundle `Contents/Jamoma/Extensions`, else `/usr/local/jamoma/extensions` (system install!);
  Windows: `Program Files\Common Files\Jamoma\Extensions\` and `<Max.exe folder>\Jamoma\Extensions\`;
  Linux: `/usr/local/lib/jamoma/extensions`. None fits a Max 9 package → must be changed to a path relative
  to the library itself (`dladdr` / `GetModuleHandleEx`).
- Installer (umbrella `Tools/installer.rb`): Mac libs in `/usr/local/jamoma/lib`, extensions in
  `/usr/local/jamoma/extensions`; Windows DLLs in Max's `support`, extensions in Common Files; the Modular
  `Max/` folder copied to `Cycling '74/Jamoma`; plus PortAudio and libsndfile DLLs on Windows.
- Build description: one `.yml` per library/external (sources, includes, defines, libraries) read by Ruby
  scripts (`Shared/makemake.rb`, `jamomalib.rb`) that make Xcode / VS2008(2012) / Makefiles. The ymls are
  the best source for a CMake conversion. Relative paths assume the umbrella layout
  (`../../../Core/...` from `Modules/Modular/...`).
- All Modular and most Core ymls say `arch: "i386"`: 0.5.7 was built 32-bit only on Mac.
- `jamoma_init()` (Modular/library/source/Jamoma.cpp) calls `TTDSPInit()`, registers the RampLib classes,
  defines the `jcom.send/receive(~)` classes inside the `jcom.loader` binary (Max `objectfile` mapping), adds
  key commands; `jcom.loader` is loaded at Max start.
- Run-time extensions the needed Max objects instantiate: `dataspace` + units (Foundation
  `extensions/DataspaceLib`), `function` (DSP `extensions/FunctionLib`), `gain`, `limiter` (DSP
  `extensions/EffectsLib`), `crossfade` (DSP `extensions/Crossfade`), `ramp` (DSP `extensions/GeneratorLib`);
  RampLib (`AsyncRamp`, `NoneRamp`, `QueueRamp`, `SchedulerRamp`) is inside the Modular library.
- PortAudio is used only by the standalone audio engine (`TTAudioEngine`, `TTDSP.cpp` include,
  `TTAudioGraphInput/Output`): not needed in Max; leave out or add via vcpkg.
- libxml2 is needed (`jcom.hub.presets.cpp`: presets as XML; also cue files); libiconv only for it on
  Windows. Boost 1.46 is bundled (regex, filesystem, system as source; `unordered_map` header), used in
  TTRegex (a wrapper class), TTPath, TTAddress*, TTHash; TTDictionary already has a `std::unordered_map`
  branch.
- Audio objects needed already have Max 6's 64-bit `dsp64`: `jcom.in~`/`out~` (in `jcom.in.cpp` /
  `jcom.out.cpp` with `JCOM_IN_TILDE` / `JCOM_OUT_TILDE`), `jcom.meter~`, and the class wrapper
  (`Shared/max/TTClassWrapperMax.cpp`) used by `jcom.limiter~`. `jcom.send~/receive~` only have the old
  `dsp` (not used by the suite).

## 3. Linux probe (evidence, `port-tools/probe_linux.sh`, Debian 13, g++ 14.2, x86_64)

Reproduce: `port-tools/probe_linux.sh <workdir>` (1.5 min; needs the suite fork's Max SDK submodule).

- **Foundation**: all 35 sources + tests + bundled boost 1.46 sources compile and link as a 64-bit shared
  library after two small fixes: (1) `#if CLOCKS_PER_SEC == 1000000` fails on glibc (cast) → TTBase.h;
  (2) `std::hash<TTString>` used compiler internals (`__do_string_hash`, `std::_Hash_impl`) → portable
  `std::hash<std::string>` (TTString.h; only compiled with `TTFOUNDATION_EXPORTS`).
- **Static initialisation order**: linked in alphabetical order the library crashes at load
  (`TTAddressCache.cpp` globals use the symbol table of `TTSymbolTable.cpp` before it exists); linked in the
  yml's source order it works. The old Xcode order hid this. Must be fixed properly (construct on first use),
  because CMake / MSVC / ld order is not guaranteed.
- **Unit tests** (built into the library, normally run from Ruby; `port-tools/foundation_tests.cpp` runs
  them natively): string, symbol, value, interpolate pass; nodelib: 41 of 43 pass, 2 fail
  (`TTAddressItem`: "not named name ... or is empty", "not named instance ... or is not empty"; unknown if
  they failed in 2013 too); matrix/environment tests have other names or do not exist in 0.5.7. In all 312
  assertions pass, 2 fail.
- **Max side, syntax only against the current Max SDK (max-sdk-base, Max 9 era)** with stand-ins for
  `Carbon.h`, `mach/*.h`, the generated `TTModularVersion.h`, and two include-case fixes: **25 of 36 files
  compile**, incl. `jcom.hub`, `jcom.hub.internals`, `jcom.ui`, `jcom.ui.internals`, `jcom.init`,
  `jcom.loader`, `jcom.out`, send/receive, RampLib. Failing: `jcom.parameter` (52 errors), `jcom.in` (6),
  `jcom.cuemanager` (6), `jcom.return` (4), `jcom.remote` (4), `jcom.hub.autodoc` (2), and 1 each in
  `jcom.core`, `jcom.hub.presets` (libxml2 header), `jcom.meter~`, `jcom.oscroute`, `jcom.textslider`.
  Kinds: old type `Atom` (→ `t_atom`, 33×), file types `long*` → `t_fourcc*`, `method` callbacks called with
  arguments (today's SDK: `typedef void *(*method)(void *)`, changed for Apple Silicon; 7×), pointer/integer
  comparison, `notify_free`.
- **Real problem**: `jcom.in` (audio mute of a patcher algorithm) redefines Max's private `outlet`/`inlet`
  structs and walks the connections to send `setrock` to the patcher. Must be rewritten with the public
  patcher API (`jpatcher_get_firstline`, `jpatchline_get_box1/2`, ...).
- **DSP / Graph / AudioGraph**: all library files compile except the PortAudio ones; `jcom.limiter~`
  compiles; of the six `≈` externals 4 compile (`gain≈`, `info≈`, `limiter≈`, `offset≈`), `pack≈` 2 errors,
  `unpack≈` 1, `MaxAudioGraph.cpp` 4 (`Atom` etc.); `TTClassWrapperMax.cpp` 2 (`Atom`).
- Not visible to a compiler, must be reviewed: on Apple Silicon (arm64) a function called through a pointer
  of another type, and `object_method` with float/double arguments, misbehave at run time (104
  `object_method` calls in Modular); 64-bit Windows `long` is 32 bit: `TTPtrSizedInt` is `long` (still so in
  JamomaCore 2016!) → must become `intptr_t`; `TTInt32` is `long` on non-LP64 (fine on Win64, 32 bit).

## 4. Max 9 package (lessons from JamomaMax3, `docs/decisions/0001-shared-state.md` in the user's
JamomaMax3 workspace)

- All externals must share one copy of the framework state (symbol table, environment, node directory,
  hubs): shared libraries, not static linking. JamomaMax3 verified this on macOS (Max 9.2.2).
- macOS: rpath `@loader_path/../../../../support` (from `X.mxo/Contents/MacOS` to the package root);
  ad-hoc signing; universal arm64 + x86_64.
- Windows: JamomaMax3 copies its DLL next to every external (Windows looks beside the module) and relies on
  one mapping per DLL name; dynamic C runtime `/MD` for all; untested in Max on Windows. (Max is also said to
  search a package's `support` folder for DLLs: to verify.)
- Do not call into Max from static initialisers / `DllMain` (deadlock risk): init from `main`/class setup.
- Leak process-wide singletons instead of destroying them at exit.
- Two copies of a package in one Max process would split state silently.
- **Coexistence with JamomaMax3** (package `Jamoma`, objects `j.*`, library `jamoma_core`): no clash with
  `jcom.*` and `JamomaFoundation`; but Jamoma 0.6/1.0 binaries used the same library names
  (`JamomaFoundation`...). Recommendation: name ours `Jamoma057Foundation` etc. and the package `Jamoma057`.

## 5. Other assets found

- `<DATA>/DATA/DEV/git/freeverb_64bit` (v7b1/freeverb_64bit, 2018): a 64-bit `freeverb~` source for the
  demo's `jmod.Zfreeverb~`.
- Modular `Tests/integration/MaxMSP`: 27 old Max test patchers (`jcom.parameter.test`, `jcom.hub...`,
  `jcom.oscroute.test`, `jcom.init.test`, `jmod.moduleInitialization.test`, ...): ready-made tests for the
  user in Max 9.
- Later JamomaCore history has 64-bit work (2011-2015: dsp64, Win64 boost/libxml builds, "Find MaxAPI in
  Win64"): a guide, not a base (API differs from 0.5.7; `git log a3a4e3a2..upstream/master -i
  --grep='64.bit\|x64\|win64'`).

## 6. Blocker outside the code

GitHub macOS runners: since 2026-12-04 ~10:14 every `macos-latest` job of the user's repos (suite fork,
JamomaMax3, TapTools-Max) was cancelled after 15 min with "The job was not acquired by Runner of type hosted
even after multiple attempts / Due to capacity constraints, jobs targeting macOS arm64 runners may experience
longer queue times." No stuck runs found. Billing could not be read (gh token lacks `user` scope). To check:
the account's Actions billing/limits; or another label (`macos-15-intel`, `macos-14`); or a local Mac.

## 7. Plan (approved by the user 2026-12-09: "1. ok. 2. yes. 3. build for windows only please until I say build for macos, too.")

0. **Base**: branch `jamoma057` = Core rc3 `a3a4e3a2` with Modular rc3 `99c36245` merged in under
   `Modular/` (subtree merge, both histories kept; same folder as upstream's own 2013 merge). First commit
   changes nothing else, so every later change can be compared with the original.
1. **Build + Linux CI**: CMake from the ymls for the five libraries (renamed `Jamoma057*`), the needed
   extensions and externals; Linux job builds the libraries and runs the unit tests (regression net); Mac and
   Windows jobs build the package. Dependencies: libxml2 (macOS SDK; vcpkg on Windows); boost: keep the
   bundled 1.46 if it builds with clang and MSVC, else replace (TTRegex → `std::regex`, TTPath →
   `std::filesystem`, unordered_map → std).
2. **64-bit and modern-compiler fixes**: the probe's list (section 3), static-init order, `TTPtrSizedInt`,
   extension path from the library's own location, `jcom.in` mute via public API, then the arm64 review of
   `object_method` and function-pointer calls.
3. **Package Jamoma057**: externals, `jcom.loader` in `extensions/`, `support/` (libraries + extensions),
   Modular `Max/` content as patchers/help/interfaces (`.maxdefines`, `.maxdefaults`), the 27 test patchers.
4. **User tests in Max 9, in stages** (Windows first): (a) data objects + the old test patchers + one suite
   module; (b) GUI objects `jcom.ui`, `jcom.meter~`, `jcom.textslider`, audio `in~`/`out~`; (c) demos:
   `jcom.cuemanager` with `fx_routing_cuelist.txt`, `sur.*` modules with the AudioGraph `≈` objects (now that
   4 of 6 compile, porting them keeps Jamoma's modules unchanged), `freeverb~`, randdist macOS.

## 8. Progress log

- **2026-12-09, step 0 done**: merge `358ad4206`, tag `jamoma057-base` (pushed).
- **2026-12-09, step 1 started**: CMake (`CMakeLists.txt`, `cmake/`) builds `Jamoma057Foundation` (+ bundled
  Boost regex/filesystem/system); CTest runs `port-tools/check_tests.cmake` (failed assertions are read from
  stderr and compared with `port-tools/foundation_tests.known`). CI `.github/workflows/jamoma057.yml`:
  `windows-latest` (MSVC x64, artifact `Jamoma057-windows-x64`) + `ubuntu-latest`, **no macOS** (user rule).
  Run 48303034422: both green, same 2 known TTAddressItem failures on both.
- Fixes so far (each its own commit): static-init order of the address constants; clock helpers and
  `std::hash<TTString>`; MSVC: `std::unordered_map` instead of VS2008 `stdext::hash_map` (the old Windows
  branches in TTSymbolTable.cpp/TTHash.cpp were also broken), boost `path` from `char*`, `NOMINMAX`;
  Windows logging also to stderr (`OutputDebugString` only reaches a debugger).
- **Investigated 2026-12-09 (user asked):**
  - `stdext::hash_map`: not needed. Only TTSymbolTable.cpp and TTHash.cpp used it, in a Windows-only branch
    from VS2008 (removed from MSVC in VS2017, and the branch itself no longer compiled: `self`,
    `*newSymbol`). The Mac/Linux branch already used `std::unordered_map`, its standard successor; iteration
    order was never guaranteed by either, so nothing can depend on it. Nothing else in the tree uses it.
  - Windows `min`/`max` macros (from `windows.h`, included by TTBase.h): not needed, `NOMINMAX` is right.
    The only unqualified `min(`/`max(` calls (MaxAudioGraph.cpp, jcom.out.cpp) sit behind
    `using namespace std` (TTAudioGraph.h, jcom.list.h via Jamoma.h) with equal argument types, so they are
    `std::min`/`std::max`, the same as on the Mac. The macros only broke `std::numeric_limits<>::max()`.
    The Max SDK has its own `MIN`/`MAX` (upper case), unaffected.
  - The 2 TTAddressItem failures: test bug, not library bug. Every address level is a name item with its
    instance items below, the empty instance included (`listNameInstance`), so `/parent/name` finds the
    empty instance of `name`. Upstream corrected the test in 77e5acba9 and 49090967b (2013); ported.
    Now 314/314 assertions pass on Linux and Windows (CI run 48304547366); known list is empty.
- **2026-12-09, step 1 continued**: `Jamoma057DSP`, `Jamoma057Graph`, `Jamoma057AudioGraph` build (CMake in
  `cmake/DSP`, `cmake/Graph`, `cmake/AudioGraph`; Linux links with `--no-undefined` like Windows).
  - **Without the PortAudio audio engine** (`JAMOMA057_NO_AUDIO_ENGINE`, set PUBLIC by Jamoma057DSP): it
    leaves out `TTAudioEngine` (DSP) and `TTAudioGraphInput`/`Output` (AudioGraph). Checked: they only serve
    `dac≈`/`adc≈` (audio to/from the sound card outside Max), which 0.5.7 does not even ship as Max
    externals; nothing in Modular, the Max `≈` externals or the suite/demo patchers uses the engine. The
    suite needs `gain≈ info≈ limiter≈ offset≈ pack≈ unpack≈` (+ the demos' `mixer≈ op≈` ...), which pass
    audio through MSP. Benefit: no device scan in Max at load, no PortAudio/ASIO dependency.
  - Unit tests: `port-tools/unit_tests.cpp` (was foundation_tests.cpp) `foundation|audiograph CLASS...`;
    `cmake/tests` runs `foundation` (string symbol value interpolate nodelib: 314 assertions) and `dsp`
    (delay buffer samplematrix array: 49). `check_tests.cmake` gets the classes comma-separated (`-DARGS=`).
  - **Delay cubic interpolation**: the 0.5.7 test had no expected values for 1.8 samples ("I DON'T KNOW WHAT
    TO EXPECT"). 0.5.7 computes 4-point **Lagrange** (with 1/6 written 0.1666667); upstream later switched to
    Catmull-Rom (901271424, Octave values in 6d1a367bf). We keep 0.5.7's sound; the test now expects
    Lagrange exactly.
  - MSVC: `std::mem_fun_ref` (removed) → `std::mem_fn` + `<functional>` in 5 files (incl. AnalysisLib,
    FilterLib for later).
  - Lesson: build locally and check the result **before** committing (`if cmake --build ... | grep error`).
- **Open (CI run 48307189995)**: Linux green; Windows link error in Jamoma057Graph: `TTParameter.obj: unresolved
  __declspec(dllimport) TTParameter::vftable` → TTParameter is declared with an export macro that resolves to
  dllimport inside the Graph DLL (check TTParameter.h: probably TTDSP_EXPORT or TTGRAPH_EXPORT without
  `_DLL_EXPORT`); fix the macro, rebuild, push.
- Next: green Windows CI for the three libraries; then the Modular library (links MaxAPI: add `max-sdk-base`
  as submodule; Linux can only compile it, or link it with stubs), the extensions (DataspaceLib,
  FunctionLib, EffectsLib, Crossfade, GeneratorLib; run their built-in tests too), then the Max externals.
  libxml2 is only needed by `jcom.hub` (presets); the bundled `Foundation/library/libxml2/win32` is 32-bit:
  use vcpkg (x64-windows-static-md) or build from source.

- **2026-12-09 evening (after the reboot)**:
  - Windows: TTParameter export macro (TTGRAPH_EXPORT); extensions need TT_EFFECTS_LIB / TT_DATASPACE_LIB.
  - **Modular library** builds (Max SDK = submodule `max-sdk-base` c03a2922, same as the suite fork;
    Linux: compile check, Max symbols unresolved). `jamoma.def` reused minus 20 names 0.5.7 no longer defines.
  - **Extensions** DataspaceLib, FunctionLib, EffectsLib, Crossfade, GeneratorLib as `<Name>.ttdll/.ttso` in
    `support/`; Foundation now loads extensions **only from its own folder** (GetModuleHandleEx/dladdr).
    Test group `extensions` (23 classes) passes; known failures in `port-tools/known/extensions.known`
    (freehand test unfinished upstream #184; ramp one step ahead, kept for jcom.out~'s sound, upstream #185).
    Power function audio path fixed (upstream 25a7b5316).
  - **Windows-only bug found**: `setAttributeValue(name, "literal")` set a TTPtr on MSVC (/permissive)
    instead of a symbol (delay "cubic", array "gain", wavetable "linear" were never set on Windows).
    Fixed with a `const char*` overload in TTObject.h. Note: `TTValue("abc")` is a *boolean* on every
    compiler (unused in our code).
  - **26 Max externals** (19 jcom.* + jcom.limiter~ + 6 ≈; jcom.initialized is an abstraction) compile on
    Linux: `ext_main` entry points (old `main` now static), Atom→t_atom, callbacks through exact function
    types (`t_jcom_valuecallback` in jcom.core.h; unpack≈ audio.reset), t_fourcc/t_ptr_size, notify_free
    removed, jcom.in rewritten with the public patcher API (`in_send_to_algorithm_patchers`), libxml2 for
    jcom.hub (vcpkg x64-windows-static-md on Windows). Not yet built: the ~80 other 0.5.7 externals (the
    user may want them later: "build all" is one line per object in `cmake/externals`).
- Next: green Windows CI with externals; then step 3, package assembly (externals/, support/, the Modular
  `Max/` folder: patchers, help, abstractions such as jcom.initialized, .maxdefines), then the user's first
  test in Max 9 (Windows). Reuse the other workspaces' tools (§9).

- **2026-12-09, step 3 (package)**:
  - Windows CI of the externals: only two MSVC errors, `and` as operator (jcom.parameter.clip.cpp; MSVC
    knows the alternative tokens only with `/permissive-` or `<iso646.h>`) and the POSIX `uint`
    (jcom.pack≈) → `&&`, `unsigned int`. Elsewhere these words are only in comments.
  - `jcom.loader.mxe64` goes to the package's `extensions/` (Max runs these at launch, as 0.5.7 did).
  - `port-tools/make_package.py PACKAGE_DIR` adds everything around the binaries: `patchers/library`,
    `patchers/modules`, `patchers/documentation` (Modular/Max, old layout kept so relative references hold;
    878 files, ~31 MB, mostly module media), `help/` (the .maxhelp of each built external: 25, jcom.loader
    has none), `default-definitions/` (the two .maxdefines), `default-settings/` (eight .maxdefaults colour
    schemes), `package-info.json` (max_version_min 9.0, Windows x64), `License.txt`, `ReadMe.txt`. Left out:
    `Max/deprecated`, `object-palettes` (Max 5 format), `.maxref.yml` sources (reference pages later).
    CI runs it and lists every binary's DLL imports (dumpbin /dependents), the evidence for the DLL
    search question.
  - All 595 patchers in the package are UTF-8 JSON (Max 5+ format, no conversion needed). Absolute paths
    occur only as `bootpath` in Max's dependency cache (Max finds files by name; harmless) and as 6 `umenu`
    prefixes in tool patchers the suite does not use (Jamoma Builder, GenerateHTML, jmod.layout, jmod.vst~).
    The user asked to meet Max 9's way instead of relying on "harmless", then whether removing only
    `bootpath` is best practice. Survey of the Windows Max 9 install (read only): Max 9's own 3139 patchers
    and Cycling '74's packages (Max for the Visual Arts, RNBO Synth Building Blocks, MC Movement Studies)
    keep full caches, many with stale developer paths (`~/dev`, `/Applications`, `/Users/Shared/Max 7`);
    file entries always carry `bootpath` + `implicit`, externals only `name` + `type`. Data Knot (389 of 394
    patchers saved in Max 9) ships **no cache** (key absent, once `[ ]`). The cache records the last save
    (collectives, standalones, dependency lists), is not used for loading and is refilled on save.
    Decision: `make_package.py` **empties the cache** (`[ ]`, Max's own form) in the package copies of
    patchers and help (647 machine paths in 84 files; 490 files never had a cache) and clears absolute
    umenu prefixes. A cache without `bootpath` (the first attempt) is a shape Max never writes. The
    sources stay unchanged.
  - The suite's closure (`scripts/jamoma_closure.py` in the suite fork) is covered: its 27 jcom classes are
    the 26 externals plus `jcom.send`/`jcom.receive`, which are internal classes of Jamoma057Modular
    (`library/Internals`, registered by jamoma_init); 21 Jamoma patchers (4 components, degrade~, filter~,
    multidelay~, cueManager, sur.*) are in `patchers/`.
  - Windows CI then built all 26 externals; only the `thru` unit test failed on Windows (1 bad sample):
    the test filled only channel 0 and compared channel 1's uninitialized memory (TTMalloc16 does not
    clear; a NaN never equals itself). Test fixed (both channels filled); thru itself copies correctly.
  - First green Windows package (run 48317939103). DLL imports (CI step "DLLs each binary needs"):
    externals import only MaxAPI/MaxAudio/jitlib (Max), the VC++ runtime (VCRUNTIME140(_1), MSVCP140,
    api-ms-win-crt-*; installed on the user's Windows) and Jamoma057*.dll; jcom.hub has libxml2 linked in
    (extra import: bcrypt, a Windows DLL). **DLLs in `support/`**: Max 9 finds them. Evidence: FTM's
    `gbr.copy.mxe64` imports `ftmlib64.dll`, which exists only in `FTM/support/`, and FTM loads in the
    user's Max 9; spat5, MuBu, SuperVP, Sound Design Toolkit, ISF ship DLLs there too. The test runner
    `jamoma057_unit_tests.exe` is built into support/ (needs the DLLs beside it); make_package.py removes it.
  - Open for the first test: file names with `≈` (UTF-8) on Windows.

- **2026-12-09, first Max 9 test (Windows, Max 9.2.1): crash at launch.** Evidence: `Max.1.log` (jcom.loader
  loaded: "Jamoma (build rc3) Version 0.5.7", so **the DLLs in `support/` were found**), then Max restored a
  Crash Recovery workspace (suite patchers left open earlier) and crashed while creating its objects. Two
  minidumps (`AppData/Local/CrashDumps/Max.exe.<pid>.dmp`, `AppData/Roaming/Cycling '74/Logs/Max-<date>.dmp`),
  read on Linux with the Python package `minidump` (venv in the scratchpad) and the DLL's export table
  (`objdump -p`): access violation at `Jamoma057Foundation.dll+0x15c86` = `TTObject::getMessageNames`, read
  of NULL+0x10, called from `jcom.offset≈`'s class setup: `wrapAsMaxAudioGraph` instantiates `audio.offset`
  to query it and used the NULL without a check. Causes and fixes:
  - **Extensions missing**: `audio.offset` is in AudioGraph's **AudioGraphUtilityLib**; the limiter (jcom.limiter~,
    jcom.limiter≈, jcom.out~) creates `dcblock` from **FilterLib** and crashed even on Linux when created with a
    channel count; EffectsLib's pulsesub needs `operator` from **MathLib**. All three are built now (FilterLib had
    one include with the wrong case, `TTBandRejectButterworth2.h`). New `port-tools/class_closure.py` lists every
    class the built code creates by name (literal, TT("..."), kTTSym_* via TTSymbolCache.cpp) and where it is
    defined: nothing missing now (`audio.object` uses another macro, the dsp group creates it). New CTest group
    `classes` (`jamoma057_unit_tests audiograph --create ...`, one channel as the wrappers pass) creates the 13
    classes the externals request; Linux 4/4 groups pass.
  - **Wrappers**: MaxAudioGraph.cpp and maxGraph.cpp now report "Jamoma ClassWrapper failed to load ..." and return,
    as TTClassWrapperMax.cpp already did, instead of crashing Max.
  - `jcom.message`'s "class_attr_addattr: error, class jcom.message does not have attr priority" is harmless and
    original (CLASS_ATTR_ORDER for an attribute only jcom.parameter has).
  - **Global changes to Max** in `Jamoma.cpp` (jamoma_init) disabled (`#if 0`): `setmirrortoconsole` (gone in Max 9,
    error at every launch), `sortpatcherdictonsave` (default since Max 6; changes how every patcher is saved), and
    hard-coded single-key patcher commands. Survey (read only): Max 9's `resources/init/max-keycommands.txt` uses
    `x` for its key-command menu, which 0.5.7 set to "nothing"; packages define keys in `init/<pkg>-keycommands.txt`
    (bach B, dada D, odot O, cage C, ears E, ...). Jamoma's keys now come from the package file
    `init/jamoma057-keycommands.txt` (`port-tools/package/init`), only the free ones: J (jcom.), M (jmod.),
    I (jmod.input~), X (jmod.mapperContinuous); B, D, O and the x override are left out.
  - Also in the log, not ours: a `package-info.json` with a syntax error (`"min_version" : "10.11.x" "`) in another
    package; Jamoma 0.7.0 (`j.*`) loads beside Jamoma057 without conflict.

## 9. Knowledge from the user's other Max workspaces (read 2026-12-09; paths relative to `<DATA>/DATA/DEV/git`)

Use these before building tools of our own.

- **LitterPower** (`LitterPower/CLAUDE.md`, "What was done", "Constraints"): old C externals → Max 9 with
  CMake + `max-sdk-base`; `tools/check.py` compiles every unit on Linux with gcc options that catch what
  MSVC rejects (saves CI rounds); `tools/make_package.py` assembles the package (externals, `help`,
  `extras`, `misc`, `media`, `patchers`, `package-info.json`) and copies files loaded **by name** into
  folders on Max's search path; `tools/mxb2maxpat.py` (+ `mxb2txt.py`) converts Max 4 binary patchers;
  damaged help files happen (check they open as patchers, not text). GitHub Actions on Node 24:
  checkout v7, upload-artifact v7 (ours still v4 → Node 20 warning). Memories there: "builds are not
  tests", **Max.log on Windows is readable via the mounted drive — read it after the user's tests**,
  "refit patcher windows after edits", "investigate, then propose".
- **TapTools-Max** (`CLAUDE.md`, `REVIVAL.md` §10): package = repo root with `externals/`, `docs/`
  (`<name>.maxref.xml` reference pages), `help/` (`<name>.maxhelp`), generated `package-info.json`; ship
  binary + help + reference page together. §10.1: help files of 2013 had paths like
  `../../../../../Jamoma/Core/DSP/library/build/JamomaDSP.dylib` from a find-and-replace (check ours);
  dead links removed. Runtime tests in Max with Cycling '74's `max-test` (`runtime-tests/`,
  `make_maxtest.py`). `scripts/legacy-inventory/patch_tools.py` (`objects`, `wiring`).
- **JamomaMax3** (`docs/decisions/0001-shared-state.md`, `docs/conformance/README.md`): Max 9 package
  lessons (shared libraries, rpath, DLL beside externals, no init in DllMain) — already in §4.
  `scripts/run-maxtests.sh` runs the **old Jamoma integration tests** (`*.maxtest.maxpat`, max-test
  objects + `test.list.equals` from `JamomaIntegrationTests`) in Max 9 and reads max-test's results db;
  `scripts/check-help.sh` opens every help patcher and reports missing objects/load errors; unit test
  `package_references` checks that every bpatcher/js/picture a patcher loads is in the package. All
  macOS-only as written (`open`, macOS log path): for Windows they need a port (Max.log path on Windows,
  start Max.exe) — candidate tools for step 4 (user tests). 0.5.7 itself ships 27 test patchers (§7.3).
- **oldbus**: `externals/` CMake + Actions model (smooth-biquad~), user installs packages by hand.
- **Two open Windows questions, from JamomaMax3 (never tested in Max on Windows either, 2026-12-04)**:
  (1) does Max find the shared DLLs (Jamoma057*.dll) in the package's `support/` folder, or must they sit
  next to each external? JamomaMax3 put copies next to every external "on an unverified premise" and
  recommends testing the single-copy layout (DLLs only in `support/`) first. Our first user test answers
  it: externals in `externals/`, DLLs + extensions only in `support/`; fallback: copies, or `jcom.loader`
  calling `AddDllDirectory`. (2) `/MD` binaries need Microsoft's **Visual C++ Redistributable (x64)**
  (MSVCP140, VCRUNTIME140, VCRUNTIME140_1 in System32, new enough for the compiler); Max does not ship it.
- 0.5.7's Max side: `jcom.loader` went into Max's `extensions/` (loaded at launch; Max 9 packages have an
  `extensions/` folder too), `jcom.ui.maxdefines`/`jcom.textslider.maxdefines` into `default-definitions`,
  `Modular/Max/` (369 patchers, 203 help files, all JSON, no Max 4 binaries) into `Cycling '74/Jamoma`.
- **2026-12-09, jcom.send~ / jcom.receive~ (user asked: careful port)**: in 0.5.7 they never transmitted audio
  (the peer methods in jcom.in~/jcom.out~ were empty). Ported to dsp64 and the missing half implemented, see
  max9-review.md check 8 (commits `771cdec4f`, `a3b4b80aa`, `2ca9fc26a`). Local Linux build, format check,
  `-Wall -Wextra -Wshadow` on the changed files and 4/4 test groups pass; Max test pending (user).
- **2026-12-09, GUI objects and patchers (user asked)**: max9-review.md checks 9-11: jcom.out~ num_outputs
  storage, jcom.ui / jcom.meter~ / jcom.textslider fixes, jcom.js_systeminfo.js generated, new
  port-tools/check_patchers.py (the suite's 21 Jamoma patchers are clean against Max 9's object list).
- **2026-12-09 evening, all other externals (user asked: "build all the other externals, too and investigate
  ... so the code is working for MAX9")**: 105 externals and 9 more extensions build (Linux; Windows CI of
  `704c00444` and later). Details and commits: max9-review.md checks 12-14. Not built on purpose:
  jcom.audiounit≈ and jcom.plug.* (Mac-only), jcom.soundfile.player≈/recorder≈ (built since, see below).
- **2026-12-09 night, libsndfile (user: "please add libsndfile on Windows as DLLs in the package's support/
  folder")**: SoundfileLib and jcom.soundfile.player≈/recorder≈ build against vcpkg's `libsndfile:x64-windows`
  (DLLs with FLAC/ogg/vorbis/opus/mpg123/lame copied to `support/`, each port's copyright to
  `licenses/<port>.txt`, LGPL notice in ReadMe). Windows opens files with `sf_wchar_open` (UTF-8 path to
  UTF-16), so paths with umlauts work. Player zeroes the buffer tail at the end of the file. New ctest
  `soundfile` (round trip through a 24-bit WAV with a non-ASCII name). Commits `9bdf5f710`, `db8a32a27`,
  `0308a42fb`. The same day the branch history was rewritten with git-filter-repo (a local drive path in
  a note) and force-pushed, with the user's OK. Fixes after the first Windows run: MSVC C7744 (hex escape
  in the test's file name, `7a3b9f045`); vcpkg's build tools (pkgconf, yasm) were copied to support/, now
  `--host-triplet x64-windows-release` plus a CMake filter (`76728934c`). CI run 48386625889 green: support/
  has sndfile.dll + 11 codec DLLs (FLAC, FLAC++, ogg, vorbis, vorbisenc, vorbisfile, opus, mpg123, out123,
  syn123, libmp3lame), licenses/ 7 files. Afterwards (user's OK) the local backup branch, reflog entries and
  .git/filter-repo were deleted and `git gc --prune=now` run: no commit with the path is left locally.
- **2026-12-09 night, user test 2** (first-test-windows.md History). **Crash** opening the suite's demo: three
  minidumps, all `0xC0000374` (heap corruption, noticed in Max's allocator) on the same path umenu ->
  jcom.oscroute -> jcom.return `return_symbol` -> `return_list` -> hub. Disassembly of jcom.return.mxe64
  (`objdump -d`): `return_symbol` ends with a tail jump to `operator delete[]` on its list, which came from
  `sysmem_newptr`: two allocators, two heaps on Windows (`bac279dfe`). The same root cause was searched in the
  whole tree (`port-tools/check_alloc_pairs.py`: per file, allocation and free by variable name; plus memory
  the Max API allocates - atom_gettext, object_attr_getvalueof, getvalueof - and memory functions hand out -
  TTAtomsFromValue, param_convert_units, jamoma_patcher_getargs, TTMalloc16/TTFree16): it was the only
  free into the wrong heap. Found on the way: jcom.parameter's unit conversion leaked a sysmem block and
  read past the converted atoms (`7adcc7442`); new[]/delete and new/delete[] pairs (`da78932dc`). Other
  findings: jcom.message's attribute order named priority, which it lacks (`7adc7a5a0`); an Untitled hub
  looked for Untitled.xml (`7dd6aed0e`); jcom.soundfile.player≈'s filePath now takes a bare name and finds
  it in Max's search path (`3f9209f72`), so help files name Max 9's media by file name (`275c5cb1e`; user's
  rule: media by file name only, Max 9 default media); Max 5 picture names .pct/.pict -> Max 9's .png
  (`a44f19464`; Jamoma ships no PICT files); jcom.send~/receive~ help got the degrade~ module it addresses
  and moved to help/ (`68aca7ca6`). New tools: `port-tools/read_minidump.py`, `check_alloc_pairs.py`,
  `check_media_refs.py`, `max_file_index.py` (Max's file database: showed the suite's module folders are
  not on the search path). Open (user to decide): the suite's package layout; where
  jcom.soundfile.recorder≈'s help writes its file.
  New tools: `port-tools/add_ext_main.py`, `port-tools/externals_list.py` (what cmake/externals builds; used by
  check_methods.py and class_closure.py), CMake option JAMOMA057_WARNING_AUDIT. check_methods.py has four new
  checks (type list without 0, A_LONG with double, bang/int/... registered A_CANT, new method argc). Fixes that
  touch the suite: jcom.in~/jcom.out~ channel layout and bypass crash, jcom.hub type list and overlapping
  snprintf, jcom.return bang, jcom.parameter array clip, TTNodeDirectory depth limit, jcom.filter~ argc.
  Local: build, format check, warning audit (0 left), check_methods (0 errors), class_closure, ctest 4/4.
  Max test of the new externals pending (first-test-windows.md step 5d).
- **2026-12-10, user test 3 begun**: 5c ok (jcom.meter~ orientation, jcom.textslider reset). The user asked about
  the empty "prepend target" menu of the jcom.send~/receive~ help: in test 2 no module was open (bang lists the
  modules in `hash_modules`; fixed for test 3 by the help's /degrade~ module); also the umenu's left outlet (item
  number) went into "prepend target" (`3fdfa8bfc`). New check in check_patcher_structure.py (`3324e1843`). The
  open decisions of test 2 were decided by the user: suite package built by the suite fork's
  `scripts/make_package.py`; recorder help writes to the OS shared folder plus a save dialog. CI run 48432836458
  green; its package (only these two help files differ from the test 3 package, plus rebuilt binaries) is in
  build/ci-package/Jamoma057.
- **2026-12-10, user test 3, suite demo**: opens without a crash and without "error loading patcher". FTM objects
  fail with error 126: FTM's pthreadVC2.dll needs MSVCR100.dll (VC++ 2010 runtime, not installed); the user
  installs Microsoft's vcredist 2010 SP1 x64. New tool `port-tools/check_dll_deps.py` (imports followed
  through support/ folders, Max's resources/support and System32). Open: FTM "incomplete scope information"
  warning for two suite patchers (recheck after the runtime).
- **2026-12-10, user test 4**: FTM works after the VC++ 2010 runtime. Low-contrast module labels (Max 9 theme
  colour on jcom.ui's light grey): the package scripts give each label on jcom.ui the background behind it and
  black text if it had none (`port-tools/check_label_colors.py`, also in the suite's make_package.py; CI checks
  the built package). Package of CI run 48529653479 checked. Next: user test 5 (first-test-windows.md History).
- **2026-12-10, user test 5 (partly)**: suite package was not yet the new build (labels); demo samples in a folder of
  the user's own in the suite's patchers/ were missing from Max's file database, so `fmat import` failed. The
  suite's make_package.py got `--samples DIR` (into media/samples, collection names checked). Open: /mixpad
  "preset 0" messages (view/highlight), user's mixing result. Next: test 6 (first-test-windows.md History).
- **2026-12-11, user test 6**: windows off the screen on Windows (Mac rects at top 44, saved thispatcher window
  states) fixed in the package copies (`port-tools/check_windows.py`); theme-black controls get the 2014 light
  look through a package style (`port-tools/check_light_style.py`, user's choice A); jcom.hub `/module/reference`
  opens `<module>.maxref.xml` (was Max 5's `max html_ref`); the suite package gets reference pages and help
  files of its modules (suite `scripts/module_docs.py`). Windows on the caller's display (user's go): new
  external `jcom.place` beside every thispatcher that gets front (`port-tools/check_window_place.py`), the
  approach of the user's LitterPower fork (lp.mrsnorris front, works there). Next: test 7
  (first-test-windows.md History).
