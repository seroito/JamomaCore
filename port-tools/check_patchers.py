#!/usr/bin/env python3
"""Check the patchers of a Max package against what Max 9 has.

    python3 -I port-tools/check_patchers.py survey MAXDIR OUT.json
        Read-only survey of a Max 9 install (or a Packages folder): object names from refpages
        (*.maxref.xml), externals (*.mxe64/*.mxe/*.mxo), abstractions (*.maxpat under patchers/), the
        `max objectfile OLD NEW` aliases from init/*.txt, and the file names of scripts and media.

    python3 -I port-tools/check_patchers.py check PACKAGE NAMES.json [NAMES.json ...] [-v]
        Every .maxpat/.maxhelp/.json patcher in PACKAGE (with its subpatchers): object classes, files the
        boxes load (bpatcher name, js/jsui script, fpic/pictctrl/pictslider/matrixctrl/... pictures), fonts.
        Reports per class: UNKNOWN (neither Max 9, the surveyed packages, nor PACKAGE has it), CASE (exists
        only with other upper/lower case), ALIAS (Max 9 maps the name to another object: behaviour may
        differ), MISSING FILE, and fonts that Windows lacks.

    python3 -I port-tools/check_patchers.py own PACKAGE [--known FILE]
        Needs no survey (CI): every jcom.* class a patcher of PACKAGE uses must be one of PACKAGE's own
        externals or abstractions (all jcom.* names are Jamoma's). Exceptions with their reason in FILE
        (one name per line, then # reason). User test 7: the jcom.midi.in# help used jcom.log#, which never
        existed, and a print behind it showed nothing.

Names that PACKAGE defines itself count as known: its externals, its abstractions, and the classes the
Jamoma library registers in every external (JAMOMA_LIBRARY_CLASSES below). Only reads files.
"""
import json, os, re, sys
from collections import defaultdict

JAMOMA_LIBRARY_CLASSES = {'jcom.send', 'jcom.receive', 'jcom.send~', 'jcom.receive~', 'jcom.receivemaster'}
# box classes Max draws itself: not objects to look up
BUILTIN_BOXES = {'newobj', 'message', 'comment', 'inlet', 'outlet', 'bpatcher', 'patcher', 'p'}
# Max's operator objects: in the kernel, their refpages have other file names (Windows forbids * / < > |)
OPERATORS = {'+', '-', '*', '/', '%', '==', '!=', '<', '>', '<=', '>=', '&&', '||', '&', '|', '<<', '>>',
             '!-', '!/', '+~', '-~', '*~', '/~', '%~', '!-~', '!/~', '==~', '!=~', '<~', '>~', '<=~', '>=~'}
# Mac fonts with no Windows counterpart of the same name (Max substitutes: layout may change)
MAC_FONTS = {'lucida grande', 'geneva', 'monaco', 'helvetica', 'helvetica neue', 'chicago', 'charcoal',
             'sathu', 'menlo', 'sf pro', 'sf pro text', 'ableton sans medium'}
# Max's everyday short names (init/*-objectmappings.txt): not worth reporting as aliases
ABBREVIATIONS = {'t', 'sel', 'r', 's', 'i', 'f', 'b', 'v', 'del', 'pv', 'pak', 'qlim', 'route~'}
PICTURE_ATTRS = ('pic', 'pict', 'picture', 'bkgndpict', 'knobpict', 'imagefile', 'image')


