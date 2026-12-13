#!/usr/bin/env python3
"""Number boxes in the help files show a meaningful value when a help opens (user's wish, test 10, 2026-12-13).

Usage:  help_defaults.py [--fix] PACKAGE_DIR    exit status 1 if a box is not in the table or lacks its value
        help_defaults.py --self-test

A number box is empty (0) after loading although the object behind it runs with another value: 382 boxes in Jamoma's
help files. The table port-tools/known/help_defaults.txt gives each one the value the object really has (module preset,
object argument, library default) or, where 0 is right or any value will do, the reason for none. --fix puts a hidden
"loadmess set VALUE" beside the box: the value is shown and nothing is sent. VALUE with "!" is sent: the jcom.array≈
and jcom.unpack≈ helps were silent at the library's gain 0, and pure calculation examples then show a result.
The check follows the cords: every visible number box that controls something and that nothing in the help sets must be
in the table. make_package.py runs --fix after help_design.py; hidden boxes do not change the layout.
"""
import collections
import json
import os
import re
import sys

TABLE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'known', 'help_defaults.txt')
CLICKED = ('message', 'button', 'number', 'flonum', 'toggle', 'umenu', 'dial', 'slider', 'radiogroup', 'textbutton',
           'multislider', 'jcom.textslider', 'jcom.numberslider', 'kslider', 'tab', 'pictslider')


def read_table(path=TABLE):
    out = {}
    with open(path, encoding='utf-8') as f:
        for n, line in enumerate(f, 1):
            if line.strip() and not line.startswith('#'):
                p = [x.strip() for x in line.rstrip('\n').split('|')]
                if len(p) != 5 or not p[4] or tuple(p[:3]) in out or not re.fullmatch(r'-|!?-?\d+(\.\d+)?', p[3]):
                    raise SystemExit(f'{path}:{n}: {line.strip()}')
                out[tuple(p[:3])] = p[3]
    return out


def walk(p, name=''):
    yield p, name
    for b in (b['box'] for b in p.get('boxes', [])):
        if isinstance(b.get('patcher'), dict) and b['maxclass'] != 'bpatcher':
            t = str(b.get('text', ''))
            yield from walk(b['patcher'], t[2:].strip() if t.startswith('p ') else name)


def controls(p):
    """Ids of the visible number boxes with a cord out that nothing sets without a click."""
    boxes = {b['box']['id']: b['box'] for b in p.get('boxes', [])}
    into, out = collections.defaultdict(list), set()
    for l in (l['patchline'] for l in p.get('lines', [])):
        into[l['destination'][0]].append(l['source'][0])
        out.add(l['source'][0])

    def live(i, seen=()):
        return any(s not in seen and (boxes[s]['maxclass'] not in CLICKED or live(s, seen + (i,)))
                   for s in into[i] if s in boxes)
    return [i for i, b in boxes.items() if b['maxclass'] in ('number', 'flonum') and i in out and not b.get('hidden')
            and not live(i)]


def message(value, cls):
    v = value.lstrip('!')
    if cls == 'flonum' and '.' not in v:
        v += '.'
    return f'loadmess {v}' if value[0] == '!' else f'loadmess set {v}'


def patcher(top, name, table, used, fix):
    bad = []
    for p, sub in walk(top):
        boxes = {b['box']['id']: b['box'] for b in p.get('boxes', [])}
        for i in controls(p):
            k = (name, sub, i)
            if k not in table:
                bad.append(f'{" > ".join(x for x in k if x)}: no start value in known/help_defaults.txt')
            elif table[k] != '-':
                bad.append(f'{" > ".join(x for x in k if x)}: no start value {table[k]}')
                if fix:
                    b = boxes[i]
                    r, new = b['patching_rect'], f'default-{i}'
                    p['boxes'].append({'box': {
                        'id': new, 'maxclass': 'newobj', 'text': message(table[k], b['maxclass']), 'hidden': 1,
                        'fontname': 'Arial', 'fontsize': 13.0, 'numinlets': 1, 'numoutlets': 1, 'outlettype': [''],
                        'patching_rect': [r[0], max(r[1] - 29.0, 0.0), 110.0, 23.0]}})
                    p.setdefault('lines', []).append(
                        {'patchline': {'source': [new, 0], 'destination': [i, 0], 'hidden': 1}})
        for (f, s, i), v in table.items():
            if (f, s) == (name, sub) and i in boxes:
                used.add((f, s, i))
                d = boxes.get(f'default-{i}')
                if d and (d['text'] != message(v, boxes[i]['maxclass']) if v != '-' else True):
                    bad.append(f'{f} > {i}: shows {d["text"]}, the table says {v}')
    return bad


