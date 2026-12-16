#!/usr/bin/env python3
"""Write Max 9 reference pages (<object>.maxref.xml) for the jcom.* objects of Jamoma057.

    python3 -I port-tools/make_refpages.py           write port-tools/package/docs/refpages/jamoma057/
    python3 port-tools/make_refpages.py --self-test  counter-test of the text check
    python3 -I port-tools/make_refpages.py --fresh   the committed pages are the ones the sources give now (needs PyYAML;
                                                     without it the check is skipped and says so)
    python3 -I port-tools/make_refpages.py --check PACKAGE_DIR
                                                     every external of PACKAGE_DIR/externals has a page in
                                                     PACKAGE_DIR/docs/refpages/jamoma057, every page parses, has no
                                                     placeholder description, and its example images exist; no
                                                     text is empty or general, and reference_texts.py describes
                                                     nothing the objects do not have

Why (audit 2026-12-11, A1): Jamoma's help-file header (jcom.maxhelpui) opens `; max htmlref <name>`, which finds
<name>.html; the jmod.* modules have those, the jcom.* objects have neither an HTML page nor a Max reference page,
so their reference link, the reference sidebar and right-click "Open Reference" show nothing. Max 9 finds a
package's reference pages in docs/ (subfolders allowed, as Gen and Data Knot do).

Sources (all in this repository, unchanged):
  - reference_texts.py: texts written after reading the C source, for what no source of Jamoma describes (audit
    2026-12-13); its OBJECTS win over every other source, its CLASSES over the help comments;
  - known/class_members.txt: messages, attributes, types and start values of the classes behind wrapped objects;
  - the description each help file gives its header (jcom.maxhelpui @description), for every object;
  - the object's .maxref.yml (21 objects; Jamoma's own reference sources): inlets, outlets, arguments, messages,
    attributes, see also (PyYAML, so the pages are generated here and committed, not in CI);
  - for objects without one: the messages and attributes its C source registers (class_addmethod, CLASS_ATTR_*,
    jamoma_class_attr_new), without the internal ones (A_CANT, assist, dsp ...).
The pages are committed in port-tools/package/docs/refpages/jamoma057 and copied by make_package.py; rerun this
script when a source changes. jcom.place and wacom (Jamoma057's own) and jcom.unfocus (never documented) have their data below.
"""
import glob
import json
import os
import re
import shutil
import sys
import tempfile
import xml.dom.minidom
from xml.sax.saxutils import escape

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import class_members as CM  # noqa: E402
import reference_texts as TX  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'port-tools', 'package', 'docs', 'refpages', 'jamoma057')
HELP = os.path.join(ROOT, 'Modular', 'Max', 'documentation', 'jamoma-help')
MAX_DIR = os.path.join(ROOT, 'Modular', 'Max')
IMPL = ('Modular', 'DSP', 'AudioGraph', 'Foundation', 'Graph')
SKIP_METHODS = {'assist', 'notify', 'dumpout', 'inletinfo', 'dsp', 'dsp64', 'paint', 'mousedown', 'mouseup',
                'mousedrag', 'mousedragdelta', 'mouseenter', 'mouseleave', 'mousemove', 'mousewheel', 'key',
                'keyfilter', 'oksize', 'focusgained', 'focuslost', 'loadbang', 'dblclick', 'getdrawparams',
                'patchlineupdate', 'enter', 'select', 'textchanged', 'fileusage', 'info', 'acant',
                'subscribe', 'release', 'setinfo', 'getinfo', 'jitclass_setup',
                # Jamoma's own messages between its objects (hub, in, out, ui), not for the user
                'dispatched', 'algorithm_message', 'link_in', 'link_out', 'unlink_in', 'unlink_out',
                'register_meter', 'register_preview', 'remove_meters', 'sendlastvalue', 'sendbypassedvalue',
                'return_extended', 'audio.drop', 'getobj_audioin', 'getobj_audioout', 'ui_is_frozen'}
OWN = {
    'jcom.place': {
        'brief': "Put a subpatcher window on its parent window's display",
        'desc': ("jcom.place moves the window of the patcher it sits in to the display of its parent window "
                 "(with two or three monitors): same distance from the display's top left corner, made smaller "
                 "if it does not fit, nothing if it is already there. Place it left of a thispatcher that gets "
                 "front (Max sends right to left, so it runs after the window is open). Jamoma057's own object "
                 "(2026); the package scripts add it beside every thispatcher that gets front. With load it opens "
                 "a file on the display of the patcher it sits in, as the packages' start pages do."),
        'messages': [('front', 'Move this patcher\'s window to the display of its parent window'),
                     ('place', 'Same as front'), ('bang', 'Same as front'),
                     ('load', 'Open the patcher or help file with this name (found in the search path, as with '
                              "pcontrol's load) on the display of this patcher's window, not larger than it")],
        'inputs': [('left', 'front, place, bang or load with a file name')],
        'seealso': ['thispatcher', 'pcontrol'],
    },
    'wacom': {              # Jamoma057's own (2026): texts after Modular/implementations/MaxMSP/wacom/wacom.c
        'brief': 'Read a Wacom tablet: position, pressure, tilt and buttons (Windows)',
        'desc': ("wacom reads the pens and other tools of a Wacom tablet for the module jmod.wacom. It needs the driver of the "
                 "tablet from Wacom; without it the object loads and says so in the Max Console. Jamoma057's own object for Windows "
                 "(2026), with the messages and outlets of the Mac object of the same name by Richard Dudas, Jean-Michel Couturier "
                 "and CNMAT. The argument, if any, is the device ID of the only tool to listen to."),
        'messages': [
            ('poll', 'Start reading the tablet. poll: every point as it comes; poll with a number: only the newest values, every so many '
                     'milliseconds; poll bang: only when a bang asks for them'),
            ('nopoll', 'Stop reading and let go of the tablet'),
            ('bang', 'Put out the newest values, if new ones have come'),
            ('int', 'Listen to this entry of the menu only (0 = all tablets and tools)'),
            ('xyrange', 'Unit of the position. 0: steps of the tablet; 1: 0 to 1 for the width and for the height; 2: 0 to 1 with the same '
                        'scale in both directions'),
            ('nopointer', '1: the pen does not move the mouse pointer; 0: it does'),
            ('movecurs', 'The old name of nopointer, the other way round. 1: the pen moves the mouse pointer; 0: it does not'),
            ('bgrd', '1: read the tablet also while another program is in front; 0: only while Max is in front'),
            ('flusheventqueue', '1: when several points are waiting, put out only the newest one; 0: put out all of them'),
            ('menu', 'Fill a umenu at the last outlet with the connected tablets and the tools seen so far'),
            ('getinfo', 'Show the connected tablets and their ranges in the Max Console')],
        'inputs': [('left', 'poll, nopoll and the other messages')],
        'outputs': [('list', 'position: x and y, y from the top edge'), ('int', 'pressure, 0 to 65535'),
                    ('list', 'tilt in x and y, 512 per degree'), ('int', 'buttons, one bit for each'),
                    ('int', 'rotation of the tool, 0 to 65535 for a full turn'), ('int', 'height of the tool above the tablet (z axis)'),
                    ('int', 'pressure of the wheel (tangential pressure)'), ('int', 'device ID of the tool'),
                    ('list', 'a tool comes near the tablet or leaves it'), ('anything', 'the menu, for a umenu')],
        'seealso': ['jmod.wacom', 'mousestate'],
    },
    'jcom.unfocus': {       # Jamoma's own, 2009, without any documentation: text after its C source
        'brief': 'Take the keyboard focus away from the box that has it',
        'desc': ("After typing into a number box or text field, that box keeps the keyboard focus, and the next keys "
                 "go there too. A bang to jcom.unfocus gives the focus back to the window of the patcher the object "
                 "sits in."),
        'messages': [('bang', 'Take the focus from the box that has it and give it to the patcher window')],
        'inputs': [('left', 'bang: take the focus away')],
        'seealso': ['thispatcher', 'key'],
    },
}


