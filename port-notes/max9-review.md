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

1. **dsp64** in every audio external: done, all 0.5.7 audio objects have dsp64/perform64 (Max 6 code). The 32-bit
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
   audio. Two commits: (a) `6fe085f8a` dsp64/perform64 (`dsp_add64`), the peer methods looked up once with
   `object_getmethod()` and called with their real types (no varargs), target resolved again at every dsp64,
   channels clamped to 1..32 with a warning, receive~ writes every outlet; (b) `fe94e5b88` the missing half:
   jcom.in~ sums what jcom.send~ sends (`audioRemote`, allocated and cleared in dsp64) and mixes it into its
   `audioOut` in perform64 (so jcom.out~'s dry/bypass path includes it); jcom.out~ hands out its `audioOut`
   (after mix, gain, mute) with its length. Latency: same vector or one vector later, by the order of the objects
   in Max's DSP chain (fixed per compiled chain); all in the audio thread, no locks; unused it costs one flag
   test per vector. `check_methods.py` now also checks `Modular/library/Internals`. Test: the jcom.send~ help
   with `jmod.degrade~` open (first-test-windows.md step 5b). Seen on the way, not changed (pre-existing):
   jcom.in~/jcom.out~ count connected channels but index them positionally (a module with only its 2nd channel
   connected processes the wrong one), and jcom.out~'s bypass reads `in_object->audioOut` without a NULL check
   (a jcom.out~ without jcom.in~ in bypass would crash).

How to rerun: `python3 -I port-tools/check_methods.py`, `python3 -I port-tools/class_closure.py`,
`cmake -S . -B <tmp>/fmt -DJAMOMA057_FORMAT_CHECK=ON && cmake --build <tmp>/fmt` (Linux), and the MSVC warnings:
`gh api repos/seroito/JamomaCore/actions/jobs/<windows job id>/logs | grep -oE 'warning C[0-9]+' | sort | uniq -c`
(`gh run view --log` returned nothing for a finished job; the API works).
