#!/usr/bin/env python3
"""Find (or fix) module labels that have no text colour of their own.

Usage:  check_label_colors.py [--fix] FILE_OR_DIR...

A label here is a comment shown in presentation whose position lies on the module's jcom.ui (the light grey
background jcom.ui paints itself). Jamoma 0.5.7 left their colour unset: Max 5 drew such comments black.
Max 9 takes the colour from the theme, so with a dark theme the labels are light grey on light grey
(user test 4, 2026-12-10: /mixpad, /multioutput in the suite demo). The fix gives exactly these labels
Jamoma's original black, which reads on jcom.ui with every theme. Comments outside jcom.ui, comments only in
the patching view and comments with their own textcolor stay as they are.

Without --fix: lists the labels, exit status 1 when there are any (run it on a built package; the sources
keep Jamoma's original files). With --fix: writes the colour into the files (used by make_package.py on the
package copies only).
"""
import json
import os
import sys

BLACK = [0.0, 0.0, 0.0, 1.0]


def rect(box):
    return box.get('presentation_rect') or box.get('patching_rect')


def labels(patcher, where, found):
    """Append (where, box) for every unset label; recurse into subpatchers."""
    boxes = [b['box'] for b in patcher.get('boxes', [])]
    uis = [rect(b) for b in boxes if b.get('maxclass') == 'jcom.ui' and rect(b)]
    for b in boxes:
        if 'patcher' in b:
            labels(b['patcher'], where + ' > ' + str(b.get('text', b.get('id'))), found)
        if b.get('maxclass') != 'comment' or not b.get('presentation') or 'textcolor' in b:
            continue
        x, y = (b.get('presentation_rect') or [0, 0])[:2]
        if any(r[0] <= x < r[0] + r[2] and r[1] <= y < r[1] + r[3] for r in uis):
            found.append((where, b))


def check_file(path, fix):
    with open(path, encoding='utf-8') as f:
        data = json.load(f)
    found = []
    labels(data.get('patcher', {}), os.path.basename(path), found)
    if fix and found:
        for _, b in found:
            b['textcolor'] = list(BLACK)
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


def run(args, fix=False, quiet=False):
    total = nfiles = 0
    for path in files(args):
        try:
            found = check_file(path, fix)
        except ValueError:
            continue    # not JSON (Max 4 text patchers); check_patcher_structure.py reports those
        if found:
            nfiles += 1
            total += len(found)
            if not quiet and not fix:
                for where, b in found:
                    print('%s: label %s %r has no textcolor' % (where, b.get('id'), str(b.get('text', ''))[:30]))
    return total, nfiles


def main():
    sys.stdout.reconfigure(errors='replace')   # Windows console: file names with ≈
    args = sys.argv[1:]
    fix = args[:1] == ['--fix']
    if fix:
        args = args[1:]
    if not args:
        print(__doc__)
        return 2
    total, nfiles = run(args, fix)
    print('%s %d labels in %d files' % ('coloured' if fix else 'unset:', total, nfiles))
    return 1 if total and not fix else 0


if __name__ == '__main__':
    sys.exit(main())