NOT_BUILT = {'jcom.audiounit≈', 'jcom.plug.in≈', 'jcom.plug.out≈', 'jcom.plug.parameter#',	# Mac only
             'jcom.loader'}																# extension, no object


def help_paths():
    """Help files: <Project>/implementations/MaxMSP/<name>/<name>.maxhelp (as make_package.py copies them)
    and documentation/jamoma-help (the library's own classes)."""
    out = glob.glob(os.path.join(HELP, 'jcom.*.maxhelp'))
    for part in IMPL:
        out += glob.glob(os.path.join(ROOT, part, 'implementations', 'MaxMSP', '*', 'jcom.*.maxhelp'))
    return out


def help_descriptions():
    """{object: description} from the jcom.maxhelpui header of each help file."""
    out = {}
    for f in help_paths():
        name = os.path.basename(f)[:-len('.maxhelp')]
        try:
            with open(f, encoding='utf-8') as fh:
                p = json.load(fh)['patcher']
        except (OSError, ValueError, KeyError):
            continue
        for b in p.get('boxes', []):
            b = b['box']
            if b.get('maxclass') == 'bpatcher' and 'maxhelpui' in str(b.get('name')):
                args = [str(a) for a in b.get('args', [])]
                if '@description' in args:
                    i = args.index('@description') + 1
                    words = []
                    while i < len(args) and not args[i].startswith('@'):
                        words.append(args[i])
                        i += 1
                    out[name] = ' '.join(words).strip()
    return out


def yml_sources():
    """{object: dict} from every .maxref.yml (tabs read as spaces)."""
    import yaml
    out = {}
    for part in IMPL:
        for f in glob.glob(os.path.join(ROOT, part, '**', '*.maxref.yml'), recursive=True):
            name = os.path.basename(f)[:-len('.maxref.yml')]
            with open(f, encoding='utf-8') as fh:
                text = fh.read().replace('\t', '    ')
            try:
                out[name] = yaml.safe_load(text) or {}
            except yaml.YAMLError as e:
                print(f'warning: {f}: {e}')
    return out


def source_dir(name):
    for part in IMPL:
        d = os.path.join(ROOT, part, 'implementations', 'MaxMSP', name)
        if os.path.isdir(d):
            return d
    return None


def from_source(name):
    """(messages, attributes) the object's C source registers."""
    msgs, attrs = [], []
    code = _source_code(name)
    for m in re.finditer(r'class_addmethod\s*\([^,]+,[^,]+,\s*"([^"]+)"\s*,\s*([^)]*)\)', code):
        n, a = m.group(1), m.group(2)
        if 'A_CANT' in a or n in SKIP_METHODS or n in [x for x, _ in msgs]:
            continue
        msgs.append((n, a.replace('0L', '').replace(', 0', '').strip(' ,')))
    names = [(m.start(), m.group(1)) for rx in (
        r'(?:CLASS_ATTR_[A-Z_]+|jamoma_class_attr_new)\s*\(\s*\w+\s*,\s*"([^"]+)"',
        r'(?:attr_offset_new|attribute_new|attr_offset_array_new)\s*\(\s*(?:\(char\s*\*\)\s*)?"([^"]+)"')
        for m in re.finditer(rx, code)]
    for _, n in sorted(names):
        if n not in attrs:
            attrs.append(n)
    return msgs, attrs


def class_of(name):
    """The library class the object wraps, or None."""
    return CM.wrapped().get(name)


def from_class(name):
    """(messages, [(attribute, type, start value)]) the wrapper (TTClassWrapperMax, MaxAudioGraph) gives the object:
    those of its class, without maxNumChannels, without bypass for a generator, with numChannels where the object
    allows it."""
    msgs, attrs = CM.read().get(name, ([], []))
    code = _source_code(name)
    generator = re.search(r'append\s*\(\s*TT\("generator"\)', code)
    attrs = [a for a in attrs if a[0] != 'maxNumChannels' and not (a[0] == 'bypass' and generator)]
    if re.search(r'TT\("userCanSetNumChannels"\)\s*,\s*kTTBoolYes', code) and 'numChannels' not in [a[0] for a in attrs]:
        attrs.append(('numChannels', 'int', '1'))
    return msgs, attrs


def written(name, kind):
    """({entry: text or None} for the object, {entry: text} for its class) from reference_texts.py."""
    cls = class_of(name)
    common = {}
    if cls:
        common = dict(TX.COMMON_ATTRIBUTES if kind == 'attributes' else TX.COMMON_MESSAGES)
        common.update(TX.CLASSES.get(cls, {}).get(kind, {}))
    return TX.OBJECTS.get(name, {}).get(kind, {}), common


