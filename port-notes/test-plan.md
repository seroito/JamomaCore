# Test plan: tests to add from other Jamoma versions (user's decision, 2026-12-11)

Survey of 2026-12-11; paths relative to `<DATA>/DATA/DEV/git`. Order decided by the user: 1 now, 2 after test 7,
3 later. Every added test needs a counter-test (it must fail on a broken state); nothing working is removed.

## 1. C++ unit tests for Foundation classes without tests (done 2026-12-11)

Done: port-tools/foundation_tests.cpp (ctest group "ported"); found and fixed TTDictionary::getKeys and the
TTString range constructor (first-test-windows.md History).

JamomaCore `origin/master` (Jamoma 1.0, 2017) has unit tests for classes that 0.5.7 also has but does not test:
`TTDictionary` (13 assertions there), `TTList` (2), `TTObject` (15), `TTRegex` (5)
(`Foundation/library/tests/*.test.cpp` in `origin/master`). Port them to the 0.5.7 API (TTObject, not
TTObjectBase), run in the `foundation` group of port-tools/unit_tests.cpp, CI on Linux (normal and ASan build).

## 2. Max tests on Windows with max-test (after test 7)

- Cycling '74's max-test package (free, MIT; `test.assert`, `test.terminate`, `test.master`, results in an sqlite
  database). Not installed in the user's Max 9 yet: the user installs it.
- Runner: JamomaMax3 `tools/maxtest/run_maxtests.py` (macOS: Launch Services, `/Applications` paths, UDP quit).
  For Windows: the user opens one driver patcher (or a runner started on Windows); Claude reads the result
  database from the Windows drive. JamomaMax3 `scripts/max-smoke.ps1` is a Windows starting point (untested there).
- Contents, in this order:
  a. 0.5.7's own 43 Max test patchers (`*/Tests/integration/MaxMSP/*.test.maxpat`: externals loading, help
     patchers with audio, jcom.average~, jcom.panorama~, jcom.trajectory≈). They need `jcom.test.assert.equal(.old)`,
     `jcom.test.sample~`, `jcom.test.start/finished/log`, which were never part of JamomaCore: rebuild them on
     max-test (small abstractions).
  b. JamomaMax3 `tests/integration/JamomaIntegrationTests/patchers/tests/Modular/` (75 folders, 204 tests pass on
     macOS there), translated from `j.*` to `jcom.*` and checked against 0.5.7 behaviour (not copied blindly):
     first `j.parameter` (types, range, ramp, queries) and `j.message` (the suite's most used objects), then
     `j.in/out`, `j.init`, `j.initialized`, `j.oscroute`, `j.send/receive`.
  c. Ideas from JamomaMax3 `tools/package/test_*.py` (package-info, references) where our checks lack them.

## 3. Filter reference values (later)

The filter tests of `origin/master` (halfband 3/5/9/33, Hilbert 9/33, mirror 5, mirror bandpass 10, SVF) compare
with values "calculated from this filter itself ... not necessarily to be trusted"; the SVF values grow without
bound. Not usable as they are: compute our own impulse responses from the documented coefficients (Python/numpy)
and compare 0.5.7's filters with them. Also look at the SVF default settings (unstable?).

Side finding: the TTAudioObjectArray `assign(sizeof(TTPtr), 0)` bug fixed here (c4573540a) is still in the old
upstream copy `JamomaMax/JamomaCore`; JamomaMax3 does not have it.

## 4. All tests of all Max projects run (user, 2026-12-16; in work)

Found by counting the tests that exist against the tests that run:

- **TapTools-Max:** CI built its 91 test programs on Windows and never ran them. The commit that added the tests (d853476, 2026-06-17)
  speaks of macOS only and gives no reason. Commit 229ad50 adds the step; a local Linux run (build/local-linux) is under way.
- **JamomaMax3:** PowerShell counted only the last of the Python tool tests (fixed, c9b2f3c). `tools/maxtest` (94 tests, pass on Linux) is not in CI:
  add it to ci.yml. To do: compare the files in core/tests with core/CMakeLists.txt.
- **LitterPower:** 28 test programs, 0 failed. **Suite:** run_checks.py finds every self-test itself. **oldbus:** two tool self-tests, no unit
  tests for smooth-biquad~.
- **JamomaCore:** 86 classes have a `test` message, 53 of them are not in cmake/tests/CMakeLists.txt. All 53 run without failure or crash, but only
  11 contain assertions; 42 are empty shells (2012), nearly all filters among them.
- **Need Max itself:** JamomaMax3 tests/integration, TapTools-Max runtime-tests, Jamoma */Tests/integration.

Done 2026-12-16 (late): the 53 class tests run in the ctest group "builtin"; `port-tools/check_class_tests.py` (CI) fails when a class test is not
listed. `filterTests` in port-tools/dsp_tests.cpp compares the filters with the textbook formulas (Butterworth 1 to 4, Linkwitz-Riley 2 and 4, bandpass,
bandreject, all allpasses, svf); on the old code 30 of its checks fail. TapTools-Max: 91 of 91 and its sound library's tests pass on Linux.

Two filter faults found by it and fixed:

1. `lowpass.butterworth.1` was too loud by 1/tan(pi f/sr), about 14 times (+23 dB) at 1000 Hz; the curve was right. Fixed as in origin/master
   (`mA0 = mRadians/(mK+mRadians)`; user's OK).
2. `svf` gave only infinity: since the renaming of 2010 (4117373a9, "couldn't test the filter") `tick()` multiplied with `mFrequency` (Hz) instead of
   the coefficient `mF`. Same fault in origin/master. Also: from resonance 10 up the damping was 0 or negative (growing without limit, range up to
   100): at least 0.005 now. Both are said in the help files and reference pages of jcom.filter~ and jcom.filter≈.

Leaks (2026-12-16): running the 53 class tests with AddressSanitizer showed that `filter` (jcom.filter≈) never freed its inner filter (also in
origin/master). The same kind of fault, searched everywhere: `trajectory` (inner object and one signal), and the callbacks of jcom.iter#, jcom.unpack# and the
wrapper of the ~ objects with a control outlet. All freed now, the callback after the object that calls it. Checks: ctest "every" (creates and deletes all 204
classes; the extremes test could not see it, its processes end with _exit), `check_releases.py` (the Max objects, by their sources; finds all five on the old code),
`leak_owners.py LOG` (who owns the leaks of a report).

Open: svf's coefficient stops at 0.25 (already before 2010), so every frequency above about 3500 Hz (at 44.1 kHz) sounds the same. The public formula it
comes from limits f/(2 sr) to 0.25, not the coefficient. Not changed; user to decide. Not yet compared with a formula: lowpass.1/.2/.4, onepole, highmidlowshelf,
halfband.*, mirror.*, hilbert.*.

Next: JamomaMax3 `tools/maxtest` into ci.yml; core/tests against its CMakeLists.txt.
