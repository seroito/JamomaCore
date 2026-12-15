"""Help files whose content was wrong or could not be used (user test 11, 2026-12-15); used by fix_help.py.

- jcom.midi.out#, jcom.midi.filter#, jcom.append#: copies of the jcom.op# help, without the object they describe. New
  content from the authors' own patches: the jcom.midi.format# help (keyboard to jcom.midi.out#), "p Look_Whats_Inside"
  of the jcom.midi.in# help (jcom.midi.filter#), and jcom.append# as the jcom.midi.format# help uses it.
- jcom.wavetable≈: a sound source whose speaker button had no signal: it is heard now, at a tenth of its level.
- jcom.trajectory≈: jcom.spatDisplay was never part of Jamoma 0.5.7; Max's multislider shows x, y and z instead.
- jcom.stencil%: cords led across the pictures and tables; they go around them now.
Coordinates are the sources' (help_design.py lays the files out afterwards).
"""

HEADER = 'jcom.maxhelpui'


def box(i, text, x, y, w, h=19.0, cls=None, ins=1, outs=1, **more):
    cls = cls or 'newobj'
    b = {'id': i, 'maxclass': cls, 'patching_rect': [float(x), float(y), float(w), float(h)], 'fontname': 'Verdana',
         'fontsize': 10.0, 'numinlets': ins, 'numoutlets': outs, 'outlettype': [''] * outs}
    if text is not None:
        b['text'] = text
    b.update(more)
    return b


def message(i, text, x, y, w):
    return box(i, text, x, y, w, 17.0, 'message', 2, 1)


def comment(i, text, x, y, w, h=31.0):
    return box(i, text, x, y, w, h, 'comment', 1, 0)


def devices(obj, x, y):
    """The authors' device menu of the jcom.midi.* helps, for the object `obj` at (x, y)."""
    b = [box('m-load', 'loadbang', x + 175, y - 155, 64, outs=1),
         box('m-bang', None, x + 175, y - 130, 20, 20, 'button'),
         box('m-ask', 't getAvailableDeviceNames clear', x + 175, y - 105, 197, outs=2),
         box('m-menu', None, x + 90, y - 55, 181, 19, 'umenu', 1, 3, items=[]),
         message('m-device', 'device $1', x + 90, y - 25, 64),
         box('m-route', 'route getAvailableDeviceNames', x + 300, y + 30, 192, outs=2),
         box('m-iter', 'iter', x + 300, y + 60, 28),
         box('m-append', 'prepend append', x + 300, y + 85, 106)]
    c = [('m-load', 0, 'm-bang', 0), ('m-bang', 0, 'm-ask', 0), ('m-ask', 1, 'm-menu', 0), ('m-ask', 0, obj, 0),
         ('m-menu', 1, 'm-device', 0), ('m-device', 0, obj, 0), (obj, 1, 'm-route', 0), ('m-route', 0, 'm-iter', 0),
         ('m-iter', 0, 'm-append', 0), ('m-append', 0, 'm-menu', 0, 'hidden')]
    return b, c


def midi_out():
    b, c = devices('out', 90, 480)
    return b + [
        comment('text', 'Play the keyboard: every note becomes a dictionary, jcom.midi.format# turns it into MIDI bytes and '
                'jcom.midi.out# sends them to the device chosen in the menu.', 450, 95, 280, 60),
        box('keys', None, 90, 95, 336, 53, 'kslider', 2, 2),
        box('make', 'makenote 100 500', 90, 160, 119, ins=3, outs=2), box('pack', 'pack 0 0 1', 90, 190, 72, ins=3),
        box('dict', 'jcom.pack#', 90, 220, 78, outs=2),
        box('schema', 'jcom.append# @key schema @value MidiNoteEvent', 90, 250, 290, outs=2),
        box('format', 'jcom.midi.format#', 90, 280, 114, outs=2), box('out', 'jcom.midi.out#', 90, 480, 95, outs=2)], c + [
        ('keys', 0, 'make', 0), ('keys', 1, 'make', 1), ('make', 0, 'pack', 0), ('make', 1, 'pack', 1), ('pack', 0, 'dict', 0),
        ('dict', 0, 'schema', 0), ('schema', 0, 'format', 0), ('format', 0, 'out', 0)]