def entries(name, kind, y, hc, lb):
    """[(name, text, argument types, value type, start value)] of the messages or attributes: those of the .maxref.yml,
    then those of the C source, of the wrapped class and of reference_texts.py that it lacks."""
    own, common = written(name, kind)
    rows = {}
    for e in y.get(kind) or []:
        if isinstance(e, dict) and e.get('name'):
            rows[_t(e['name'])] = [_t(e.get('desc')).strip('"'), '', _t(e.get('type')), _t(e.get('default'))]
    src, cls = from_source(name), from_class(name)
    if kind == 'messages':
        more = [(n, a, '', '') for n, a in src[0]] + [(n, '', '', '') for n in cls[0]]
    else:
        more = [(n, '', '', '') for n in src[1]] + [(n, '', t, v) for n, t, v in cls[1]]
    for n, a, t, v in more + [(n, '', '', '') for n in own]:
        r = rows.setdefault(n, ['', a, t, v])
        r[1:] = [old or new for old, new in zip(r[1:], (a, t, v))]
    out = []
    for n, (d, a, t, v) in rows.items():
        if n.startswith(('graph.', 'audio.')) or (n in own and own[n] is None):
            continue    # between # or \u2248 objects; not for the user
        d = own.get(n) or d or common.get(n) or hc.get(n) or (lb.get(n, '') if kind == 'attributes' else '') or \
            (STANDARD_MESSAGES if kind == 'messages' else STANDARD_ATTRIBUTES).get(n, '')
        out.append((n, d, a, t, v))
    return out


def _source_code(name):
    """The object's C source without comments. jcom.message is jcom.parameter built with JMOD_MESSAGE; jcom.send,
    jcom.receive and their ~ versions are part of the Modular library."""
    d = source_dir('jcom.parameter' if name == 'jcom.message' else name)
    files = sorted(glob.glob(os.path.join(d, '*.c')) + glob.glob(os.path.join(d, '*.cpp'))) if d else []
    files += [f for f in [os.path.join(ROOT, 'Modular', 'library', 'Internals', name + '.cpp')] if os.path.isfile(f)]
    code = ''
    for f in files:
        with open(f, encoding='utf-8', errors='replace') as fh:
            code += fh.read()
    code = re.sub(r'//[^\n]*|/\*.*?\*/', '', code, flags=re.S)
    if name == 'jcom.message':
        code = re.sub(r'#ifndef JMOD_MESSAGE.*?#(?:endif|else)', '', code, flags=re.S)
    return code


def _strings(part):
    """[(text, number expression)] of the assist texts written into dst, in source order; the expression is what
    snprintf puts into a %ld of the text (e.g. "arg+1"), else ''."""
    return [(m.group(1), (m.group(2) or '').strip()) for m in re.finditer(
        r'(?:strcpy|snprintf|sprintf|strncpy_zero)\s*\(\s*dst\s*,(?:[^,"]*,)?\s*"((?:[^"\\]|\\.)*)"\s*(?:,\s*([^;]*?))?\)\s*;',
        part)]


def _block_end(code, i):
    """End of the statement or {block} that starts at code[i] (after an if condition)."""
    while i < len(code) and code[i].isspace():
        i += 1
    if i < len(code) and code[i] == '{':
        depth = 0
        for j in range(i, len(code)):
            depth += {'{': 1, '}': -1}.get(code[j], 0)
            if depth == 0:
                return j + 1
    k = code.find(';', i)
    return len(code) if k < 0 else k + 1


_COND = re.compile(r'(?:else\s+)?if\s*\(\s*arg\s*(==|!=|<=|>=|<|>)\s*([^)]*?)\s*\)|else')


def _value(expr, arg, channels):
    """Value of a C expression of arg, numbers and x->fields (= channels), else None (not a safe expression)."""
    e = re.sub(r'\(\s*(?:long|int|short)\s*\)', '', expr or '')
    e = re.sub(r'\b\w+\s*->\s*\w+', 'C', e)
    if not e.strip() or not re.fullmatch(r'[\sargC0-9+\-*()]*', e) or re.search(r'[a-zA-Z]', e.replace('arg', '').replace('C', '')):
        return None
    try:
        return int(eval(e, {'__builtins__': {}}, {'arg': arg, 'C': channels}))
    except Exception:
        return None


class _Side(list):
    """The assist texts of one side ([(text, number expression)], as before) and its code, for the if chain."""
    def __init__(self, code):
        super().__init__(_strings(code))
        self.code = code

    def chain(self):
        """[(op, operand expression or None for else, text, number expression)] when the side is one chain of
        if (arg OP ...) / else if / else, each with one text; else None."""
        out, pos = [], 0
        code = self.code.strip()
        # the outlet side starts with its own branch: else / else if (msg == 2) / if (msg == ASSIST_OUTLET)
        code = re.sub(r'^(?:else\s*)?(?:if\s*\([^()]*\bmsg\b[^()]*\)\s*)?', '', code).strip()
        if code.startswith('{'):
            code = code[1:code.rfind('}')] if '}' in code else code[1:]
        for m in _COND.finditer(code):
            if m.start() < pos:
                continue
            end = _block_end(code, m.end())
            texts = _strings(code[m.end():end])
            if len(texts) != 1:
                return None
            op, operand = (m.group(1), m.group(2)) if m.group(1) else (None, None)
            out.append((op, operand, texts[0][0], texts[0][1]))
            pos = end
        return out if out and any(o[0] for o in out) else None

    def text(self, index, channels):
        """The text Max shows for port <index>, from the chain; None if it cannot be worked out."""
        ch = self.chain()
        if ch is None:
            return None
        for op, operand, text, expr in ch:
            if op is not None:
                v = _value(operand, index, channels)
                if v is None:
                    return None
                if not {'==': index == v, '!=': index != v, '<': index < v, '<=': index <= v, '>': index > v,
                        '>=': index >= v}[op]:
                    continue
            if re.search(r'%l{0,2}[dui]', text):
                n = _value(expr, index, channels)
                if n is None:
                    return None
                text = re.sub(r'%l{0,2}[dui]', str(n), text, count=1)
            return text
        return ''


