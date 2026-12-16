#!/usr/bin/env python3
"""Does every object the code creates get released? What a Max object creates and never releases stays in memory until Max quits.

Usage:  check_releases.py [ROOT]     exit status 1 if a variable filled by TTObjectInstantiate is released nowhere in its folder
        check_releases.py --self-test

Reads the sources (comments left out); folders named source and includes count as one with the folder above. A release is TTObjectRelease,
TTObjectHandle or delete with the name. Found 2026-12-16: jcom.iter#, jcom.unpack# and the wrapper of the ~ objects never released their
callback. The libraries are also tested while running (ctest "every" with AddressSanitizer), the Max objects only here. KNOWN: released under another name.
"""
import os
import re
import sys

PARTS = ('Foundation', 'DSP', 'Graph', 'AudioGraph', 'Modular', 'Shared')
SKIP = re.compile(r'/tests?/|\.test\.|/build|AudioUnits|/ruby/|/puredata/|/fltk', re.I)
KNOWN = {
    ('DSP/extensions/TrajectoryLib', 'anAudioSignal'): 'put into mPhasorOutputSignals, freed by its releaseAll()',
    ('DSP/library', 'mActiveMatrix'): 'TTBuffer::chuckMatrix',
    ('DSP/library', 'mBecomingActiveMatrix'): 'TTBuffer::chuckMatrix',
    ('Foundation/library', 'C'): 'TTMatrix operators + and -: the result, belongs to the caller',
    ('Shared/max', 'returnValueCallback'): 'TTModularClassWrapperMax.cpp, code of a later Jamoma, not compiled (class_closure.py)',
}


def unreleased(code):
    code = re.sub(r'/\*.*?\*/|//[^\n]*', '', code, flags=re.S)
    made = {re.sub(r'.*(?:->|\.)', '', m[1]) for m in re.finditer(r'TTObjectInstantiate\s*\((?!\s*const\s)[^;{]*?&\s*((?:\w+(?:->|\.))*\w+)\s*(?:\[[^]]*\])?\s*,', code)}
    return sorted(v for v in made if not re.search(r'\b(?:TTObjectRelease|TTObjectHandle|delete)\b[^;]*\b' + v + r'\b', code))


def run(root):
    folders = {}
    for part in PARTS:
        for d, _, names in os.walk(os.path.join(root, part)):
            for n in names:
                path = os.path.relpath(os.path.join(d, n), root).replace(os.sep, '/')
                if n.endswith(('.c', '.cpp', '.h')) and not SKIP.search('/' + path):
                    folders.setdefault(re.sub(r'/(source|sources|includes)$', '', os.path.dirname(path)), []).append(path)
    if not folders:
        sys.exit(f'no sources below {root}')
    bad = []
    for d, paths in sorted(folders.items()):
        code = '\n'.join(open(os.path.join(root, p), errors='replace').read() for p in paths)
        bad += [f'{d}: {v} is created, but never released' for v in unreleased(code) if (d, v) not in KNOWN]
    return bad, len(folders)


def self_test():
    make = 'TTObjectInstantiate(TT("callback"), (TTObjectPtr*)&self->callback, kTTValNONE);'
    assert unreleased(make) == ['callback'] and unreleased(make + '// TTObjectRelease(&self->callback);') == ['callback']
    assert not unreleased(make + 'TTObjectRelease(&self->callback);') and not unreleased('/*' + make + '*/')
    assert unreleased('TTObjectInstantiate(n, &mP[0], 1); TTObjectRelease(&mQ[0]);') == ['mP']
    assert not unreleased('TTErr TTObjectInstantiate(const TTSymbol& className, TTObjectPtr* o) { f(); }')
    print('self-test passed')


def main(args):
    if args == ['--self-test']:
        return self_test()
    if len(args) > 1 or args and args[0].startswith('-'):
        sys.exit(__doc__)
    bad, n = run(args[0] if args else os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    for b in bad:
        print(b)
    print(f'{n} folders, {len(bad)} objects never released')
    sys.exit(bool(bad))


if __name__ == '__main__':
    main(sys.argv[1:])
