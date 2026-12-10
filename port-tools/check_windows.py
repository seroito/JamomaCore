#!/usr/bin/env python3
"""Find (or fix) patcher windows that open off the screen on Windows.

Usage:  check_windows.py [--fix] FILE_OR_DIR...

Two things from the Mac originals (user test 6, 2026-12-11: the windows opened with "+" in the suite's
/control and /modulate had their title bar above the screen and could not be moved):
  - thispatcher objects that saved a window state (Max 4/5 "savewindow": `window flags ...`, `window size
    9 44 1392 783`, `window exec`, `savewindow 1`). Max replays it when the patcher loads; the size is in
    screen coordinates of the window's content, 44 px from the top fits below the Mac menu bar, but on
    Windows the window's own title and menu bar end above the screen. It also blocks resizing. The fix
    removes the saved state (the thispatcher keeps working; `#N thispatcher ; #Q end ;`), as LitterPower
    did (its CLAUDE.md item 17).
  - window rectangles ("rect", left top width height in every format) with the top edge above TOP px or the
    left edge left of the screen: moved to TOP / LEFT. Size unchanged.
Embedded bpatcher contents are not windows and are skipped.

Without --fix: lists them, exit status 1 when there are any (run it on a built package). With --fix:
writes the changes (used by make_package.py on the package copies only; the suite's
scripts/make_package.py has the same rule).
"""
import json
import os
import sys

TOP = 100.0
LEFT = 0.0


def saved_window_state(box):
    """True if a thispatcher box carries a saved window state."""
    save = box.get('save')
    return (str(box.get('text', '')).split()[:1] == ['thispatcher'] and isinstance(save, list)
            and any(str(x) in ('window', 'savewindow') for x in save))


def walk(patcher, where, found, window=True):
    r = patcher.get('rect')
    if window and isinstance(r, list) and len(r) == 4 and (r[1] < TOP or r[0] < LEFT):
        found.append(('rect', where, patcher))
    for e in patcher.get('boxes', []):
        b = e['box']
        if saved_window_state(b):
            found.append(('thispatcher', where + ' ' + b.get('id', ''), b))
        if 'patcher' in b:
            sub_window = b.get('maxclass') != 'bpatcher'
            walk(b['patcher'], where + ' > ' + str(b.get('text', b.get('id')))[:30], found, sub_window)


def fix(found):
    for kind, _, o in found:
        if kind == 'rect':
            r = o['rect']
            o['rect'] = [max(r[0], LEFT), max(r[1], TOP), r[2], r[3]]
        else:
            o['save'] = ['#N', 'thispatcher', ';', '#Q', 'end', ';']


def check_file(path, do_fix):
    with open(path, encoding='utf-8') as f:
        data = json.load(f)
    found = []
    if 'patcher' in data:
        walk(data['patcher'], os.path.basename(path), found)
    if do_fix and found:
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
    counts = {'rect': 0, 'thispatcher': 0}
    nfiles = 0
    for path in files(args):
        try:
            found = check_file(path, do_fix)
        except ValueError:
            continue    # not JSON (Max 4 text patchers)
        if found:
            nfiles += 1
        for kind, where, o in found:
            counts[kind] += 1
            if not do_fix:
                if kind == 'rect':
                    print('%s: window at %s' % (where, o['rect'][:2]))
                else:
                    print('%s: thispatcher with a saved window state' % where)
    return counts, nfiles


def main():
    sys.stdout.reconfigure(errors='replace')   # Windows console: file names with ≈
    args = sys.argv[1:]
    do_fix = args[:1] == ['--fix']
    if do_fix:
        args = args[1:]
    if not args:
        print(__doc__)
        return 2
    counts, nfiles = run(args, do_fix)
    print('%s %d windows above/left of the screen, %d saved window states, in %d files'
          % ('fixed:' if do_fix else 'to fix:', counts['rect'], counts['thispatcher'], nfiles))
    return 1 if (counts['rect'] or counts['thispatcher']) and not do_fix else 0


if __name__ == '__main__':
    sys.exit(main())
