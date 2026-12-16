#!/usr/bin/env python3
"""Repair single modules in the package copy (user test 10, 2026-12-13).

Usage:  fix_modules.py [--fix] PACKAGE_DIR     exit status 1 if something is (still) wrong
        fix_modules.py --self-test

jmod.input~, soundfile/transpose: the parameter has the range -12..12, but clipmode none, and its number box no
limits. Max's own sfplay~ wraps its read position only once per sample, so a speed longer than its buffer reads past
it: 275 semitones (speed 7.3 million) crashed Max. Now -64..64 semitones with clipmode both (user's choice), the
number box stops there too, and the module's reference page says so.

jalg.echo~, jalg.multidelay~, jalg.spectralShift~: their limiter sits in the feedback path. Until 2026-12-13
jcom.limiter~ never looked ahead and so had no delay; now it has one of lookahead samples (100 by default = 2.3 ms),
which would add up with every repeat. @lookahead 1 keeps their delay times.
User test 11 (2026-12-15): creating a jmod.output~ also opened its subpatcher "Sound_processing": the authors saved the
module while that window was open ("visible" : 1), and Max opens it again with every new instance. No subpatcher of a
module is saved open now (help and example patchers open theirs on purpose and stay).
jcom.userLibPath (jmod.layout: folder menu "user lib"; Jamoma Builder): an abstraction of Jamoma's separate UserLib that
was never in JamomaCore; it gives the path of the UserLib folder. Added to the package beside jcom.jamomaPath, made of
that and the authors' own "sprintf %sUserLib", which still lies unconnected beside it in jmod.layout.
make_package.py runs --fix on the copies; the sources stay unchanged.
"""
import json
import os
import re
import sys

LIMIT = 64.
FEEDBACK = ('echo~', 'multidelay~', 'spectralShift~')
LIMITER = re.compile(r'^jcom\.limiter~(?=\s|$)(?!.*@lookahead)')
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


def limiters(pkg, fix):
    bad = []
    for m in FEEDBACK:
        path = os.path.join(pkg, 'patchers', 'modules', 'audio', m, f'jalg.{m}.maxpat')
        with open(path, encoding='utf-8') as f:
            data = json.load(f)
        boxes = [b['box'] for b in data['patcher']['boxes'] if b['box'].get('text', '').startswith('jcom.limiter~')]
        if not boxes:
            bad.append(f'jalg.{m}: no jcom.limiter~ found (the source changed)')
        old = [b for b in boxes if LIMITER.match(b['text'])]
        if old:
            bad.append(f'jalg.{m}: the limiter in the feedback path delays every repeat')
        if old and fix:
            for b in old:
                b['text'] += ' @lookahead 1'
            with open(path, 'w', encoding='utf-8', newline='\n') as f:
                json.dump(data, f, indent='\t', ensure_ascii=False)
                f.write('\n')
    return bad


def opened(p, fix, name=''):
    """Subpatchers saved with an open window."""
    bad = []
    for b in (b['box'] for b in p.get('boxes', [])):
        q = b.get('patcher')
        if isinstance(q, dict):
            if q.get('visible'):
                bad.append(f'the window of "{b.get("text", b["maxclass"])}" opens with every instance')
                if fix:
                    del q['visible']
            bad += opened(q, fix)
    return bad


def open_windows(pkg, fix):
    bad = []
    for dp, _, fn in os.walk(os.path.join(pkg, 'patchers', 'modules')):
        for n in sorted(x for x in fn if x.endswith('.maxpat')):
            path = os.path.join(dp, n)
            with open(path, encoding='utf-8') as f:
                data = json.load(f)
            found = opened(data['patcher'], fix)
            bad += [f'{n}: {x}' for x in found]
            if found and fix:
                with open(path, 'w', encoding='utf-8', newline='\n') as f:
                    json.dump(data, f, indent='\t', ensure_ascii=False)
                    f.write('\n')
    return bad