def survey(maxdir, out):
    exist, alias, files = set(), {}, set()
    for root, dirs, names in os.walk(maxdir):
        for f in names:
            low = f.lower()
            if low.endswith('.maxref.xml'):
                exist.add(f[:-len('.maxref.xml')])
            elif low.endswith(('.mxe64', '.mxe', '.mxo')):
                exist.add(f.rsplit('.', 1)[0])
            elif low.endswith('.maxpat') and (os.sep + 'patchers') in root:
                exist.add(f[:-len('.maxpat')])
            elif low.endswith('.txt') and os.path.basename(root) == 'init':
                for line in open(os.path.join(root, f), encoding='latin-1'):
                    m = re.match(r'\s*max\s+objectfile\s+(\S+)\s+(\S+?);?\s*$', line)
                    if m:
                        alias[m.group(1)] = m.group(2)
            if low.endswith(('.js', '.png', '.jpg', '.jpeg', '.gif', '.pct', '.pict', '.tif', '.tiff', '.svg',
                             '.bmp', '.maxpat', '.json', '.txt', '.xml', '.aif', '.aiff', '.wav', '.mov')):
                files.add(f)
    json.dump({'exist': sorted(exist), 'alias': alias, 'files': sorted(files)}, open(out, 'w'), indent=0)
    print(f'{len(exist)} objects, {len(alias)} aliases, {len(files)} files -> {out}')


def boxes(patcher, path=()):
    for b in patcher.get('boxes', []):
        box = b.get('box', b)
        yield box, path
        sub = box.get('patcher')
        if isinstance(sub, dict):
            yield from boxes(sub, path + (box.get('text') or box.get('maxclass', ''),))


def object_class(box):
    mc = box.get('maxclass', '')
    if mc == 'newobj':
        text = (box.get('text') or '').strip()
        return text.split()[0] if text else ''
    return mc


def check(package, name_files, verbose):
    exist, alias, files = set(), {}, set()
    for nf in name_files:
        d = json.load(open(nf))
        exist |= set(d['exist'])
        alias.update(d['alias'])
        files |= set(d.get('files', []))
    own_files, own_objects = set(), set(JAMOMA_LIBRARY_CLASSES)
    patchers = []
    for root, dirs, names in os.walk(package):
        for f in names:
            own_files.add(f)
            low = f.lower()
            if low.endswith(('.mxe64', '.mxe', '.mxo')):
                own_objects.add(f.rsplit('.', 1)[0])
            elif low.endswith('.maxpat'):
                own_objects.add(f[:-len('.maxpat')])
            if low.endswith(('.maxpat', '.maxhelp')):
                patchers.append(os.path.join(root, f))
    all_files = files | own_files
    lower_known = {n.lower(): n for n in exist | own_objects}

    found = defaultdict(lambda: defaultdict(set))     # kind -> item -> set(patcher)
    classes = defaultdict(set)
    for p in sorted(patchers):
        rel = os.path.relpath(p, package)
        try:
            top = json.load(open(p, encoding='utf-8'))['patcher']
        except Exception as e:                          # noqa: BLE001 - report every unreadable file
            found['UNREADABLE'][f'{e.__class__.__name__}: {e}'].add(rel)
            continue
        for box, _ in boxes(top):
            cls = object_class(box)
            if not cls:
                continue
            classes[cls].add(rel)
            name = cls[:-len('.maxpat')] if cls.endswith('.maxpat') else cls     # Max accepts the extension
            if name not in BUILTIN_BOXES | OPERATORS and name not in exist and name not in own_objects:
                if name in alias:
                    if name in ABBREVIATIONS or name.rstrip('~') in OPERATORS:
                        continue
                    found['ALIAS'][f'{name} -> {alias[name]}'].add(rel)
                elif name.lower() in lower_known:
                    found['CASE'][f'{name} (exists as {lower_known[name.lower()]})'].add(rel)
                else:
                    found['UNKNOWN'][name].add(rel)
            # files the box loads
            wanted = []
            # an embedded bpatcher (embed 1, content in the box) needs no file; its name only labels it
            # (false alarm found 2026-12-09: stereo-out_channel_wrap.maxpat in the suite's control/modulate)
            if cls == 'bpatcher' and box.get('name') and not (box.get('embed') and 'patcher' in box):
                wanted.append(box['name'])
            if cls in ('js', 'jsui', 'v8', 'v8ui'):
                text = (box.get('text') or '').split()
                if cls in ('js', 'v8') and len(text) > 1:
                    wanted.append(text[1])
                if box.get('filename'):
                    wanted.append(box['filename'])
            for a in PICTURE_ATTRS:
                v = box.get(a)
                if isinstance(v, str) and v and v != '<none>':
                    wanted.append(v)
            for w in wanted:
                base = os.path.basename(w.replace('\\', '/'))
                cand = {base, base + '.js'} if cls in ('js', 'jsui', 'v8', 'v8ui') else \
                       ({base} if '.' in base else {base, base + '.maxpat'})
                if not (cand & all_files):
                    found['MISSING FILE'][f'{cls}: {w}'].add(rel)
            font = box.get('fontname')
            if isinstance(font, str) and font.lower() in MAC_FONTS:
                found['MAC FONT'][font].add(rel)
        font = top.get('default_fontname')
        if isinstance(font, str) and font.lower() in MAC_FONTS:
            found['MAC FONT'][font + ' (patcher default)'].add(rel)

    print(f'{len(patchers)} patchers, {len(classes)} object classes')
    for kind in ('UNREADABLE', 'UNKNOWN', 'CASE', 'ALIAS', 'MISSING FILE', 'MAC FONT'):
        items = found.get(kind, {})
        print(f'\n== {kind}: {len(items)}')
        for item, where in sorted(items.items(), key=lambda kv: (-len(kv[1]), kv[0])):
            w = sorted(where)
            more = '' if verbose or len(w) <= 3 else f' (+{len(w) - 3} more)'
            print(f'  {item}  [{len(w)}]  {", ".join(w if verbose else w[:3])}{more}')
    return 1 if found.get('UNKNOWN') or found.get('MISSING FILE') or found.get('UNREADABLE') else 0