def port_text(text, expr, index):
    """The assist text of port <index> (0-based): a %ld/%d/%i gets the number the C code computes from arg
    ("arg+1" -> index+1); an expression it cannot work out gives index+1, the usual count from 1."""
    if not re.search(r'%l{0,2}[dui]', text):
        return text
    m = re.fullmatch(r'\(?\s*(?:\(\s*long\s*\)\s*|\(\s*int\s*\)\s*)?arg\s*(?:([+-])\s*(\d+))?\s*\)?', expr)
    n = index + 1
    if m:
        n = index + (int(m.group(2)) * (1 if m.group(1) == '+' else -1) if m.group(2) else 0)
    return re.sub(r'%l{0,2}[dui]', str(n), text, count=1)


def assist(name):
    """(inlet texts, outlet texts) in source order from the object's assist method, else ([], [])."""
    code = _source_code(name)
    m = re.search(r'void\s+\w*[Aa]ssist\s*\([^)]*char\s*\*\s*\w+\)\s*\{', code)
    if not m:
        return [], []
    i, depth = m.end(), 1
    while i < len(code) and depth:
        depth += {'{': 1, '}': -1}.get(code[i], 0)
        i += 1
    body = code[m.end():i]
    # Jamoma057: split after the whole inlet branch (if (msg == 1) {...} or one statement). The first "else" was
    # used before, which in jcom.ramp~ lies inside the inlet branch (if (arg == 0) ... else ...), so the second
    # inlet's text became an outlet text (test 8 question).
    inl = re.search(r'if\s*\(\s*(?:msg\s*==\s*(?:1|ASSIST_INLET)|ASSIST_INLET\s*==\s*msg)\s*\)', body)
    if inl:
        end = _block_end(body, inl.end())
        return _Side(body[inl.end():end]), _Side(body[end:])
    k = re.search(r'msg\s*==\s*(?:2|ASSIST_OUTLET)|ASSIST_OUTLET\s*==\s*msg|else', body)
    if not k:
        return _Side(body), _Side('')
    return _Side(body[:k.start()]), _Side(body[k.start():])


def abstraction_ports(name):
    """(inlets, outlets) of an abstraction <name>.maxpat: its inlet and outlet boxes left to right, each with
    its comment (what Max shows as the abstraction's assist), else None."""
    for f in glob.glob(os.path.join(MAX_DIR, '**', name + '.maxpat'), recursive=True):
        try:
            with open(f, encoding='utf-8') as fh:
                p = json.load(fh)['patcher']
        except (OSError, ValueError, KeyError):
            return None
        res = []
        for kind in ('inlet', 'outlet'):
            bs = sorted((b['box'] for b in p.get('boxes', []) if b['box'].get('maxclass') == kind),
                        key=lambda b: (b.get('patching_rect') or [0])[0])
            res.append([('anything', _t(b.get('comment')) or kind) for b in bs])
        return tuple(res) if res[0] or res[1] else None
    return None


def help_box(name):
    """(numinlets, numoutlets, outlettype) of the object's first box in its help file, else None."""
    for f in help_paths():
        if os.path.basename(f)[:-len('.maxhelp')].lower() != name.lower():
            continue
        try:
            with open(f, encoding='utf-8') as fh:
                p = json.load(fh)['patcher']
        except (OSError, ValueError, KeyError):
            return None
        for b, _ in _boxes(p):
            cls = b.get('maxclass') if b.get('maxclass') != 'newobj' else (str(b.get('text', '')).split() or [''])[0]
            if cls.lower() == name.lower():   # Windows finds files in any case (jcom.envExp)
                return b.get('numinlets', 0), b.get('numoutlets', 0), list(b.get('outlettype') or [])
    return None


def _boxes(p, depth=0):
    for b in p.get('boxes', []):
        b = b['box']
        yield b, p
        if isinstance(b.get('patcher'), dict) and depth < 3:
            yield from _boxes(b['patcher'], depth + 1)


def _usable(text):
    """A help comment that reads as a description: not a heading, not a fragment, not a general note."""
    t = text.strip()
    if len(t) <= 3 or t.lower() in ('messages', 'attributes', 'arguments', 'outlets', 'inlets'):
        return False
    if re.match(r'(?:(?:or|and|see)\b|supports:|stereo,)', t, re.I) or t.count('(') != t.count(')'):
        return False
    return not t.startswith('<')


def help_comments(name):
    """{message or attribute name: text} from the help patcher: a comment on the same row as, and right of, a
    message box (or attrui) whose first word is that name, as the help files explain them."""
    out = {}
    for f in help_paths():
        if os.path.basename(f)[:-len('.maxhelp')] != name:
            continue
        try:
            with open(f, encoding='utf-8') as fh:
                top = json.load(fh)['patcher']
        except (OSError, ValueError, KeyError):
            return out
        for b, p in _boxes(top):
            if b.get('maxclass') == 'message':
                words = str(b.get('text', '')).split()
                key = words[0] if words else ''
            elif b.get('maxclass') == 'attrui':
                key = b.get('attr', '')
            else:
                continue
            r = b.get('patching_rect')
            if not key or not r or key in out:
                continue
            best = None
            for c, q in _boxes(p):
                if q is not p or c.get('maxclass') != 'comment' or not c.get('patching_rect'):
                    continue
                cr = c['patching_rect']
                dx, dy = cr[0] - (r[0] + r[2]), abs(cr[1] - r[1])
                if -2 <= dx <= 150 and dy <= 5 and cr[3] <= 40 and (best is None or dx < best[0]):
                    best = (dx, _t(c.get('text')))
            if best and _usable(best[1]):
                out[key] = best[1]
    # a comment that names another entry of the object belongs to that one (jcom.textslider: set -> showvalue)
    words = {k.lower() for k in out}
    return {k: v for k, v in out.items()
            if not any(w != k.lower() and re.search(r'(?<![\w/])' + re.escape(w) + r'(?![\w/])', v.lower())
                       for w in words | {a.lower() for a in from_source(name)[1]} if len(w) > 2)}


def labels(name):
    """{attribute: label} from CLASS_ATTR_LABEL in the C source."""
    return {m.group(1): m.group(2) for m in
            re.finditer(r'CLASS_ATTR_LABEL\s*\(\s*\w+\s*,\s*"([^"]+)"\s*,\s*\w+\s*,\s*"([^"]+)"', _source_code(name))}


