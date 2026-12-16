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

Two filter faults, found by comparing spectra with the textbook formulas (both still to be told to the user, then fixed):

1. `lowpass.butterworth.1` is too loud by 1/tan(pi f/sr), about 14 times (+23 dB) at 1000 Hz; the shape of the curve is right.
   TTLowpassButterworth1.cpp has `mA0 = mK/(mK+mRadians)`; origin/master has `mRadians/(mK+mRadians)`: take that. Reached through the filter
   menu of jcom.filter~ and jcom.filter≈; no fixed use in a module or the suite found so far.
2. `svf` with its defaults (1000 Hz, resonance 1) grows without limit (1e300). Same code in origin/master. Calculated by hand from the formulas,
   the defaults give F = 0.071 and damping 0.875, which should be stable, so the cause is probably not the formula itself but which values
   the object really has (not proven: look at the order of the setters and their start values first). TapTools-Max svf.h is another algorithm
   (Simper), only good for comparison.

Next: fix 1 and 2; assertions in `filterTests` (port-tools/dsp_tests.cpp), each failing on the old code; a ctest group for the 53 classes; a script
with --self-test, in CI, that fails when a class with a `test` message is not run (first version: build/local/test-audit/tc.py).
