#!/usr/bin/env python3
"""Repair Jamoma's own help abstractions in the package copy (user test 9, 2026-12-13).

Usage:  fix_help.py [--fix] PACKAGE_DIR     exit status 1 if something is (still) wrong
        fix_help.py --self-test

1. Ramp addresses: jmod.attr_params.maxpat (14 module help files, e.g. "p controlling_jmod.degrade~") sends
   /x:/ramp/function/parameter powerValue 2.9, the form before 0.5.7. 0.5.7's jcom.parameter splits at the colons
   (param_handleProperty): /x:/ramp/function:/powerValue 2.9. The old form reaches Max as an unknown message with
   a word where a number is expected: "ramp/function/parameter: bad number", once per change, without effect.
2. Overlapping rows in jmod.attr_params.maxpat: its boxes get a clean grid. Its first 152 pixels stay the
   "Addressing attributes" part, as ten help files show only those.
3. The help title: jcom.maxhelpui cuts the "j" off ("com.ramp~"), as the old Jamoma logo was a "j"; the 0.5.7 ring
   is none, so the name is written in full, right of the ring.
make_package.py runs --fix on the copies; the sources stay unchanged.
"""
import copy
import json
import os
import re
import sys

ADDRESS = re.compile(r':/ramp/(function|drive)/parameter (\w+)')
# id: (x, y, width, height, text or None); presentation view of jmod.attr_params.maxpat
GRID = {
    'obj-12': (3, 30, 182, 17, None), 'obj-11': (188, 30, 182, 17, None),
    'obj-3': (3, 47, 41, 17, None), 'obj-4': (46, 47, 222, 17, None), 'obj-18': (270, 47, 100, 17, 'set the stepsize'),
    'obj-1': (3, 64, 41, 17, None), 'obj-2': (46, 64, 222, 17, None),
    'obj-8': (3, 81, 240, 17, None), 'obj-17': (3, 98, 260, 17, None), 'obj-16': (3, 115, 260, 17, None),
    'obj-7': (3, 132, 208, 17, None), 'obj-13': (213, 132, 157, 17, None),
    'obj-27': (107, 312, 17, 19, None), 'obj-35': (109, 186, 17, 19, None),
    'obj-34': (7, 267, 70, 19, None), 'obj-31': (78, 266, 20, 19, None), 'obj-32': (98, 267, 273, 17, None),
    'obj-38': (7, 336, 340, 19, None),
    'obj-43': (7, 357, 35, 19, None), 'obj-44': (43, 357, 250, 17, None),
    'obj-42': (294, 357, 18, 17, None), 'obj-41': (313, 357, 25, 17, None), 'obj-40': (339, 357, 32, 17, None),
    'obj-25': (105, 163, 260, 19, None), 'obj-45': (8, 227, 38, 19, None), 'obj-46': (48, 227, 322, 17, None),
}


def patchers(pkg):
    for sub in ('patchers', 'help', 'examples', 'extras'):
        for dp, _, fn in os.walk(os.path.join(pkg, sub)):
            for f in sorted(fn):
                if f.endswith(('.maxpat', '.maxhelp')):
                    yield os.path.join(dp, f)


def boxes(p):
    for b in p.get('boxes', []):
        yield b['box']
        if isinstance(b['box'].get('patcher'), dict):
            yield from boxes(b['box']['patcher'])


def addresses(p, fix):
    bad = []
    for b in boxes(p):
        t = b.get('text')
        if isinstance(t, str) and ADDRESS.search(t):
            bad.append(f'old ramp address: {t}')
            if fix:
                b['text'] = ADDRESS.sub(r':/ramp/\1:/\2', t)
    return bad


def grid(p, fix):
    bad = []
    mine = {b['box']['id']: b['box'] for b in p['boxes']}
    for i, (x, y, w, h, text) in GRID.items():
        b = mine[i]     # KeyError: the source changed, the grid must be looked at again
        if b.get('presentation_rect') != [x, y, w, h] or (text and b['text'] != text):
            bad.append(f'{i} is not at its place in the grid')
            if fix:
                b['presentation_rect'] = [x, y, w, h]
                if text:
                    b['text'] = text
    return bad


