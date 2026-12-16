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
User test 10 (2026-12-13):
4. Send/receive names: 13 groups of help files shared a name ("r incoming", "r cmd", "r jmod.op%.cmd" ...), so a
   control in one open help also reached the module of another. Every shared name gets its help file's own name.
5. Controls without effect, proven with every version of module and help since 2005: names the module renamed or never
   had (NAMES), panpot~ and edge% without a receive, fluoride%'s rows copied from the wake% help (DEAD: hidden).
   Every "/name $1" a module help sends must be a parameter or message of a module in that help.
6. simpleRecorder~ example: the second audio channel. jcom.ramp~ help: "stop", cords clear of the 0.7 box.
7. Hint in the help of the 20 modules whose default preset starts muted with gain 0 (the authors' quiet start, 2012;
   the presets stay as they are): the user took the silence for a fault.
8. Headers (reference page audit, 2026-12-13): five helps copied from jcom.op#'s still said "jcom.op#", so their
   reference link opened the wrong page; jcom.pulsesub≈ had no description. Texts: reference_texts.py.
9. jcom.stencil% help, copied from jcom.gain%'s in 2011 with "gain" replaced by "stencil": its number box sends
   "stencil", which no version of the object had (hidden), @stencil in five boxes, and the text "astencilst".
10. jcom.spat≈ help: spat.snap in the menu, messages for positions and gains, the parameter rolloff instead of
   "dummyTest" (a placeholder without a function).
User test 11 (2026-12-15):
11. Controls without effect were only hidden (5. and 9.); their hidden loadmess still sent "stencil" to jcom.stencil%
   ("doesn't understand"). Their cords are gone now, too.
12. Beside the hint of 7.: a mute toggle and a gain number box that work on the module (the user looked for them).
13. Helps with the wrong content, without sound or with an object that never existed: help_contents.py. Every jcom
   help file must contain the object it describes, under the object's own name (RENAME; OWN: the ones that show it another way).