def midi_filter():
    b, c = devices('in', 50, 250)
    return b + [
        comment('text', 'Choose a MIDI input and play. RAW in the Max Console shows every MIDI event, COOKED only the notes '
                'that jcom.midi.filter# lets through: number, velocity and channel.', 350, 390, 280, 60),
        box('in', 'jcom.midi.in#', 50, 250, 89, outs=2), box('filter', 'jcom.midi.filter# @type note', 50, 390, 165, outs=2),
        box('iter', 'jcom.iter#', 50, 420, 67), box('route', 'route schema value', 50, 450, 123, outs=3),
        box('buddy', 'buddy', 50, 480, 71, ins=2, outs=2), box('pack', 'pack s i i', 50, 510, 123, ins=3),
        box('cooked', 'print COOKED', 50, 540, 94, outs=0), box('raw-iter', 'jcom.iter#', 245, 390, 67),
        box('raw', 'print RAW', 245, 420, 69, outs=0)], c + [
        ('in', 0, 'filter', 0), ('in', 0, 'raw-iter', 0), ('raw-iter', 0, 'raw', 0), ('filter', 0, 'iter', 0), ('iter', 0, 'route', 0),
        ('route', 0, 'buddy', 0), ('route', 1, 'buddy', 1), ('buddy', 0, 'pack', 0), ('buddy', 1, 'pack', 1), ('pack', 0, 'cooked', 0)]


def append():
    return [
        comment('text', 'Change the number: jcom.pack# makes a dictionary of it, jcom.append# adds one more entry, and '
                'jcom.iter# sends every entry to the Max Console.', 330, 95, 280, 60),
        box('number', None, 30, 95, 50, 19, 'number', 1, 2), box('dict', 'jcom.pack#', 30, 125, 78, outs=2),
        message('key1', 'key color', 130, 160, 60), message('key2', 'key shape', 200, 160, 62),
        message('value1', 'value red', 130, 185, 60), message('value2', 'value round', 200, 185, 72),
        box('append', 'jcom.append# @key color @value red', 30, 220, 220, outs=2), box('iter', 'jcom.iter#', 30, 250, 67),
        box('print', 'print append', 30, 280, 80, outs=0)], [
        ('number', 0, 'dict', 0), ('dict', 0, 'append', 0), ('key1', 0, 'append', 0), ('key2', 0, 'append', 0),
        ('value1', 0, 'append', 0), ('value2', 0, 'append', 0), ('append', 0, 'iter', 0), ('iter', 0, 'print', 0)]


NEW = {'jcom.midi.out#.maxhelp': midi_out, 'jcom.midi.filter#.maxhelp': midi_filter, 'jcom.append#.maxhelp': append}


def ids(p):
    return {b['box']['id']: b['box'] for b in p['boxes']}


def cord(c):
    l = {'source': [c[0], c[1]], 'destination': [c[2], c[3]]}
    if len(c) > 4:
        l['hidden'] = 1
    return {'patchline': l}


def uses(p, obj):
    """Does the patcher (or a subpatcher) contain the object obj?"""
    for b in (b['box'] for b in p.get('boxes', [])):
        t = b.get('text')
        if b['maxclass'] == obj or (b['maxclass'] == 'newobj' and isinstance(t, str) and t.split(' ')[0] == obj):
            return True
        if isinstance(b.get('patcher'), dict) and uses(b['patcher'], obj):
            return True
    return False


def whole(p, name, fix):
    obj = name[:-len('.maxhelp')]
    if name not in NEW or uses(p, obj):
        return []
    if fix:
        boxes, cords = NEW[name]()
        p['boxes'] = [{'box': b} for b in boxes] + [b for b in p['boxes'] if HEADER in str(b['box'].get('name'))]
        p['lines'] = [cord(c) for c in cords]
    return [f'shows another object, not {obj}']


def wavetable(p, name, fix):
    if name != 'jcom.wavetable≈.maxhelp' or any(l['patchline']['destination'][0] == 'obj-12' for l in p['lines']):
        return []
    if fix:
        ids(p)['obj-12']['patching_rect'][:2] = [100.0, 411.0]
        p['boxes'].insert(0, {'box': box('fix-level', '*~ 0.1', 100, 381, 45, ins=2, outs=1, outlettype=['signal'])})
        p['lines'] += [cord(c) for c in (('obj-4', 0, 'fix-level', 0), ('fix-level', 0, 'obj-12', 0), ('fix-level', 0, 'obj-12', 1))]
    return ['a sound source, but the speaker button gets no signal']