def ports(name, y):
    """(inlets, outlets) as [(type, text)]. Each side from the .maxref.yml where it lists ports (inputs, input or
    inlets; outputs or outlets), completed from the derived ports when those are more (the yml pages leave out
    the dumpout outlet). Derived: an abstraction's own inlet/outlet boxes; else the help file's box (count,
    outlet types) with the assist texts of the C source, or of the wrapper the object is built with; else the
    assist texts alone."""
    def conv(e):
        if not isinstance(e, dict):
            return 'anything', _t(e)
        t, d = _t(e.get('type')), _t(e.get('desc'))
        if len(t.split()) > 1 and not d:	# some 0.5.7 yml files put the description under type (jcom.init)
            t, d = '', t
        return t or 'anything', d or _t(e.get('name'))
    yin = [conv(e) for e in (y.get('inputs') or y.get('input') or y.get('inlets') or []) if e]
    yout = [conv(e) for e in (y.get('outputs') or y.get('output') or y.get('outlets') or []) if e]
    din, dout = derived_ports(name)

    def merge(a, b, texts):
        side = a + b[len(a):]
        for i, text in enumerate(texts or []):
            if i < len(side):
                side[i] = (side[i][0], text)
            else:
                side.append(('anything', text))
        return side
    own = TX.OBJECTS.get(name, {})
    return merge(yin, din, own.get('in')), merge(yout, dout, own.get('out'))


def derived_ports(name):
    ab = abstraction_ports(name)
    if ab:
        return ab
    ai, ao = assist(name)
    ai_side, ao_side = ai, ao
    # dumpout is the last outlet: the C code often names it first (if (arg == numOutlets) "dumpout" else ...)
    ao = [t for t in ao if t[0] != 'dumpout'] + [t for t in ao if t[0] == 'dumpout']
    hb = help_box(name)
    if not hb:
        return ([('anything', port_text(t, e, i)) for i, (t, e) in enumerate(ai) if t],
                [('anything', port_text(t, e, i)) for i, (t, e) in enumerate(ao) if t])
    nin, nout, types = hb
    if not ai and not ao:
        if name.endswith('\u2248'):		# MaxAudioGraph.cpp (MaxAudioGraphWrappedClass_assist)
            gen = re.search(r'append\s*\(\s*TT\("generator"\)', _source_code(name))
            ai = [('messages and attributes' if gen else 'multichannel input and control messages', '')] + \
                [('multichannel input %ld', 'arg+1')] * max(0, nin - 1)
            ao = [('multichannel output %ld' if nout > 2 else 'multichannel output', 'arg+1')] * max(0, nout - 1) + \
                [('dumpout', '')]
        elif name.endswith('~'):			# TTClassWrapperMax (wrappedClass_assist)
            ai = [('signal input, control messages', '')] + [('signal input', '')] * max(0, nin - 1)
            ao = [('signal output', '')] * max(0, nout - 1) + [('dumpout', '')]
        else:
            ai, ao = [('messages', '')], [('output', '')] * max(0, nout - 1) + [('dumpout', '')]

    def fill(texts, n):
        texts = [t for t in texts if t[0]]
        out = []
        for i in range(n):
            if i < len(texts) and not (texts[i][0] == 'dumpout' and i < n - 1 and len(texts) < n):
                t = texts[i]
            elif i == n - 1 and any(t[0] == 'dumpout' for t in texts):
                t = ('dumpout', '')
            else:
                t = next((t for t in reversed(texts[:i + 1]) if t[0] != 'dumpout'), texts[0] if texts else ('', ''))
            out.append(port_text(t[0], t[1], i))
        return out
    # Jamoma057: where a side is one if chain over arg (jcom.gain~: raw audio 1..n, then wet audio 1..n), each
    # port's text comes from evaluating the chain; x->fields are the channel count (signal outlets without dumpout)
    channels = max(0, nout - 1)
    def chained(side, n, fallback):
        if not isinstance(side, _Side) or side.chain() is None:
            return fallback
        texts = [side.text(i, channels) for i in range(n)]
        return fallback if any(t is None for t in texts) else [t or f for t, f in zip(texts, fallback)]
    tin = ['signal' if name.endswith('~') else 'anything' for i in range(nin)]
    tout = [{'signal': 'signal', 'multichannelsignal': 'multichannelsignal', 'bang': 'bang', 'int': 'int',
             'float': 'float', 'list': 'list'}.get(t, 'anything') for t in (types + [''] * nout)[:nout]]
    return (list(zip(tin, chained(ai_side, nin, fill(ai, nin)))),
            list(zip(tout, chained(ao_side, nout, fill(ao, nout)))))


# Max's and Jamoma's common messages and attributes, for entries that no source of the object describes
STANDARD_MESSAGES = {
    'bang': 'Outputs or triggers the current value or state.',
    'int': 'Sets the value with an integer (or does what the object does with a number).',
    'float': 'Sets the value with a floating-point number (or does what the object does with a number).',
    'list': 'Sets the value with a list (or does what the object does with several values).',
    'anything': 'A message the object passes on or interprets by its first word (the help file shows which).',
    'symbol': 'Sets the value with a symbol.',
    'clear': 'Clears the stored contents.',
    'dump': 'Outputs the current state from the dumpout outlet.',
    'stop': 'Stops what is running.',
    'reset': 'Goes back to the initial state.',
    'graph.connect': 'Sent between Jamoma Graph (#) objects when a patch cord connects them; not for the user.',
    'audio.connect': 'Sent between Jamoma AudioGraph (≈) objects when a patch cord connects them; not for the user.',
    'getAvailableDeviceNames': 'Outputs the names of the available devices from the dumpout outlet.',
    'front': 'Brings the window to the front.',
    'open': 'Opens the file or window.',
    'write': 'Writes to a file (a dialog asks for the name if none is given).',
    'writeagain': 'Writes again to the last file written.',
    'new': 'Starts a new, empty document.',
    'message': 'Sends a message to the object inside.',
    'attribute': 'Sets an attribute of the object inside.',
    '+': 'Adds the argument to the current value.',
    '-': 'Subtracts the argument from the current value.',
    'value/inc': 'Increments the value by one step.',
    'value/dec': 'Decrements the value by one step.',
    'view/refresh': 'Redraws the user interface.',
}
STANDARD_ATTRIBUTES = {
    'patching_rect': 'Position and size of the box in the patching view (Max standard attribute).',
    'patching_size': 'Size of the box in the patching view (Max standard attribute).',
    'fontname': 'Font of the text (Max standard attribute).',
    'fontsize': 'Font size of the text (Max standard attribute).',
    'bypass': 'When on (1), the input passes through unprocessed.',
    'gain': 'Gain applied to the signal.',
    'mix': 'Mix of the processed (wet) and the unprocessed (dry) signal, in percent.',
    'frequency': 'Frequency in Hz.',
    'q': 'Quality factor (resonance) of the filter.',
    'mode': 'Mode of operation (the help file lists the modes).',
    'type': 'Type of the processing or of the value (the help file lists the types).',
    'operator': 'Mathematical operator applied to each sample or value.',
    'operand': 'Second operand of the operator.',
    'device': 'Device to use (see getAvailableDeviceNames).',
    'value': 'Current value.',
    'key': 'Key that addresses the value.',
}
TYPE_WORDS = {'int': 'an integer', 'float': 'a floating-point number', 'symbol': 'a symbol', 'list': 'arguments'}


