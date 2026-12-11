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