def own(package, known_file=None):
    known = set()
    if known_file:
        with open(known_file, encoding='utf-8') as f:
            known = {l.split('#')[0].strip() for l in f if l.split('#')[0].strip()}
    own_objects, patchers = set(JAMOMA_LIBRARY_CLASSES), []
    for root, dirs, names in os.walk(package):
        for f in names:
            low = f.lower()
            if low.endswith(('.mxe64', '.mxe', '.mxo')):
                own_objects.add(f.rsplit('.', 1)[0])
            elif low.endswith('.maxpat'):
                own_objects.add(f[:-len('.maxpat')])
            if low.endswith(('.maxpat', '.maxhelp')):
                patchers.append(os.path.join(root, f))
    own_lower = {n.lower() for n in own_objects}      # Windows finds files in any case (jcom.envExp)
    missing = defaultdict(set)
    for p in sorted(patchers):
        try:
            top = json.load(open(p, encoding='utf-8'))['patcher']
        except Exception:                               # noqa: BLE001 - "check" reports unreadable files
            continue
        for box, _ in boxes(top):
            cls = object_class(box)
            name = cls[:-len('.maxpat')] if cls.endswith('.maxpat') else cls
            if name.startswith('jcom.') and name.lower() not in own_lower and name not in known:
                missing[name].add(os.path.relpath(p, package))
    for name, where in sorted(missing.items()):
        print(f'{name}: not in the package, used in {", ".join(sorted(where)[:3])}')
    unused = sorted(n for n in known if n.lower() in own_lower)
    for n in unused:
        print(f'{n}: in the known list but in the package now (remove it from the list)')
    print(f'{len(patchers)} patchers, {len(missing)} jcom classes not in the package')
    return 1 if missing or unused or not patchers else 0


if __name__ == '__main__':
    sys.stdout.reconfigure(errors='replace')   # Windows console: names with ≈
    args = [a for a in sys.argv[1:] if a != '-v']
    if len(args) == 3 and args[0] == 'survey':
        survey(args[1], args[2])
    elif len(args) in (2, 4) and args[0] == 'own' and not args[1].startswith('-') and \
            (len(args) == 2 or args[2] == '--known'):
        sys.exit(own(args[1], args[3] if len(args) == 4 else None))
    elif len(args) >= 3 and args[0] == 'check':
        sys.exit(check(args[1], args[2:], '-v' in sys.argv))
    else:
        print(__doc__)
        sys.exit(2)