def overlaps(p):
    """Pairs of visible boxes with text that lie on each other by more than 2 pixels (presentation view)."""
    v = [b['box'] for b in p['boxes'] if b['box'].get('presentation') and b['box']['maxclass'] not in ('panel', 'inlet')]
    n = []
    for k, a in enumerate(v):
        for b in v[k + 1:]:
            r, q = a['presentation_rect'], b['presentation_rect']
            if (min(r[0] + r[2], q[0] + q[2]) - max(r[0], q[0]) > 2
                    and min(r[1] + r[3], q[1] + q[3]) - max(r[1], q[1]) > 2):
                n.append((a['id'], b['id']))
    return n


def title(p, fix):
    bad = []
    for b in boxes(p):
        t = b.get('text')
        if t == 'regexp j(.*)':
            bad.append('the help title loses its "j"')
            if fix:
                b['text'] = 'regexp (j.*)'
        elif isinstance(t, str) and 'script offsetfrom name logo 1 -2 -40' in t:
            bad.append('the help title would touch the ring')
            if fix:
                b['text'] = t.replace('logo 1 -2 -40', 'logo 1 2 -40')
        elif isinstance(t, str) and 'script offsetfrom description logo 1 -2 -20' in t:
            bad.append('the help description is not aligned with the title')
            if fix:
                b['text'] = t.replace('logo 1 -2 -20', 'logo 1 2 -20')
    return bad


def run(pkg, fix=False):
    problems = []
    for path in patchers(pkg):
        name = os.path.basename(path)
        with open(path, encoding='utf-8') as f:
            data = json.load(f)
        p = data.get('patcher', {})
        bad = addresses(p, fix)
        if name == 'jmod.attr_params.maxpat':
            if fix:         # the finished package has the larger layout of help_design.py: only overlaps count there
                bad += grid(p, fix)
            bad += [f'{a} and {b} overlap' for a, b in overlaps(p)]
        if name == 'jcom.maxhelpui.maxpat':
            bad += title(p, fix)
        problems += [f'{name}: {x}' for x in bad]
        if fix and bad:
            with open(path, 'w', encoding='utf-8', newline='\n') as f:
                json.dump(data, f, indent='\t', ensure_ascii=False)
                f.write('\n')
    return problems


def self_test():
    """Counter-test on the unchanged sources: each fault is found there and gone after the fix."""
    root = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'Modular', 'Max')
    errors = []

    def load(*path):
        with open(os.path.join(root, *path), encoding='utf-8') as f:
            return json.load(f)['patcher']
    p = load('documentation', 'jamoma-help', 'jmod.attr_params.maxpat')
    for what, old in (('addresses', addresses(p, True)), ('grid', grid(p, True))):
        if not old:
            errors.append(f'{what}: nothing found in the source')
    source = load('documentation', 'jamoma-help', 'jmod.attr_params.maxpat')
    if not overlaps(source):
        errors.append('overlaps: nothing found in the source')
    if addresses(p, False) or grid(p, False) or overlaps(p):
        errors.append(f'attr_params after the fix: {addresses(p, False)} {grid(p, False)} {overlaps(p)}')
    texts = [str(b.get('text')) for b in boxes(p)]
    for t in ('#1:/ramp/function:/powerValue $1', 'sprintf %s:/ramp/function:/symmetry %s', '#1:/ramp/drive:/granularity $1'):
        if t not in texts:
            errors.append(f'{t} missing after the fix')
    ui = load('library', 'components', 'maxhelpui', 'jcom.maxhelpui.maxpat')
    before = copy.deepcopy(ui)
    if len(title(ui, True)) != 3 or title(ui, False) or ui == before:
        errors.append('title')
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
    print(f'help abstractions: {len(problems)} problems' + (' fixed' if fix else ''))
    return 1 if problems and not fix else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