def user_lib_path(pkg, fix):
    """The missing abstraction jcom.userLibPath, and jmod.layout's spelling of its name."""
    bad = []
    path = os.path.join(pkg, 'patchers', 'library', 'components', 'jamomaPath', 'jcom.userLibPath.maxpat')
    if not os.path.isfile(path):
        bad.append('jcom.userLibPath (jmod.layout, Jamoma Builder) does not exist')
        if fix:
            def box(i, cls, text, x, y, w, n_in, n_out):
                b = {'id': f'obj-{i}', 'maxclass': cls, 'fontname': 'Verdana', 'fontsize': 10.0, 'numinlets': n_in,
                     'numoutlets': n_out, 'patching_rect': [x, y, w, 25.0 if cls in ('inlet', 'outlet') else 19.0]}
                if n_out:
                    b['outlettype'] = [''] * n_out
                if text:
                    b['text'] = text
                return {'box': b}
            boxes = [box(1, 'comment', 'reports the path of the UserLib folder beside modules/', 60., 20., 320., 1, 0),
                     box(2, 'inlet', '', 20., 20., 25., 0, 1), box(3, 'newobj', 't b', 20., 60., 32., 1, 1),
                     box(4, 'newobj', 'jcom.jamomaPath', 20., 90., 105., 1, 1),
                     box(5, 'newobj', 'sprintf %sUserLib', 20., 120., 110., 1, 1),
                     box(6, 'newobj', 'tosymbol', 20., 150., 60., 1, 1), box(7, 'outlet', '', 20., 185., 25., 1, 0)]
            lines = [{'patchline': {'source': [f'obj-{a}', 0], 'destination': [f'obj-{a + 1}', 0]}} for a in range(2, 7)]
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, 'w', encoding='utf-8', newline='\n') as f:
                json.dump({'patcher': {'fileversion': 1, 'rect': [180., 228., 420., 250.], 'default_fontname': 'Verdana',
                                       'default_fontsize': 10., 'boxes': boxes, 'lines': lines}}, f, indent='\t')
                f.write('\n')
    layout = os.path.join(pkg, 'patchers', 'modules', 'control', 'layout', 'jmod.layout.maxpat')
    with open(layout, encoding='utf-8') as f:
        s = f.read()
    if '"jcom.userlibpath"' in s:
        bad.append('jmod.layout: jcom.userlibpath is jcom.userLibPath')
        if fix:
            with open(layout, 'w', encoding='utf-8', newline='\n') as f:
                f.write(s.replace('"jcom.userlibpath"', '"jcom.userLibPath"'))
    return bad


def run(pkg, fix=False):
    return limiters(pkg, fix) + input_module(pkg, fix) + open_windows(pkg, fix) + user_lib_path(pkg, fix)


def input_module(pkg, fix):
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
    """Counter-test on a copy of the unchanged source: the faults are found there and gone after the fix."""
    import shutil
    import tempfile
    root = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'Modular', 'Max', 'modules')
    errors = []
    with tempfile.TemporaryDirectory() as t:
        dst = os.path.join(t, 'patchers', 'modules', MODULE)
        os.makedirs(os.path.dirname(dst))
        for ext in ('.maxpat', '.html'):
            shutil.copy(os.path.join(root, MODULE) + ext, dst + ext)
        for m in FEEDBACK:
            sub = os.path.join('audio', m, f'jalg.{m}.maxpat')
            os.makedirs(os.path.join(t, 'patchers', 'modules', 'audio', m))
            shutil.copy(os.path.join(root, sub), os.path.join(t, 'patchers', 'modules', sub))
        out = os.path.join('audio', 'output~', 'jmod.output~.maxpat')
        os.makedirs(os.path.join(t, 'patchers', 'modules', os.path.dirname(out)))
        shutil.copy(os.path.join(root, out), os.path.join(t, 'patchers', 'modules', out))
        out = os.path.join('control', 'layout', 'jmod.layout.maxpat')
        os.makedirs(os.path.join(t, 'patchers', 'modules', os.path.dirname(out)))
        shutil.copy(os.path.join(root, out), os.path.join(t, 'patchers', 'modules', out))
        if len(run(t)) != 9 or not any('userLibPath' in x for x in run(t)) or not any('Sound_processing' in x for x in run(t)):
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
    sys.stdout.reconfigure(errors='replace')   # Windows console: names with ≈
    sys.exit(main(sys.argv[1:]))
