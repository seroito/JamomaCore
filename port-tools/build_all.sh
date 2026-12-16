#!/bin/bash
# Builds the permanent local build folders (build/local/NAME, see port-notes/restart-prompt.md step 5), runs their tests, then every CI
# check that runs here. One command before a push:   port-tools/build_all.sh [b bfmt bwin basan]      (run it in the background)
# Stops at the first build or test that fails: the code will change, so the later ones would be obsolete (user, 2026-12-16). The slow one
# is last. While working on a fix, build only what it touches (cmake --build build/local/basan --target jamoma057_unit_tests); all of it once at the end.
# Logs: build/local/logs/. b = normal, bfmt = format check, bwin = Windows with MinGW, basan = AddressSanitizer (memory errors, leaks).
cd "$(dirname "$0")/.." || exit 2
L=build/local/logs; mkdir -p $L
for d in "$@"; do case $d in -*) echo "unknown option $d"; exit 2;; esac; [ -d "build/local/$d" ] || { echo "no build/local/$d"; exit 2; }; done
stop() { echo "FAILED: $1 (stopped here)"; exit 1; }
for d in ${@:-b bfmt bwin basan}; do
	cmake build/local/$d > /dev/null 2>&1; cmake --build build/local/$d -j8 -- -k > $L/$d.log 2>&1; rc=$?; echo "== build $d: exit $rc  $(date +%T)"
	[ $rc = 0 ] || { grep -E 'error:|undefined|\*\*\*' $L/$d.log | head -6; stop "build $d"; }
	[ $d = b ] && python3 -I port-tools/class_members.py --write build/local/b/package/Jamoma057/support/jamoma057_unit_tests | tail -2
	case $d in b|basan)
		ctest --test-dir build/local/$d --output-on-failure > $L/ctest-$d.log 2>&1; rc=$?
		grep -E 'tests passed|tests failed|\*\*\*|SUMMARY: ' $L/ctest-$d.log | head; [ $rc = 0 ] || stop "tests $d";; esac
done
if [ -d build/local/bwin/package/Jamoma057 ]; then	# the package as CI assembles and checks it, with the MinGW binaries (2026-12-16: a missing help file was seen only there)
	echo "== package"; rm -rf build/local/trial-package; mkdir -p build/local/trial-package; cp -r build/local/bwin/package/Jamoma057 build/local/trial-package/
	for f in build/local/trial-package/Jamoma057/externals/*_jit.mxe64; do mv "$f" "${f%_jit.mxe64}%.mxe64"; done	# make cannot build a target with % in its name
	python3 -I port-tools/run_ci_checks.py --package build/local/trial-package/Jamoma057 > $L/package.log 2>&1; rc=$?; tail -4 $L/package.log; [ $rc = 0 ] || stop "package"
fi
echo "== CI checks"; python3 -I port-tools/run_ci_checks.py > $L/checks.log 2>&1; rc=$?; tail -4 $L/checks.log; [ $rc = 0 ] || stop "CI checks"
echo "ALL PASSED"