def run(pkg, fix=False, table=None):
    table = read_table() if table is None else table
    bad, used = [], set()
    for sub in ('help', 'patchers', 'examples', 'extras'):
        for dp, _, fn in os.walk(os.path.join(pkg, sub)):
            for f in sorted(fn):
                if not f.endswith(('.maxhelp', '_params.maxpat')):
                    continue
                path = os.path.join(dp, f)
                with open(path, encoding='utf-8') as fh:
                    data = json.load(fh)
                name = f[:-len('.maxhelp')] if f.endswith('.maxhelp') else f
                new = patcher(data['patcher'], name, table, used, fix)
                if new and fix:
                    with open(path, 'w', encoding='utf-8', newline='\n') as fh:
                        json.dump(data, fh, indent='\t', ensure_ascii=False)
                        fh.write('\n')
                bad += new
    return bad + [f'{" > ".join(x for x in k if x)}: in the table, but not in the package' for k in table if k not in used]


def self_test():
    errors = []

    def box(i, cls, **kw):
        return {'box': dict({'id': i, 'maxclass': cls, 'patching_rect': [10.0, 10.0, 50.0, 23.0]}, **kw)}

    def cord(a, b):
        return {'patchline': {'source': [a, 0], 'destination': [b, 0]}}
    sub = {'boxes': [box('n', 'number'), box('m', 'message', text='size $1')], 'lines': [cord('n', 'm')]}
    p = {'boxes': [box('a', 'flonum'), box('b', 'number'), box('c', 'number'), box('d', 'number'), box('e', 'flonum', hidden=1),
                   box('m', 'message', text='gain $1'), box('x', 'message', text='3'), box('l', 'newobj', text='loadmess 4'),
                   box('s', 'newobj', text='p inner', patcher=sub)],
         'lines': [cord('a', 'm'), cord('b', 'm'), cord('x', 'b'), cord('c', 'm'), cord('l', 'c'), cord('e', 'm')]}
    table = {('h', '', 'a'): '!5', ('h', '', 'b'): '7', ('h', 'inner', 'n'): '-'}
    old = patcher(p, 'h', table, set(), False)
    if len(old) != 2:       # c is set at load, d controls nothing, e is hidden, n needs none
        errors.append(f'old state: {old}')
    if not any('no start value in' in x for x in patcher(p, 'h', {}, set(), False)):
        errors.append('a box outside the table is not found')
    patcher(p, 'h', table, set(), True)
    texts = [b['box'].get('text') for b in p['boxes'] if b['box']['id'].startswith('default-')]
    if texts != ['loadmess 5.', 'loadmess set 7'] or patcher(p, 'h', table, set(), False):
        errors.append(f'after the fix: {texts} {patcher(p, "h", table, set(), False)}')
    table['h', '', 'b'] = '8'
    if len(patcher(p, 'h', table, set(), False)) != 1:
        errors.append('a value that differs from the table is not found')
    if len(read_table()) < 300:
        errors.append('the table is too short')
    for e in errors:
        print('FAIL', e)
    print(f'self-test: {len(errors)} failed')
    return 1 if errors else 0


def main(argv):
    sys.stdout.reconfigure(errors='replace')
    if argv == ['--self-test']:
        return self_test()
    fix = argv[:1] == ['--fix']
    argv = argv[1:] if fix else argv
    if len(argv) != 1 or argv[0].startswith('-') or not os.path.isdir(os.path.join(argv[0], 'patchers')):
        print(__doc__)
        return 2
    bad = run(argv[0], fix)
    if not fix:
        for x in bad[:60]:
            print(x)
    print(f'help number boxes: {len(bad)} ' + ('start values set' if fix else 'problems'))
    return 1 if bad and not fix else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