def trajectory(p, name, fix):
    if name != 'jcom.trajectory≈.maxhelp' or not uses(p, 'jcom.spatDisplay'):
        return []
    if fix:
        mine = ids(p)
        b = mine['obj-2']
        rect = b['patching_rect']
        b.clear()
        b.update(box('obj-2', None, *rect, cls='multislider', ins=1, outs=2), size=3, setminmax=[-1.0, 1.0], setstyle=1)
        mine['obj-47']['hidden'] = 1        # made the messages of jcom.spatDisplay
        p['lines'] = [l for l in p['lines'] if 'obj-47' not in (l['patchline']['source'][0], l['patchline']['destination'][0])]
        p['lines'].append(cord(('obj-28', 0, 'obj-2', 0)))
        p['boxes'].insert(0, {'box': comment('fix-xyz', 'x, y and z from left to right', rect[0], rect[1] + rect[3] + 4, 200, 19)})
    return ['uses jcom.spatDisplay, which Jamoma 0.5.7 never had']


STENCIL_MOVE = {'obj-52': (10.0, 121.0), 'obj-11': (420.0, 80.0), 'obj-16': (420.0, 132.0)}
STENCIL_WAY = {     # (from, outlet, to, inlet): the corners of the cord
    ('obj-50', 0, 'obj-23', 0): [48.5, 173, 48.5, 195, 376, 195, 376, 385, 394.5, 385, 394.5, 390],
    ('obj-50', 0, 'obj-59', 0): [48.5, 173, 48.5, 200, 371, 200, 371, 439, 484.5, 439, 484.5, 445],
    ('obj-23', 0, 'obj-19', 0): [394.5, 410, 394.5, 477, 49.5, 477, 49.5, 480],
    ('obj-23', 0, 'obj-62', 0): [394.5, 410, 394.5, 477, 693, 477, 693, 679, 709.5, 679, 709.5, 685],
    ('obj-59', 0, 'obj-63', 0): [484.5, 464, 484.5, 466, 689, 466, 689, 674, 1014.5, 674, 1014.5, 685],
    ('obj-39', 0, 'obj-56', 0): [709.5, 359, 709.5, 365, 1018, 365, 1018, 529, 1039.5, 529, 1039.5, 535],
}


PICTURES = ('jit.pwindow', 'jit.cellblock')


def port(b, k, n):
    x, w = b['patching_rect'][0], b['patching_rect'][2]
    return x + 9.5 + (k * (w - 19.0) / (n - 1) if n and n > 1 else 0.0)


def hits(x0, y0, x1, y1, r):
    """Does the line go through the inside of the rectangle r (Liang-Barsky)?"""
    lo, hi = 0.0, 1.0
    for d, q0, q1 in ((x1 - x0, r[0] + 2 - x0, r[0] + r[2] - 2 - x0), (y1 - y0, r[1] + 2 - y0, r[1] + r[3] - 2 - y0)):
        if abs(d) < 1e-9:
            if q0 > 0 or q1 < 0:
                return False
        else:
            lo, hi = max(lo, min(q0 / d, q1 / d)), min(hi, max(q0 / d, q1 / d))
    return lo < hi


def across(p):
    """Cords that lead across a picture or table which is not one of their ends."""
    mine, found = ids(p), []
    for l in (l['patchline'] for l in p['lines']):
        (a, o), (b, i) = l['source'], l['destination']
        if l.get('hidden') or a not in mine or b not in mine:
            continue
        ra, rb = mine[a]['patching_rect'], mine[b]['patching_rect']
        m = l.get('midpoints') or []
        way = [(port(mine[a], o, mine[a].get('numoutlets')), ra[1] + ra[3]), *zip(m[0::2], m[1::2]),
               (port(mine[b], i, mine[b].get('numinlets')), rb[1])]
        over = {c for c, q in mine.items() if c not in (a, b) and q['maxclass'] in PICTURES and not q.get('hidden')
                and any(hits(*u, *v, q['patching_rect']) for u, v in zip(way, way[1:]))}
        if over:
            found.append((a, o, b, i))
    return found


def stencil(p, name, fix):
    if name != 'jcom.stencil%.maxhelp':
        return []
    bad = across(p)
    if bad and fix:
        mine = ids(p)
        for i, at in STENCIL_MOVE.items():
            mine[i]['patching_rect'][:2] = at
        for l in (l['patchline'] for l in p['lines']):
            way = STENCIL_WAY.get((*l['source'], *l['destination']))
            if way:
                l['midpoints'] = [float(v) for v in way]
    return [f'the cord from {a} to {b} leads across a picture or table' for a, _, b, _ in bad]


def contents(p, name, fix):
    return [x for f in (whole, wavetable, trajectory, stencil) for x in f(p, name, fix)]
