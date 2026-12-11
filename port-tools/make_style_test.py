#!/usr/bin/env python3
"""Write a Max 9 test patcher that shows which colours win: the Max theme, a package style, or colours set on
the object.

Usage:  make_style_test.py OUT.maxpat [STYLE]      (STYLE default: ag.granular.suite; also e.g. Jamoma057)

Test 7 (user, 2026-12-11): number boxes and toggles were still deep black although the packages give their
patchers a light style. The user's Max 9 follows the Ableton Live theme (followlivetheme), whose control colours
are darker than any Max theme. The patcher shows four rows of the same controls (number, flonum, toggle, umenu,
textedit, button):
  1. nothing set: the theme's colours;
  2. "style" STYLE on each box;
  3. colours set on each box (the style's light grey), as a reference that must always look light;
  4. inside a bpatcher whose patcher has "style" STYLE: what the packages do (make_package.py light_style).
If row 4 looks like row 3, the package style works; if like row 1, the theme wins over the style. The style
must be installed (the package's styles/ folder in Max's Packages). Nothing is written but OUT.
"""
import json
import os
import sys

GREY, BLACK, BORDER = [0.87, 0.87, 0.87, 1.0], [0.0, 0.0, 0.0, 1.0], [0.39, 0.39, 0.39, 1.0]
CONTROLS = [  # maxclass, width, explicit colours (row 3)
    ('number', 50, {'bgcolor': GREY, 'textcolor': BLACK}),
    ('flonum', 50, {'bgcolor': GREY, 'textcolor': BLACK}),
    ('toggle', 20, {'bgcolor': GREY, 'checkedcolor': [0.2, 0.2, 0.2, 1.0], 'uncheckedcolor': [0.75, 0.75, 0.75, 1.0]}),
    ('umenu', 80, {'bgfillcolor_type': 'color', 'bgfillcolor_color': GREY, 'textcolor': BLACK}),
    ('textedit', 80, {'bgcolor': [0.97, 0.97, 0.97, 1.0], 'textcolor': BLACK}),
    ('button', 20, {'bgcolor': GREY}),
]


def row(y, prefix, extra):
    boxes, x = [], 220
    for n, (cls, w, colours) in enumerate(CONTROLS):
        b = {'id': f'{prefix}-{n}', 'maxclass': cls, 'numinlets': 1, 'numoutlets': 1, 'outlettype': [''],
             'patching_rect': [x, y, w, 22]}
        if cls == 'umenu':
            b.update({'items': ['one', ',', 'two'], 'numoutlets': 3, 'outlettype': ['int', '', '']})
        b.update(extra(cls, colours))
        boxes.append({'box': b})
        x += w + 15
    return boxes


def comment(i, y, text):
    return {'box': {'id': f'c-{i}', 'maxclass': 'comment', 'text': text, 'numinlets': 1, 'numoutlets': 0,
                    'patching_rect': [10, y, 205, 22]}}


def make(style):
    boxes = [comment(0, 10, f'Which colours win? (style "{style}")'),
             comment(1, 50, '1 theme only (nothing set)'), comment(2, 90, '2 style on each box'),
             comment(3, 130, '3 colours set on each box'), comment(4, 170, '4 bpatcher with the style')]
    boxes += row(50, 'theme', lambda c, col: {})
    boxes += row(90, 'boxstyle', lambda c, col: {'style': style})
    boxes += row(130, 'colours', lambda c, col: dict(col))
    inner = {'fileversion': 1, 'rect': [0, 0, 500, 40], 'style': style, 'boxes': row(5, 'inner', lambda c, col: {}),
             'lines': []}
    for b in inner['boxes']:
        b['box']['patching_rect'][0] -= 220
    boxes.append({'box': {'id': 'bp', 'maxclass': 'bpatcher', 'embed': 1, 'numinlets': 0, 'numoutlets': 0,
                          'patching_rect': [220, 165, 500, 34], 'patcher': inner}})
    return {'patcher': {'fileversion': 1, 'appversion': {'major': 9, 'minor': 0, 'revision': 0,
                                                          'architecture': 'x64', 'modernui': 1},
                        'rect': [100, 100, 760, 240], 'boxes': boxes, 'lines': []}}


def main(argv):
    if not argv or len(argv) > 2 or any(a.startswith('-') for a in argv) or not argv[0].endswith('.maxpat'):
        print(__doc__)
        return 2
    out = argv[0]
    if os.path.dirname(out) and not os.path.isdir(os.path.dirname(out)):
        print(__doc__)
        return 2
    with open(out, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(make(argv[1] if len(argv) > 1 else 'ag.granular.suite'), f, indent=1)
    print(f'wrote {out}')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