def _generic_message(n, a):
    if n in STANDARD_MESSAGES:
        return STANDARD_MESSAGES[n]
    types = [ARG[t] for t in re.findall(r'A_[A-Z]+', a) if t in ARG]
    if not types:
        return f'The {n} message, without arguments.'
    return f'The {n} message, with ' + ' and '.join(TYPE_WORDS[t] for t in types) + \
        (' (optional)' if 'DEF' in a else '') + '.'


def _generic_attr(n):
    return STANDARD_ATTRIBUTES.get(n) or STANDARD_ATTRIBUTES.get(n.split('/')[-1]) or f'The {n} attribute.'


def _t(s):
    s = ' '.join(str(s if s is not None else '').split())
    if ' ' in s:	# prose: Jamoma's yml markup @code@ and #link as plain words
        s = re.sub(r'@([^@\s][^@]*)@', r'\1', s)
        s = re.sub(r'(^|\s)#(?=[A-Za-z])', r'\1', s)
    return s


def _sentence(s):
    """The first sentence, without its full stop; an abbreviation (e.g. i.e. etc.) does not end it."""
    s = _t(s).strip('"')
    for m in re.finditer(r'[.!?](?=\s|$)', s):
        if not re.search(r'(?:\b(?:e\.g|i\.e|etc|vs|ca|cf|approx|incl|resp)\.)$', s[:m.end()], re.I):
            return s[:m.end()].rstrip('.')
    return s.rstrip('.')


def _default(text, value):
    """' Default: 0.5.' with the end of the sentence before it; long numbers without their zeros."""
    if not value:
        return ''
    if re.fullmatch(r'-?\d+\.\d+', value):
        value = f'{float(value):g}'
    return ('' if not text or text.endswith(('.', '!', '?')) else '.') + f' Default: {value}' + \
        ('' if value.endswith('.') else '.')


ARG = {'A_LONG': 'int', 'A_FLOAT': 'float', 'A_SYM': 'symbol', 'A_GIMME': 'list', 'A_DEFLONG': 'int',
       'A_DEFFLOAT': 'float', 'A_DEFSYM': 'symbol'}


def page(name, desc, y, src):
    q = {"'": '&apos;'}
    own, cls = TX.OBJECTS.get(name, {}), TX.CLASSES.get(class_of(name), {})
    brief = own.get('brief') or _t(y.get('brief')) or cls.get('brief') or _sentence(desc) or name
    long = own.get('desc') or _t(y.get('desc')).strip('"') or cls.get('desc') or desc or brief
    x = ["<?xml version='1.0' encoding='utf-8' standalone='yes'?>", '',
         '<!-- Generated by port-tools/make_refpages.py from the help file, the .maxref.yml and the C source. -->',
         '', f"<c74object name='{escape(name, q)}' module='Jamoma057' category='Jamoma057'>", '',
         f'\t<digest>{escape(brief)}</digest>', f'\t<description>{escape(long)}</description>', '',
         '\t<metadatalist>', "\t\t<metadata name='author'>Jamoma</metadata>",
         "\t\t<metadata name='tag'>Jamoma057</metadata>"]
    for t in (y.get('tags') or [])[:6]:
        x.append(f"\t\t<metadata name='tag'>{escape(_t(t))}</metadata>")
    x += ['\t</metadatalist>', '']
    ins, outs = ports(name, y)
    if ins:
        x.append('\t<inletlist>')
        for i, (t, d) in enumerate(ins):
            x += [f"\t\t<inlet id='{i}' type='{escape(t, q)}'>", f"\t\t\t<digest>{escape(d)}</digest>", '\t\t</inlet>']
        x += ['\t</inletlist>', '']
    if outs:
        x.append('\t<outletlist>')
        for i, (t, d) in enumerate(outs):
            x += [f"\t\t<outlet id='{i}' type='{escape(t, q)}'>", f"\t\t\t<digest>{escape(d)}</digest>", '\t\t</outlet>']
        x += ['\t</outletlist>', '']
    hc, lb = help_comments(name), labels(name)
    x.append('\t<objarglist>')
    for e in (y.get('args') or []):
        if not isinstance(e, dict):
            continue
        x += [f"\t\t<objarg name='{escape(_t(e.get('name')), q)}' optional='{1 if e.get('optional') else 0}' "
              f"type='{escape(_t(e.get('type')) or 'symbol', q)}'>",
              f"\t\t\t<digest>{escape(_sentence(e.get('desc')) or _t(e.get('name')))}</digest>",
              f"\t\t\t<description>{escape(_t(e.get('desc')).strip(chr(34)))}</description>", '\t\t</objarg>']
    x += ['\t</objarglist>', '', '\t<methodlist>']
    for n, d, a, _, _ in entries(name, 'messages', y, hc, lb):
        x.append(f"\t\t<method name='{escape(n, q)}'>")
        types = [ARG[t] for t in re.findall(r'A_[A-Z]+', a) if t in ARG]
        if types:
            x.append('\t\t\t<arglist>')
            for i, t in enumerate(types):
                x.append(f"\t\t\t\t<arg name='{'list' if t == 'list' else 'value'}{i + 1 if len(types) > 1 else ''}' "
                         f"optional='{1 if 'DEF' in a else 0}' type='{t}' />")
            x.append('\t\t\t</arglist>')
        x += [f'\t\t\t<digest>{escape(_sentence(d) or n)}</digest>',
              f'\t\t\t<description>{escape(d or _generic_message(n, a))}</description>', '\t\t</method>']
    x += ['\t</methodlist>', '', '\t<attributelist>']
    for n, d, _, t, dflt in entries(name, 'attributes', y, hc, lb):
        t = t if t in ('int', 'float', 'symbol', 'atom', 'long', 'char') else {
            'toggle': 'int', 'integer': 'int', 'decimal': 'float', 'boolean': 'int'}.get(t, 'atom')
        x += [f"\t\t<attribute name='{escape(n, q)}' get='1' set='1' type='{t}' size='1'>",
              f'\t\t\t<digest>{escape(_sentence(d) or n)}</digest>',
              f'\t\t\t<description>{escape((d or _generic_attr(n)) + _default(d, dflt))}'
              '</description>', '\t\t</attribute>']
    x += ['\t</attributelist>', '']
    img = example_image(name)
    if img:
        x += ['\t<examplelist>', f"\t\t<example img='{escape(name + '.png', q)}' caption='{escape(brief, q)}' />",
              '\t</examplelist>', '']
    x += ['\t<seealsolist>']
    for s in (y.get('seealso') or []):
        s = _t(s)
        if s and s != name:
            x.append(f"\t\t<seealso name='{escape(s, q)}' />")
    x += ['\t</seealsolist>', '']
    if y.get('discussion'):
        x += ["\t<misc name='Discussion'>", "\t\t<entry name='More'>",
              f'\t\t\t<description>{escape(_t(y["discussion"]))}</description>', '\t\t</entry>', '\t</misc>', '']
    x += ['</c74object>', '']
    return '\n'.join(x)


