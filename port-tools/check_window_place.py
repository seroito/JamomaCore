#!/usr/bin/env python3
"""Find (or fix) thispatcher objects that bring a window to the front without a jcom.place beside them.

Usage:  check_window_place.py [--fix] FILE_OR_DIR...

Max opens a subpatcher window ("thispatcher" gets "front") at the position saved in the file, on the main
display; with two or three monitors a module's panel ("+" on jcom.ui: /view/panel -> jcom.oscroute -> t front
-> thispatcher) opens far from the module. jcom.place (Jamoma057's own external) moves the window of the patcher
it sits in to its parent window's display. User's request 2026-12-11, after the same approach (lp.mrsnorris
"front") worked in their LitterPower fork with several monitors.

A thispatcher "gets front" from a cord whose source sends the message front:
  - a message box with "front" as one of its comma-separated messages,
  - a trigger (t / trigger) whose argument for that outlet is front,
  - a subpatcher whose outlet (by position, left to right) is fed inside by such a source (p front).
Each such cord needs a cord from the same source outlet into a jcom.place that lies LEFT of the thispatcher:
Max sends from one outlet right to left, so jcom.place runs after the window is open.

--fix adds a hidden jcom.place 80 px left of the thispatcher (as far left as possible if there is no room),
connected to the same source outlet. Used by port-tools/make_package.py on the package copies; the suite's
scripts/make_package.py has the same rule. Without --fix: lists them, exit status 1 if any.
"""
import json
import os
import re
import sys

OBJ = 'jcom.place'


def _words(box):
    t = box.get('text')
    return t.split() if isinstance(t, str) else []


def _boxes(p):
    return {b['box']['id']: b['box'] for b in p.get('boxes', []) if 'id' in b.get('box', {})}


def _lines(p):
    return [l['patchline'] for l in p.get('lines', []) if 'patchline' in l]


def sends_front(box, outlet, depth=0):
    """True if outlet `outlet` of box sends the message front."""
    w = _words(box)
    if box.get('maxclass') == 'message':
        text = box.get('text') if isinstance(box.get('text'), str) else ''
        text = text.split(';')[0]
        return any(part.split()[:1] == ['front'] for part in text.split(','))
    if w and w[0] in ('t', 'trigger'):
        args = w[1:]
        return outlet < len(args) and args[outlet] == 'front'
    sub = box.get('patcher')
    if isinstance(sub, dict) and box.get('maxclass') != 'bpatcher' and depth < 8:
        bs = _boxes(sub)
        outs = sorted((b for b in bs.values() if b.get('maxclass') == 'outlet'),
                      key=lambda b: (b.get('patching_rect') or [0])[0])
        if outlet >= len(outs):
            return False
        oid = outs[outlet]['id']
        return any(l['destination'][0] == oid and l['source'][0] in bs
                   and sends_front(bs[l['source'][0]], l['source'][1], depth + 1) for l in _lines(sub))
    return False


def walk(patcher, where, found):
    bs = _boxes(patcher)
    lines = _lines(patcher)
    for l in lines:
        dst = bs.get(l['destination'][0])
        src = bs.get(l['source'][0])
        if not dst or not src or _words(dst)[:1] != ['thispatcher'] or not sends_front(src, l['source'][1]):
            continue
        x = (dst.get('patching_rect') or [0])[0]
        ok = any(m['source'] == l['source'] and _words(bs.get(m['destination'][0], {}))[:1] == [OBJ]
                 and (bs[m['destination'][0]].get('patching_rect') or [0])[0] < x for m in lines)
        if not ok:
            found.append((where, patcher, l['source'], dst))
    for b in bs.values():
        if isinstance(b.get('patcher'), dict):
            walk(b['patcher'], f'{where}/{str(b.get("text", b.get("maxclass")))[:30]}', found)


def fix(found):
    for where, patcher, source, tp in found:
        bs = _boxes(patcher)
        n = max([int(m.group(1)) for i in bs for m in [re.fullmatch(r'obj-(\d+)', i)] if m] + [0]) + 1
        r = tp.get('patching_rect') or [0, 0, 0, 0]
        x = r[0] - 80.0 if r[0] >= 80.0 else 0.0
        if x >= r[0]:
            print(f'warning: {where}: thispatcher at x {r[0]}, no room for {OBJ} left of it')
            continue
        patcher['boxes'].append({'box': {
            'id': f'obj-{n}', 'maxclass': 'newobj', 'text': OBJ, 'hidden': 1,
            'numinlets': 1, 'numoutlets': 0, 'patching_rect': [x, r[1], 70.0, 22.0]}})
        patcher.setdefault('lines', []).append({'patchline': {'source': list(source),
                                                              'destination': [f'obj-{n}', 0]}})


def check_file(path, do_fix):
    try:
        with open(path, encoding='utf-8') as f:
            data = json.load(f)
    except (OSError, ValueError):
        return []
    found = []
    walk(data.get('patcher', {}), path, found)
    if found and do_fix:
        fix(found)
        with open(path, 'w', encoding='utf-8', newline='\n') as f:
            json.dump(data, f, indent='\t', ensure_ascii=False)
            f.write('\n')
    return found


def files(args):
    for a in args:
        if os.path.isdir(a):
            for dp, dn, fn in os.walk(a):
                for f in sorted(fn):
                    if f.endswith(('.maxpat', '.maxhelp')):
                        yield os.path.join(dp, f)
        else:
            yield a


def run(args, do_fix=False):
    """Returns (thispatchers without jcom.place, files)."""
    n = nfiles = 0
    for path in files(args):
        found = check_file(path, do_fix)
        if found:
            nfiles += 1
            n += len(found)
            if not do_fix:
                for where, _p, source, tp in found:
                    print(f'{where}: thispatcher {tp.get("id")} gets front from {source[0]} outlet {source[1]}')
    return n, nfiles


def main():
    sys.stdout.reconfigure(errors='replace')
    args = sys.argv[1:]
    do_fix = '--fix' in args
    args = [a for a in args if a != '--fix']
    if not args or any(a.startswith('-') or not os.path.exists(a) for a in args):   # no check that passes on nothing
        print(__doc__)
        return 2
    n, nfiles = run(args, do_fix)
    print(f"{'fixed' if do_fix else 'to fix'}: {n} thispatcher front cords without {OBJ}, in {nfiles} files")
    return 1 if n and not do_fix else 0


if __name__ == '__main__':
    sys.exit(main())
