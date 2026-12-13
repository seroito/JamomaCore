#!/usr/bin/env python3
"""Repair single modules in the package copy (user test 10, 2026-12-13).

Usage:  fix_modules.py [--fix] PACKAGE_DIR     exit status 1 if something is (still) wrong
        fix_modules.py --self-test

jmod.input~, soundfile/transpose: the parameter has the range -12..12, but clipmode none, and its number box no
limits. Max's own sfplay~ wraps its read position only once per sample, so a speed longer than its buffer reads past
it: 275 semitones (speed 7.3 million) crashed Max. Now -64..64 semitones with clipmode both (user's choice), the
number box stops there too, and the module's reference page says so.
make_package.py runs --fix on the copies; the sources stay unchanged.
"""
import json
import os
import re
import sys

LIMIT = 64.
TRANSPOSE = re.compile(r'^(jcom\.parameter soundfile/transpose .*?)@range/bounds (\S+) (\S+) @range/clipmode (\w+)')
MODULE = os.path.join('audio', 'input~', 'jmod.input~')
PAGE = re.compile(r'(<td class="instructionName"> soundfile/transpose </td>.*?instructionRangeBounds"> )([^<]*?)'
                  r'( </td>.*?instructionRangeClipmode"> )(\w+)', re.S)


def transpose(p, fix):
    bad = []
    for b in (b['box'] for b in p['boxes']):
        m = TRANSPOSE.match(b.get('text', ''))
        if m and (float(m[2]), float(m[3]), m[4]) != (-LIMIT, LIMIT, 'both'):
            bad.append(f'soundfile/transpose is not limited: {m[2]} {m[3]} {m[4]}')
            if fix:
                b['text'] = TRANSPOSE.sub(rf'\1@range/bounds -{LIMIT:g}. {LIMIT:g}. @range/clipmode both', b['text'])
        if b.get('varname') == 'transpose_disp' and (b.get('minimum'), b.get('maximum')) != (-LIMIT, LIMIT):
            bad.append('the number box of soundfile/transpose has no limits')
            if fix:
                b['minimum'], b['maximum'] = -LIMIT, LIMIT
    return bad


def run(pkg, fix=False):
    base = os.path.join(pkg, 'patchers', 'modules', MODULE)
    with open(base + '.maxpat', encoding='utf-8') as f:
        data = json.load(f)
    p = data['patcher']
    texts = [b['box'] for b in p['boxes']]
    if not any(TRANSPOSE.match(b.get('text', '')) for b in texts) \
            or not any(b.get('varname') == 'transpose_disp' for b in texts):
        return ['jmod.input~: soundfile/transpose or its number box not found (the source changed)']
    bad = transpose(p, fix)
    if fix and bad:
        with open(base + '.maxpat', 'w', encoding='utf-8', newline='\n') as f:
            json.dump(data, f, indent='\t', ensure_ascii=False)
            f.write('\n')
    with open(base + '.html', encoding='utf-8') as f:
        page = f.read()
    new = PAGE.sub(rf'\g<1>-{LIMIT:g} {LIMIT:g}\g<3>both', page, count=1)
    if new != page:
        bad.append('the reference page of jmod.input~ shows another range')
        if fix:
            with open(base + '.html', 'w', encoding='utf-8', newline='\n') as f:
                f.write(new)
    return [f'jmod.input~: {x}' for x in bad]


def self_test():
    """Counter-test on a copy of the unchanged source: the three faults are found there and gone after the fix."""
    import shutil
    import tempfile
    root = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'Modular', 'Max', 'modules')
    errors = []
    with tempfile.TemporaryDirectory() as t:
        dst = os.path.join(t, 'patchers', 'modules', MODULE)
        os.makedirs(os.path.dirname(dst))
        for ext in ('.maxpat', '.html'):
            shutil.copy(os.path.join(root, MODULE) + ext, dst + ext)
        if len(run(t)) != 3:
            errors.append(f'source: {run(t)}')
        run(t, fix=True)
        if run(t):
            errors.append(f'after the fix: {run(t)}')
        with open(dst + '.maxpat', encoding='utf-8') as f:
            s = f.read()
        if '-64. 64. @range/clipmode both @dataspace time @dataspace/unit midi' not in s:
            errors.append('the rest of the parameter was changed')
    for e in errors:
        print('FAIL', e)
    print(f'self-test: {len(errors)} failed')
    return 1 if errors else 0


def main(argv):
    if argv == ['--self-test']:
        return self_test()
    fix = argv[:1] == ['--fix']
    argv = argv[1:] if fix else argv
    if len(argv) != 1 or argv[0].startswith('-') or not os.path.isdir(os.path.join(argv[0], 'patchers')):
        print(__doc__)
        return 2
    problems = run(argv[0], fix)
    if not fix:
        for x in problems:
            print(x)
    print(f'modules: {len(problems)} problems' + (' fixed' if fix else ''))
    return 1 if problems and not fix else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