def example_image(name):
    """Jamoma's own example picture of the object (<name>.maxref.png beside its sources), or None."""
    for part in IMPL:
        hits = glob.glob(os.path.join(ROOT, part, '**', glob.escape(name) + '.maxref.png'), recursive=True)
        if hits:
            return sorted(hits)[0]
    return None


def names():
    """Every jcom.* object: the folders of */implementations/MaxMSP (one per object, as the build uses them),
    the help files and Jamoma057's own objects, without the ones not built for Windows."""
    out = {os.path.basename(f)[:-len('.maxhelp')] for f in help_paths()}
    for part in IMPL:
        for d in glob.glob(os.path.join(ROOT, part, 'implementations', 'MaxMSP', 'jcom.*')):
            if os.path.isdir(d):
                out.add(os.path.basename(d))
    return out - NOT_BUILT


def write():
    descs, ymls = help_descriptions(), yml_sources()
    os.makedirs(OUT, exist_ok=True)
    for f in glob.glob(os.path.join(OUT, '*.maxref.xml')) + glob.glob(os.path.join(OUT, 'images', '*.png')):
        os.remove(f)
    os.makedirs(os.path.join(OUT, 'images'), exist_ok=True)
    every = sorted((names() | set(ymls) | set(OWN)) - NOT_BUILT)
    counts = {'yml': 0, 'class': 0, 'source': 0, 'help only': 0}
    for name in every:
        y = dict(ymls.get(name, {}))
        if name in OWN:
            o = OWN[name]
            y = {'brief': o['brief'], 'desc': o['desc'], 'seealso': o['seealso'],
                 'inputs': [{'name': n, 'desc': d} for n, d in o['inputs']],
                 'outputs': [{'type': t, 'desc': d} for t, d in o.get('outputs', [])],
                 'messages': [{'name': n, 'desc': d} for n, d in o['messages']]}
        src = from_source(name)
        kind = 'yml' if name in ymls or name in OWN else 'class' if class_of(name) else \
            'source' if src[0] or src[1] else 'help only'
        counts[kind] += 1
        with open(os.path.join(OUT, name + '.maxref.xml'), 'w', encoding='utf-8', newline='\n') as f:
            f.write(page(name, descs.get(name, ''), y, src))
        img = example_image(name)
        if img:		# Max 9 finds a page's pictures in images/ beside it (as HIRT and HoaLibrary ship them)
            shutil.copyfile(img, os.path.join(OUT, 'images', name + '.png'))	# make_package leaves out *.maxref.png
    print(f'{OUT}: {len(every)} reference pages ({counts["yml"]} from .maxref.yml, {counts["class"]} from the '
          f'library class, {counts["source"]} from the C source, {counts["help only"]} from the help file only)')


def text_problems(root):
    """Entries of a page whose text says nothing (audit 2026-12-13: 90 of 118 pages had some): the general fallback
    texts, a placeholder, only the entry's own name, or nothing."""
    def text(e, tag):
        for c in e.childNodes:
            if c.nodeName == tag:
                return ' '.join(''.join(t.data for t in c.childNodes if t.nodeType == t.TEXT_NODE).split())
        return ''
    name = root.getAttribute('name')
    general = set(STANDARD_MESSAGES.values()) | set(STANDARD_ATTRIBUTES.values())
    out = []
    if len(text(root, 'description')) < 20 or text(root, 'digest') == name:
        out.append(f'{name}: no description')
    for kind in ('method', 'attribute', 'objarg'):
        for e in root.getElementsByTagName(kind):
            d = re.sub(r'\s*Default: .*$', '', text(e, 'description'))
            n = e.getAttribute('name')
            if d in general or len(d) < 4 or d == 'ADD_TEXT' or d.strip('.').lower() == n.lower() or \
                    re.match(r'The \S+ (?:message, with|attribute\.$)', d):
                out.append(f'{name}: {kind} {n} has no text of its own: "{d}"')
    for kind in ('inlet', 'outlet'):
        for e in root.getElementsByTagName(kind):
            if text(e, 'digest').lower() in ('', 'messages', 'output', 'input', 'inlet', 'outlet', 'anything'):
                out.append(f'{name}: {kind} {e.getAttribute("id")} has no text of its own')
    return out


