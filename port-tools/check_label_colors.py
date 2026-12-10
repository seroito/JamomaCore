#!/usr/bin/env python3
"""Find (or fix) module labels whose colours are not their own.

Usage:  check_label_colors.py [--fix] FILE_OR_DIR...

A label here is a comment shown in presentation whose position lies on the module's jcom.ui (the background
jcom.ui paints itself, light grey 0.933 unless the module sets another colour). Jamoma 0.5.7 left their
colours unset: Max 5 drew such comments black on no background. Max 9 takes the text colour from the theme,
so with a dark theme the labels are light grey on light grey (user test 4, 2026-12-10: /mixpad,
/multioutput in the suite demo). The fix gives each such label
  - a background: the colour actually behind it in the module (jcom.ui's bgcolor if opaque, else the
    patcher's bgcolor if opaque, else jcom.ui's default 0.933 grey). Invisible in the module, and it keeps
    the label readable in the patching view, where Max 9's editing background is dark (user's choice);
  - a text colour if it has none: black on a light background (Jamoma's original), white on a dark one.
Labels that already have a background, or their own light text colour, stay as they are, as do comments
outside jcom.ui and comments only in the patching view.

Without --fix: lists the labels, exit status 1 when there are any (run it on a built package; the sources
keep Jamoma's original files). With --fix: writes the colours into the files (used by make_package.py on
the package copies only; the suite's scripts/make_package.py has the same rule).
"""
import json
import os
import sys

BLACK = [0.0, 0.0, 0.0, 1.0]
WHITE = [1.0, 1.0, 1.0, 1.0]
UI_DEFAULT = [0.933, 0.933, 0.933, 1.0]     # jcom.ui's bgcolor default (jcom.ui.cpp)


def rect(box):
    return box.get('presentation_rect') or box.get('patching_rect')


def opaque(color):
    return isinstance(color, list) and len(color) == 4 and color[3] >= 1.0


def light(color):
    return 0.299 * color[0] + 0.587 * color[1] + 0.114 * color[2] >= 0.5


def labels(patcher, where, found):
    """Append (where, box, background) for every label to fix; recurse into subpatchers."""
    boxes = [b['box'] for b in patcher.get('boxes', [])]
    uis = []
    for b in boxes:
        if b.get('maxclass') == 'jcom.ui' and rect(b):
            bg = b.get('bgcolor') if opaque(b.get('bgcolor')) else \
                 patcher.get('bgcolor') if opaque(patcher.get('bgcolor')) else UI_DEFAULT
            uis.append((rect(b), list(bg)))
    for b in boxes:
        if 'patcher' in b:
            labels(b['patcher'], where + ' > ' + str(b.get('text', b.get('id'))), found)
        if b.get('maxclass') != 'comment' or not b.get('presentation') or 'bgcolor' in b:
            continue
        if 'textcolor' in b and light(b['textcolor']):
            continue    # the module's author chose light text, for a dark place
        x, y = (b.get('presentation_rect') or [0, 0])[:2]
        for r, bg in uis:
            if r[0] <= x < r[0] + r[2] and r[1] <= y < r[1] + r[3]:
                found.append((where, b, bg))
                break


def check_file(path, fix):
    with open(path, encoding='utf-8') as f:
        data = json.load(f)
    found = []
    labels(data.get('patcher', {}), os.path.basename(path), found)
    if fix and found:
        for _, b, bg in found:
            b['bgcolor'] = list(bg)
            if 'textcolor' not in b:
                b['textcolor'] = list(BLACK if light(bg) else WHITE)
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
                for where, b, bg in found:
                    print('%s: label %s %r has no %s' % (where, b.get('id'), str(b.get('text', ''))[:30],
                                                         'bgcolor' if 'textcolor' in b else 'textcolor, bgcolor'))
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
    print('%s %d labels in %d files' % ('coloured' if fix else 'to fix:', total, nfiles))
    return 1 if total and not fix else 0


if __name__ == '__main__':
    sys.exit(main())