14. jcom.filter~ and jcom.filter≈ help: what changed in the filters lowpass.butterworth.1 and svf (2026-12-16, LEVELS).
make_package.py runs --fix on the copies; the sources stay unchanged.
"""
import copy
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import help_contents  # noqa: E402
import reference_texts as TX  # noqa: E402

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

SEND = re.compile(r'^(s|r|send|receive) (\S+)$')
BUS = {'jcom.post'}         # the real channel of the jcom.post abstraction, not a help file's own name
NAMES = {                   # help file: {name in the help: name in the module}
    'jmod.chromakey%.maxhelp': {'/alpha': '/chromakey/alphaignore', '/maxkey': '/chromakey/maxkey',      # renamed
                                '/minkey': '/chromakey/minkey', '/fade': '/chromakey/fade',             # 2009-09-03
                                '/tolerance': '/chromakey/tolerance'},
    'jmod.edge%.maxhelp': {'/threshold': '/thresh'},                    # right until 2009-06-29
    'jmod.motion2%.maxhelp': {'/edge_thresh': '/edge/threshold', '/algorithm': '/edge/algorithm'},    # wrong since the first version, 2008
    'jmod.fluoride%.maxhelp': {'/normalize': '/mode'},                  # /normalize was jmod.wake%'s
    'jmod.sur.ambi.adjust~.maxhelp': {'/mute': '/audio/mute', '/save_settings': '/preset/write',
                                      '/load_settings': '/preset/read', '/restore_defaults': '/preset/default'},
}
CLASS = {'jcom.pulsesub≈': 'pulsesub'}
WEIGHTS = {'obj-30': ('obj-31', 'omni'), 'obj-28': ('obj-29', 'first order'),    # jmod.sur.ambi.adjust~ help:
           'obj-26': ('obj-27', 'second order'), 'obj-24': ('obj-25', 'third order')}   # (number box, label)
DEAD = {'jmod.fluoride%.maxhelp': ('obj-5', 'obj-20', 'obj-4', 'obj-21'),       # /gain and /bleed: jmod.wake%'s too
        'jcom.stencil%.maxhelp': ('obj-4', 'obj-21', 'obj-29')}
TEXTS = {'jcom.stencil%.maxhelp': [
    (re.compile(r' @stencil 0\.5$'), ''),
    (re.compile(r'^The jit\.simple object multiplies a constant astencilst.*', re.S),
     'Each cell becomes the average of four neighbours at the distance stepSize. jit.avg4 beside it does the same.')],
    'jcom.spat≈.maxhelp': [
    (re.compile(r'^((?:set|get)FunctionParameter) dummyTest'), r'\1 rolloff'),
    (re.compile(r'^Note: the number of inputs will be over-ridden.*', re.S),
     'spat.thru follows the number of channels at the input. The other methods use sourceCount: further channels are silent.'),
    (re.compile(r'^This is not true of the number of outputs\..*', re.S),
     'The number of outputs is always the attribute destinationCount. It can change while the sound plays.')]}
MENU = {'jcom.spat≈.maxhelp': ('obj-1', ['spat.thru', ',', 'spat.matrix', ',', 'spat.dbap', ',', 'spat.snap'])}
PLACEHOLDER = ('jmod._template~.maxhelp', 'jmod._template.maxhelp')     # names to be replaced by the module's author
LEVELS = ('Changed in 0.5.7 for Max 9: lowpass.butterworth.1 was much too loud (23 dB at 1000 Hz, more at lower frequencies) and now has the '
          'level of the other filters; raise the gain after it if an old patch needs the old level. svf gave no usable sound before and works now; '
          'its q goes up to 10, higher values act like 10.')
ADD = {
    'jcom.filter~.maxhelp': ((('fix-levels', 'comment', LEVELS, (45.0, 385.0, 400.0, 67.0), 0),), ()),
    'jcom.filter≈.maxhelp': ((('fix-levels', 'comment', LEVELS, (126.0, 590.0, 400.0, 67.0), 0),), ()),                     # file: (boxes, cords), in the sources' coordinates (help_design.py runs afterwards)
    'jmod.panpot~.maxhelp': ([('fix-r', 'newobj', 'r jmod.panpot~.cmd', [60.0, 240.0, 134.0, 19.0], 0)],
                             [('fix-r', 0, 'obj-3', 0, 0)]),
    'jmod.edge%.maxhelp': ([('fix-r', 'newobj', 'r jmod.edge%.cmd', [290.0, 150.0, 110.0, 19.0], 1)],
                           [('fix-r', 0, 'obj-17', 0, 1), ('obj-19', 0, 'obj-8', 0, 1)]),
    'simpleRecorder~.maxpat': ([], [('obj-3', 2, 'obj-2', 2, 0)]),
    'jcom.ramp~.maxhelp': ([('fix-stop', 'message', 'stop', [12.0, 160.0, 32.0, 17.0], 0)],
                           [('fix-stop', 0, 'obj-8', 0, 0)]),
    'jcom.spat≈.maxhelp': ([
        ('fix-c1', 'comment', 'spat.dbap and spat.snap: positions, x y z for each', [575.0, 95.0, 300.0, 19.0], 0),
        ('fix-dest', 'message', 'destinationPositions 0. 1. 0. 0.7 0.7 0. 1. 0. 0. 0.7 -0.7 0. 0. -1. 0. -0.7 -0.7 0. -1. 0. 0. -0.7 '
         '0.7 0.', [560.0, 120.0, 300.0, 43.0], 0),
        ('fix-src', 'message', 'sourcePositions 0. 0.9 0. 0.6 -0.2 0.', [560.0, 175.0, 230.0, 17.0], 0),
        ('fix-c2', 'comment', 'spat.matrix: source, loudspeaker (both from 0), gain', [575.0, 215.0, 300.0, 19.0], 0),
        ('fix-lin', 'message', 'setLinearGain 0 3 0.5', [560.0, 240.0, 130.0, 17.0], 0),
        ('fix-db', 'message', 'setGain 1 5 -6.', [560.0, 265.0, 100.0, 17.0], 0),
        ('fix-clear', 'message', 'clear', [560.0, 290.0, 40.0, 17.0], 0),
        ('fix-s', 'newobj', 's jcom.spat≈.cmd', [560.0, 325.0, 110.0, 19.0], 0),
        ('fix-r', 'newobj', 'r jcom.spat≈.cmd', [55.0, 425.0, 110.0, 19.0], 0)],
        [('fix-r', 0, 'obj-2', 0, 0)] + [(i, 0, 'fix-s', 0, 0) for i in ('fix-dest', 'fix-src', 'fix-lin', 'fix-db', 'fix-clear')]),
}
MOVE = {'jcom.ramp~.maxhelp': {'obj-4': 64.0, 'obj-3': 100.0, 'obj-2': 180.0}}       # x, the user's own arrangement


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


def own_name(name, help_file):
    """The name a shared send/receive name gets in one help file."""
    base = help_file[:-len('.maxhelp')]
    return f'{base}.cmd' if name == 'cmd' or name.endswith('.cmd') else f'{base}.{name}'


def shared(files):
    """{name: help files} of the send/receive names more than one help file uses. files = {help file: patcher}."""
    uses = {}
    for f, p in files.items():
        for b in boxes(p):
            m = SEND.match(b.get('text', '')) if b.get('maxclass') == 'newobj' else None
            if m and m[2] not in BUS and '#' not in m[2]:
                uses.setdefault(m[2], set()).add(f)
    return {n: sorted(f) for n, f in uses.items() if len(f) > 1}


def sends(p, name, names, fix):
    bad = []
    for b in boxes(p):
        m = SEND.match(b.get('text', '')) if b.get('maxclass') == 'newobj' else None
        if m and name in names.get(m[2], ()):
            bad.append(f'"{b["text"]}" also reaches {", ".join(x for x in names[m[2]] if x != name)}')
            if fix:
                b['text'] = f'{m[1]} {own_name(m[2], name)}'
    return bad


def controls(p, name, fix):
    bad = []
    for b in boxes(p):
        t = b.get('text')
        if b.get('maxclass') == 'message' and isinstance(t, str) and t.split(' ')[0] in NAMES.get(name, {}):
            bad.append(f'the module does not know {t}')
            if fix:
                a = t.split(' ')[0]
                b['text'] = NAMES[name][a] + t[len(a):]
    mine = {b['box']['id']: b['box'] for b in p['boxes']}
    for i in DEAD.get(name, ()):
        cords = [l for l in p['lines'] if i in (l['patchline']['source'][0], l['patchline']['destination'][0])]
        if not mine[i].get('hidden') or cords:
            bad.append(f'{i} {mine[i].get("text", "")}: no such parameter in any version of the module')
            if fix:
                mine[i]['hidden'] = 1
                p['lines'] = [l for l in p['lines'] if l not in cords]
    return bad


def texts(p, name, fix):
    bad = []
    for b in boxes(p):
        t = b.get('text')
        for rx, new in TEXTS.get(name, ()):
            if isinstance(t, str) and rx.search(t):
                bad.append(f'wrong text: {t[:60]}')
                if fix:
                    b['text'] = rx.sub(new, t)
    return bad


def header(p, name, fix):
    """The help header (jcom.maxhelpui) names its own object and has a description."""
    bad, obj = [], name[:-len('.maxhelp')]
    for b in (b['box'] for b in p.get('boxes', [])):
        args = b.get('args') or []
        if 'maxhelpui' not in str(b.get('name')) or '@name' not in args:
            continue
        shown = str(args[args.index('@name') + 1])
        own = TX.OBJECTS.get(obj, {}).get('brief') or TX.CLASSES.get(CLASS.get(obj), {}).get('brief')
        if not obj.startswith('jcom.') or (shown.lower() == obj.lower() and '@description' in args):
            continue
        bad.append(f'the header says {shown}' + ('' if '@description' in args else ', without a description'))
        old = ' '.join(map(str, args[args.index('@description') + 1:])) if '@description' in args else ''
        if fix and (own or old):        # the copied description only where the text was copied, too
            b['args'] = ['@name', obj, '@description', own if own and old in ('', 'A multi-operator graph object') else old]
    return bad


def additions(p, name, fix):
    bad = []
    new, cords = ADD.get(name, ((), ()))
    ids = {b['box']['id'] for b in p['boxes']}
    for i, cls, text, rect, hidden in new:
        if i not in ids:
            bad.append(f'"{text}" is missing')
            if fix:
                b = {'id': i, 'maxclass': cls, 'text': text, 'patching_rect': list(rect), 'fontname': 'Verdana',
                     'fontsize': 10.0, 'numinlets': 2 if cls == 'message' else 1 if text[0] == 's' else 0,
                     'numoutlets': 1, 'outlettype': ['']}
                if cls == 'comment' or text.startswith('s '):
                    b.update(numinlets=1, numoutlets=0, outlettype=[])
                if hidden:
                    b['hidden'] = 1
                p['boxes'].insert(0, {'box': b})        # first in the file: drawn in front
    menu, items = MENU.get(name, (None, None))
    for b in (b['box'] for b in p['boxes']):
        if b['id'] == menu and b.get('items') != items:
            bad.append('the menu does not list every method')
            if fix:
                b['items'] = list(items)
    have = {(*l['patchline']['source'], *l['patchline']['destination']) for l in p.get('lines', [])}
    for a, o, b, i, hidden in cords:
        if (a, o, b, i) not in have:
            bad.append(f'no cord from {a} outlet {o} to {b} inlet {i}')
            if fix:
                l = {'source': [a, o], 'destination': [b, i]}
                if hidden:
                    l['hidden'] = 1
                p['lines'].append({'patchline': l})
    if bad and fix:
        for b in (b['box'] for b in p['boxes']):
            if b['id'] in MOVE.get(name, {}):
                b['patching_rect'][0] = MOVE[name][b['id']]
    return bad


def weights(p, fix):
    """jmod.sur.ambi.decode~ has one list /orderWeights instead of /weights/omni, first, second, third since
    2009-12-02: the four messages become labels, their number boxes feed one pak."""
    mine = {b['box']['id']: b['box'] for b in p['boxes']}
    old = [i for i in WEIGHTS if mine[i]['maxclass'] == 'message']
    if old and fix:
        for i in WEIGHTS:
            b = mine[i]
            b.update(maxclass='comment', text=WEIGHTS[i][1], numinlets=1, numoutlets=0, outlettype=[])
            b['patching_rect'][2] = 66.0
        p['lines'] = [l for l in p['lines'] if not {l['patchline']['source'][0], l['patchline']['destination'][0]} & set(WEIGHTS)]
        p['boxes'].insert(0, {'box': {
            'id': 'fix-pak', 'maxclass': 'newobj', 'text': 'pak /orderWeights 1. 0.5 0.1 0.', 'fontname': 'Verdana',
            'fontsize': 10.0, 'numinlets': 5, 'numoutlets': 1, 'outlettype': [''], 'patching_rect': [255.0, 505.0, 132.0, 31.0]}})
        for k, i in enumerate(WEIGHTS):
            p['lines'].append({'patchline': {'source': [WEIGHTS[i][0], 0], 'destination': ['fix-pak', k + 1], 'hidden': 1}})
        p['lines'].append({'patchline': {'source': ['fix-pak', 0], 'destination': ['obj-41', 0], 'hidden': 1}})
    return [f'{mine[i]["text"]}: now part of /orderWeights' for i in old]


HINT = 'This module starts muted, with gain 0. Switch mute off and set the gain to hear it.'


OWN = {'jcom.js_systeminfo': 'js jcom.js_systeminfo.js', 'jcom.vimic~': 'not built, its help is the authors\' note'}


def own_object(p, name):
    """A jcom help file must show the object it is about (test 11: jcom.midi.out# showed jcom.op#)."""
    obj = name[:-len('.maxhelp')]

    def shown(q):
        for b in (b['box'] for b in q.get('boxes', [])):
            t = b.get('text')
            words = t.split(' ') if isinstance(t, str) and b['maxclass'] == 'newobj' else ['']
            names = (b['maxclass'], words[0], *(os.path.splitext(str(b.get(k, '')))[0] for k in ('name', 'filename')))
            if obj.lower() in (n.lower() for n in names) or (isinstance(b.get('patcher'), dict) and shown(b['patcher'])):
                return True
        return False
    return [] if not name.startswith('jcom.') or obj in OWN or shown(p) else [f'does not contain {obj}']


def muted(preset):
    """Does the first preset of a module (its .xml file) start it muted?"""
    with open(preset, encoding='utf-8', errors='replace') as f:
        m = re.search(r'<preset .*?</preset>', f.read(), re.S)
    v = re.search(r"""<item name=['"]audio/mute['"][^>]*>([^<]*)<""", m[0]) if m else None
    return bool(v) and float(v[1]) == 1


def hint(p, name, library, fix):
    module = name[:-len('.maxhelp')] + '.maxpat'
    preset = library.get(module, '')[:-len('.maxpat')] + '.xml'
    if module not in library or not os.path.isfile(preset) or not muted(preset):
        return []
    if any(b.get('text') == HINT for b in boxes(p)) and any(b.get('id') == 'fix-mute' for b in boxes(p)):
        return []
    if fix:
        m = next((b for b in (b['box'] for b in p['boxes']) if str(b.get('name', '')).startswith(module[:-len('.maxpat')])), None)   # _template shows _template~
        if m is None:
            return [f'starts muted, but {module} is not in its help']
        x, y, w, h = m['patching_rect']
        used = [b['box']['patching_rect'] for b in p['boxes'] if not b['box'].get('hidden') and b['box']['id'] != m['id']]
        size = (195.0, 126.0)       # the hint; below it mute and gain side by side, each above its message
        places = [(x + w + 12, y), (x + w + 12, y + h - size[1]), (x - size[0] - 12, y), (x + w + 12, y - 30),
                  (x + w + 12, y + h + 4), (max((r[0] + r[2] for r in used if r[1] > 60), default=x + w) + 12, y)]      # the last: right of everything
        free = [q for q in places if q[0] >= 5 and not any(
            q[0] < r[0] + r[2] + 4 and r[0] < q[0] + size[0] + 4 and q[1] < r[1] + r[3] + 4 and r[1] < q[1] + size[1] + 4
            for r in used)]
        q = (free or places)[0]
        p['boxes'].insert(0, {'box': {
            'id': 'fix-hint', 'maxclass': 'comment', 'text': HINT, 'fontname': 'Verdana', 'fontsize': 10.0, 'linecount': 3,
            'numinlets': 1, 'numoutlets': 0, 'patching_rect': [q[0], q[1], size[0], 43.0]}})
        for i, cls, text, dx, dy, w, h in (('fix-mute', 'toggle', None, 0, 80, 19, 19), ('fix-mute-m', 'message', '/audio/mute $1', 0, 108, 90, 17),
                                           ('fix-gain', 'flonum', None, 100, 80, 50, 19), ('fix-gain-m', 'message', '/audio/gain $1', 100, 108, 90, 17),
                                           ('fix-mute-l', 'newobj', 'loadmess set 1', 0, 54, 85, 19)):
            b = help_contents.box(i, text, q[0] + dx, q[1] + dy, w, h, cls, 2 if cls == 'message' else 1, 2 if cls == 'flonum' else 1)
            if i == 'fix-mute-l':
                b['hidden'] = 1
            p['boxes'].insert(0, {'box': b})
        for a, b in (('fix-mute-l', 'fix-mute'), ('fix-mute', 'fix-mute-m'), ('fix-gain', 'fix-gain-m'), ('fix-mute-m', m['id']), ('fix-gain-m', m['id'])):
            l = {'source': [a, 0], 'destination': [b, 0]}
            if a == 'fix-mute-l' or b == m['id']:       # the messages go to the module beside them: no cords across it
                l['hidden'] = 1
            p['lines'].append({'patchline': l})
    return ['starts muted with gain 0 and does not say so']


def parameters(name, library, seen):
    """Names of all jcom.parameter/message/return of a patcher and the Jamoma patchers inside it."""
    out = set()
    if name in seen or name not in library:
        return out
    seen.add(name)
    with open(library[name], encoding='utf-8') as f:
        p = json.load(f)['patcher']
    for b in boxes(p):
        t = str(b.get('text', ''))
        m = re.match(r'jcom\.(?:parameter|message|return)(?:\.array \S+)? (\S+)', t)
        if m:
            out.add('/' + m[1].lstrip('/'))
        if b['maxclass'] == 'bpatcher' or re.match(r'(jcom|jalg|jmod)\.', t):
            out |= parameters((b.get('name') or t.split(' ')[0] + '.maxpat'), library, seen)
    return out


def unknown(p, name, library):
    """Messages "/name $1" for a module (sent with s, or straight into a bpatcher) that no module in the help has."""
    known = set()
    for b in boxes(p):
        if b['maxclass'] == 'bpatcher' and str(b.get('name', '')).startswith('jmod.') and '_params' not in b['name']:
            known |= parameters(b['name'], library, set())
    if not known or name in PLACEHOLDER:
        return []
    # /parameter/...: a plug-in's own names, known at run time
    heads = {re.sub(r'\.\d+', '', k).split('/')[1] for k in known}      # /source.1/gain: arrays are built at run time
    out = []
    for b in boxes(p):
        m = re.match(r'(/\S+) \$1', str(b.get('text', ''))) if b['maxclass'] == 'message' and not b.get('hidden') else None
        if not m:
            continue
        a = m[1].split(':')[0]
        a = '/' + a.split('/', 2)[2] if a.split('/')[1].endswith('~') and a.count('/') > 1 else a   # /degrade~/bitdepth
        if a not in known and '.' not in a and a.split('/')[1] not in ('audio', 'video', 'view', 'preset', 'parameter') \
                and not any('$' in k or '#' in k for k in known if k.split('/')[1][:1] in '$#'):
            out.append(f'no module here has {a}' + (' (but others below it)' if a.split('/')[1] in heads else ''))
    return out


RENAME = {'jcom.class.lfoParameter.maxhelp': 'jcom.class.lfoParameters.maxhelp'}     # Max looks for the object's name


def run(pkg, fix=False):
    problems = []
    for path in list(patchers(pkg)):
        if os.path.basename(path) in RENAME:
            problems.append(f'{os.path.basename(path)}: Max does not find this help, the object is {RENAME[os.path.basename(path)][:-8]}')
            if fix:
                os.replace(path, os.path.join(os.path.dirname(path), RENAME[os.path.basename(path)]))
    library, helps = {}, {}
    for path in patchers(pkg):
        library.setdefault(os.path.basename(path), path)
        if path.endswith('.maxhelp'):
            with open(path, encoding='utf-8') as f:
                helps[os.path.basename(path)] = json.load(f)['patcher']
    names = shared(helps)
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
        if name in library and path == library[name]:
            bad += controls(p, name, fix) + additions(p, name, fix)
            if name == 'jmod.sur.ambi.adjust~.maxhelp':
                bad += weights(p, fix)
            bad += texts(p, name, fix) + help_contents.contents(p, name, fix)
            if name.endswith('.maxhelp'):
                bad += header(p, name, fix)
                bad += sends(p, name, names, fix)
                bad += hint(p, name, library, fix)
                if not fix:
                    bad += unknown(p, name, library) + own_object(p, name)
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
    errors += self_test_10(root)
    for e in errors:
        print('FAIL', e)
    print(f'self-test: {len(errors)} failed')
    return 1 if errors else 0


def self_test_10(root):
    errors = []
    top = os.path.dirname(os.path.dirname(root))
    found = {}
    for part in ('DSP', 'Modular', 'AudioGraph', 'Graph', 'Foundation'):
        for dp, _, fn in os.walk(os.path.join(top, part)):
            for f in fn:
                if f.endswith(('.maxhelp', '.maxpat')):
                    found.setdefault(f, os.path.join(dp, f))

    def load(name):
        with open(found[name], encoding='utf-8') as f:
            return json.load(f)['patcher']
    for name, n in (('jmod.panpot~.maxhelp', 2), ('jmod.edge%.maxhelp', 3), ('simpleRecorder~.maxpat', 1),
                    ('jcom.ramp~.maxhelp', 2), ('jcom.spat≈.maxhelp', 16)):
        p = load(name)
        if len(additions(p, name, True)) != n or additions(p, name, False):
            errors.append(f'additions: {name}')
    for name in NAMES:
        p = load(name)
        if not unknown(p, name, found):
            errors.append(f'unknown names: nothing found in the source of {name}')
        if 'ambi.adjust' in name and len(weights(p, True)) != 4:
            errors.append('weights')
        if not controls(p, name, True) or controls(p, name, False) or unknown(p, name, found):
            errors.append(f'controls after the fix: {name} {controls(p, name, False)} {unknown(p, name, found)}')
    for name, n in (('jmod.degrade~.maxhelp', 1), ('jmod.input~.maxhelp', 0)):      # muted at the start; not muted
        p = load(name)
        if len(hint(p, name, found, True)) != n or hint(p, name, found, False):
            errors.append(f'hint: {name}')
    for name, n in (('jcom.pack#.maxhelp', 1), ('jcom.pulsesub≈.maxhelp', 1), ('jcom.op#.maxhelp', 0)):
        p = load(name)
        if len(header(p, name, True)) != n or header(p, name, False):
            errors.append(f'header: {name}')
    for name in ('jcom.filter~.maxhelp', 'jcom.filter≈.maxhelp'):
        p = load(name)
        if len(additions(p, name, True)) != 1 or additions(p, name, False):
            errors.append(f'the note about the filters: {name}')
    p = load('jcom.stencil%.maxhelp')
    if len(texts(p, 'jcom.stencil%.maxhelp', True)) != 6 or texts(p, 'jcom.stencil%.maxhelp', False) or \
            len(controls(p, 'jcom.stencil%.maxhelp', True)) != 3:
        errors.append('the stencil help')
    if any('stencil $1' in str(b.get('text')) and any(b['id'] in l['patchline']['source'] + l['patchline']['destination']
                                                      for l in p['lines']) for b in boxes(p)):
        errors.append('the hidden "stencil $1" is still connected')
    for name, n in (('jcom.midi.out#.maxhelp', 1), ('jcom.midi.filter#.maxhelp', 1), ('jcom.append#.maxhelp', 1),
                    ('jcom.wavetable≈.maxhelp', 1), ('jcom.trajectory≈.maxhelp', 1), ('jcom.stencil%.maxhelp', None), ('jcom.op#.maxhelp', 0)):
        p = load(name)
        wrong = own_object(p, name)
        controls(p, name, True)
        faults = help_contents.contents(p, name, True)
        if not (len(faults) == n if n is not None else faults) or help_contents.contents(p, name, False) or own_object(p, name) or \
                bool(wrong) != (name in help_contents.NEW):
            errors.append(f'contents: {name}')
        known = {b.get('id') for b in boxes(p)}
        if any(x not in known for l in p['lines'] for x in (l['patchline']['source'][0], l['patchline']['destination'][0])):
            errors.append(f'contents: {name} has a cord to a missing box')
    p = load('jcom.spat≈.maxhelp')
    if len(texts(p, 'jcom.spat≈.maxhelp', True)) != 4 or texts(p, 'jcom.spat≈.maxhelp', False):
        errors.append('the texts of the spat help')
    two = {n: load(n) for n in ('jcom.hub.maxhelp', 'jcom.parameter.maxhelp')}
    if 'incoming' not in shared(two):
        errors.append('the shared name "incoming" is not found')
    names = shared(two)
    for n, p in two.items():
        sends(p, n, names, True)
    if shared(two) or 'r jcom.hub.incoming' not in [b.get('text') for b in boxes(two['jcom.hub.maxhelp'])]:
        errors.append(f'shared names after the fix: {shared(two)}')
    return errors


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
    sys.stdout.reconfigure(errors='replace')   # Windows console: names with ≈
    sys.exit(main(sys.argv[1:]))