def invented():
    """Texts of reference_texts.py for an object, class, message or attribute that does not exist."""
    out, every, wrapped = [], names(), CM.wrapped()
    for name, t in TX.OBJECTS.items():
        if name not in every:
            out.append(f'reference_texts.py: no object {name}')
            continue
        code, cls, yml = _source_code(name), from_class(name), ''
        for part in IMPL:
            for f in glob.glob(os.path.join(ROOT, part, '**', glob.escape(name) + '.maxref.yml'), recursive=True):
                with open(f, encoding='utf-8') as fh:
                    yml += fh.read()
        for n in list(t.get('messages', {})) + list(t.get('attributes', {})):
            if f'"{n}"' not in code and n not in cls[0] + [a[0] for a in cls[1]] and \
                    not re.search(r'name:\s*["\']?/?' + re.escape(n) + r'["\']?\s*$', yml, re.M):
                out.append(f'reference_texts.py: {name} has no {n}')
    members = {}
    for obj, c in wrapped.items():
        got = CM.read().get(obj)
        if got:
            members[c] = set(got[0]) | {a[0] for a in got[1]}
    for c, t in TX.CLASSES.items():
        if c not in wrapped.values():
            out.append(f'reference_texts.py: no object wraps the class {c}')
        for n in list(t.get('messages', {})) + list(t.get('attributes', {})):
            if c in members and n not in members[c]:
                out.append(f'reference_texts.py: class {c} has no {n}')
    return out


def self_test():
    def page_of(method, attribute, desc='Multiplies a signal by a number.'):
        return xml.dom.minidom.parseString(
            f"<c74object name='jcom.x'><digest>Gain</digest><description>{desc}</description><inletlist><inlet id='0'>"
            f"<digest>signal</digest></inlet></inletlist><methodlist><method name='bang'><description>{method}"
            f"</description></method></methodlist><attributelist><attribute name='gain'><description>{attribute}"
            "</description></attribute></attributelist></c74object>").documentElement
    good = ('Put out the last value again', 'Gain in decibels. Default: 0.')
    bad = 0
    for args, n in ((good, 0), ((STANDARD_MESSAGES['bang'], good[1]), 1), ((good[0], 'The gain attribute. Default: 0.'), 1),
                    ((good[0], 'gain'), 1), (('ADD_TEXT', good[1]), 1), (good + ('',), 1)):
        if len(text_problems(page_of(*args))) != n:
            print('FAIL', args)
            bad += 1
    TX.OBJECTS['jcom.gain%']['attributes']['nosuch'] = 'x'
    found = any('nosuch' in b for b in invented())
    del TX.OBJECTS['jcom.gain%']['attributes']['nosuch']
    if not found:
        print('FAIL an invented message not reported')
        bad += 1
    print(f'self-test: {bad} failed')
    return 1 if bad else 0


def fresh():
    """Committed pages that differ from what the sources give now (2026-12-16: a commit changed how jcom.gang and
    jcom.dataspace register int and float; their pages still showed the old types)."""
    global OUT
    committed = OUT
    with tempfile.TemporaryDirectory() as tmp:
        OUT = tmp
        try:
            write()
        finally:
            OUT = committed

        def files(root):
            return {os.path.relpath(f, root): open(f, 'rb').read() for f in glob.glob(os.path.join(root, '**', '*.*'), recursive=True)
                    if os.path.isfile(f)}
        new, old = files(tmp), files(committed)
    return [f'{n}: not the page the sources give now; run make_refpages.py and commit it'
            for n in sorted(new.keys() | old.keys()) if new.get(n) != old.get(n)]


def check(pkg):
    """Problems: an external without a page, a page that does not parse or names another object."""
    bad = []
    ref = os.path.join(pkg, 'docs', 'refpages', 'jamoma057')
    digests = {}
    for f in sorted(os.listdir(os.path.join(pkg, 'externals'))):
        if f.endswith(('.mxe64', '.mxo')):
            n = os.path.splitext(f)[0]
            if not os.path.exists(os.path.join(ref, n + '.maxref.xml')):
                bad.append(f'{n}: no reference page')
    for f in sorted(glob.glob(os.path.join(ref, '*.maxref.xml'))):
        try:
            root = xml.dom.minidom.parse(f).documentElement
            if root.getAttribute('name') != os.path.basename(f)[:-len('.maxref.xml')]:
                bad.append(f'{f}: <c74object name> is not the file name')
            # user test 7: every description said "See the help file."
            with open(f, encoding='utf-8') as fh:
                text = fh.read()
            if 'See the help file.' in text:
                bad.append(f'{f}: placeholder "See the help file." instead of a description')
            # test 8 question: "(signal) input %ld" - a C format placeholder instead of the port's number
            for d in re.findall(r'<digest>([^<]*)</digest>', text):
                if re.search(r'%[-+ #0]*\d*(?:\.\d+)?(?:l{0,2}|h|z)[diuxXfgeEsc]', d):
                    bad.append(f'{f}: C format placeholder in "{d}"')
                # a first sentence cut off at an abbreviation ("The osc class name (e.g")
                if re.search(r'\b(?:e\.g|i\.e)$', d.strip()):
                    bad.append(f'{f}: text cut off after an abbreviation: "{d}"')
            bad += text_problems(root)
            # the same digest on two objects is a copied header, except for the ~, \u2248, # and % versions of one object
            d, n = re.search(r'<digest>([^<]*)', text).group(1), root.getAttribute('name')
            other = digests.setdefault(d, n)
            if len({re.sub(r'(?<=dcblock)er|[~\u2248#%]$', '', x) for x in (re.sub(r'[~\u2248#%]$', '', n), other)}) > 1:
                bad.append(f'{n}: same digest as {other}: "{d}"')
            for e in root.getElementsByTagName('example'):
                img = e.getAttribute('img')
                if img and not os.path.isfile(os.path.join(ref, 'images', img)):
                    bad.append(f'{f}: example image images/{img} missing')
        except Exception as e:  # noqa: BLE001 - every parse error is a finding
            bad.append(f'{f}: {e}')
    return bad


def main():
    sys.stdout.reconfigure(errors='replace')
    if sys.argv[1:2] == ['--check'] and len(sys.argv) == 3:
        bad = check(sys.argv[2]) + invented()
        for b in bad:
            print(b)
        print(f'reference pages: {len(bad)} problems')
        return 1 if bad else 0
    if sys.argv[1:] == ['--self-test']:
        return self_test()
    if sys.argv[1:] == ['--fresh']:
        try:
            import yaml  # noqa: F401
        except ImportError:
            print('SKIPPED: PyYAML is not installed')
            return 0
        bad = fresh()
        print('\n'.join(bad + [f'reference pages: {len(bad)} out of date']))
        return 1 if bad else 0
    if len(sys.argv) != 1:
        print(__doc__)
        return 2
    write()
    return 0


if __name__ == '__main__':
    sys.exit(main())
