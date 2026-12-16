#!/usr/bin/env python3
"""Is every built-in class test run? A class whose "test" message nobody calls is a test that never fails.

Usage:  check_class_tests.py [ROOT]      exit status 1 if a class with a test() is not listed in cmake/tests/CMakeLists.txt
        check_class_tests.py --self-test

Found 2026-12-16: 53 of 86 classes with a test were never run. The class name comes from the #defines thisTTClass and
thisTTClassName of its source. Classes whose test() holds no assertion are counted, not reported as a fault.
"""
import re
import sys
from pathlib import Path

PARTS = ('Foundation', 'DSP', 'Graph', 'AudioGraph', 'Modular')
TEST = re.compile(r'\b(\w+)::test\s*\(\s*TTValue')


def strip(code):
    return re.sub(r'/\*.*?\*/|//[^\n]*', '', code, flags=re.S)


def tests(sources):
    """{class: has assertions} and {class: registered name} from the texts of the source files."""
    found, names = {}, {}
    for code in map(strip, sources):
        for m in TEST.finditer(code):
            found[m[1]] = 'TTTestAssertion' in code
        c = re.search(r'#define\s+thisTTClass\s+(\w+)', code)
        n = re.search(r'#define\s+thisTTClassName\s+"([^"]+)"', code)
        if c and n:
            names[c[1]] = n[1]
        # DataspaceLib registers its classes without the #defines: GainDataspace = dataspace.gain
        names.update((d, 'dataspace.' + d[:-9].lower()) for d in re.findall(r'\b(\w+Dataspace)::test\b', code))
    return found, names


def missing(found, names, cmake):
    listed = set(re.sub(r'#[^\n]*', '', cmake).replace('(', ' ').replace(')', ' ').split())
    bad = []
    for c in sorted(found):
        if c not in names:
            bad.append(f'{c}: no thisTTClassName found')
        elif names[c] not in listed:
            bad.append(f'{names[c]} ({c}): its test is never run')
    return bad


def self_test():
    a = '#define thisTTClass TTA\n#define thisTTClassName "a.1"\n'
    t = 'TTErr TTA::test(TTValue& r)\n{ TTTestAssertion("x", 1, a, b); }'
    found, names = tests([a, t, '// TTErr TTB::test(TTValue& r)', 'TTErr GainDataspace::test(TTValue& r)', '#define thisTTClass TTC\n#define thisTTClassName "c"\n'])
    assert found == {'TTA': True, 'GainDataspace': False} and names['TTA'] == 'a.1'
    assert not missing(found, names, 'unit_test(x a.1 dataspace.gain)')
    assert len(missing(found, names, 'unit_test(x a.1)')) == 1
    assert missing(found, names, 'unit_test(x a.1.b)') and missing(found, names, 'unit_test(x) # a.1')
    assert missing({'TTZ': False}, names, 'a.1')
    print('self-test passed')


def main(args):
    if args == ['--self-test']:
        return self_test()
    if len(args) > 1 or args and args[0].startswith('-'):
        sys.exit(__doc__)
    root = Path(args[0]) if args else Path(__file__).resolve().parent.parent
    files = [f for p in PARTS for e in ('*.cpp', '*.h') for f in (root / p).rglob(e)]
    found, names = tests(f.read_text(errors='replace') for f in files)
    if not found:
        sys.exit(f'no class tests below {root}')
    bad = missing(found, names, (root / 'cmake/tests/CMakeLists.txt').read_text())
    for b in bad:
        print(b)
    print(f'{len(found)} classes with a test, {sum(not v for v in found.values())} of them without an assertion, {len(bad)} never run')
    sys.exit(bool(bad))


if __name__ == '__main__':
    main(sys.argv[1:])
