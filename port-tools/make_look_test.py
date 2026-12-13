#!/usr/bin/env python3
"""Write a small Max 9 patcher that shows the packages' fixed light look on every kind of box (check_light_style.py).

Usage:  make_look_test.py OUT.maxpat

The patcher is built without colours and then gets exactly what the packages' patchers get (style, page, syntax
colours), so it proves the look before many files are judged. An installed Jamoma057 package must be the new one: its
style has the same name, and Max could take an older one instead. The ftm.* boxes (row L7) need FTM. Two windows can be opened from it: a subpatcher, and one with a dark page of its own (light cords). The right
answers are written beside each row. Existing files are not overwritten.
"""
import importlib.util
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROWS = [    # what must be seen, boxes: (maxclass, width, height, more)
    ('object boxes: light grey, name black, arguments dark grey, @attributes blue, their values dark red',
     [('newobj', 330, 22, {'text': 'jit.matrix example 4 char 320 240 @thru 1 @adapt 0', 'numoutlets': 2,
                           'outlettype': ['jit_matrix', '']})]),
    ('object box with its own pink outline (as Jamoma marks the object a help file is about)',
     [('newobj', 90, 22, {'text': 'line~ 0.5', 'color': [0.62, 0.0, 0.36, 1.0], 'numinlets': 2, 'numoutlets': 2,
                          'outlettype': ['signal', 'bang']})]),
    ('messages: light grey, black text',
     [('message', 120, 22, {'text': 'mode fast', 'numinlets': 2, 'numoutlets': 1, 'outlettype': ['']}),
      ('message', 120, 22, {'text': 'own colour', 'numinlets': 2, 'numoutlets': 1, 'outlettype': [''],
                            'bgcolor': [1.0, 1.0, 1.0, 1.0]})]),
    ('number boxes and menu: light grey, black text; text field nearly white',
     [('number', 50, 22, {'numoutlets': 2, 'outlettype': ['', 'bang']}),
      ('flonum', 50, 22, {'numoutlets': 2, 'outlettype': ['', 'bang']}),
      ('umenu', 100, 22, {'items': ['one', ',', 'two'], 'numoutlets': 3, 'outlettype': ['int', '', '']}),
      ('textedit', 110, 22, {'text': 'text field', 'numoutlets': 4, 'outlettype': ['', 'int', '', '']})]),
    ('toggle, button, slider: light; the button blinks orange',
     [('toggle', 24, 24, {'numoutlets': 1, 'outlettype': ['int']}),
      ('button', 24, 24, {'numoutlets': 1, 'outlettype': ['bang']}),
      ('slider', 140, 20, {'numoutlets': 1, 'outlettype': [''], 'orientation': 1})]),
    ('text button and tabs: light grey, black text, also on the chosen tab',
     [('textbutton', 100, 24, {'text': 'button', 'numoutlets': 3, 'outlettype': ['', '', 'int']}),
      ('tab', 200, 24, {'tabs': ['one', 'two', 'three'], 'numoutlets': 3, 'outlettype': ['int', '', '']})]),
    ('FTM boxes without and with their own colour: is the text readable?',
     [('ftm.mess', 110, 20, {'text': ['($1 + 5)'], 'numinlets': 2, 'numoutlets': 1, 'outlettype': ['']}),
      ('ftm.mess', 110, 20, {'text': ['($1 + 5)'], 'numinlets': 2, 'numoutlets': 1, 'outlettype': [''],
                             'bgcolor': [0.478431, 0.709804, 0.317647, 1.0]}),
      ('ftm.object', 120, 20, {'text': 'fmat 2 2', 'numoutlets': 2, 'outlettype': ['', '']})]),
]


def box(i, cls, rect, **kw):
    return {'box': dict({'id': i, 'maxclass': cls, 'patching_rect': [float(x) for x in rect], 'numinlets': 1,
                         'numoutlets': 0}, **kw)}


def cord(a, b):
    return {'patchline': {'source': [a, 0], 'destination': [b, 0]}}


def small(text, **kw):
    """A subpatcher: one comment, two connected objects."""
    return dict({'fileversion': 1, 'rect': [160.0, 160.0, 460.0, 180.0], 'lines': [cord('a', 'b')], 'boxes': [
        box('t', 'comment', [20, 15, 420, 20], text=text),
        box('a', 'newobj', [20, 55, 120, 22], text='metro 500 @active 0', numinlets=2, numoutlets=1,
            outlettype=['bang']),
        box('b', 'newobj', [20, 120, 80, 22], text='print look', numinlets=1)]}, **kw)


def make():
    boxes = [box('title', 'comment', [20, 12, 760, 24], text='Fixed light look: please take a screenshot of this window '
                 '(locked and unlocked)', fontsize=15.0)]
    lines, y = [], 50
    for r, (text, row) in enumerate(ROWS):
        boxes.append(box(f'c{r}', 'comment', [20, y, 760, 20], text=f'L{r + 1}  {text}'))
        x = 50
        for n, (cls, w, h, more) in enumerate(row):
            boxes.append(box(f'r{r}-{n}', cls, [x, y + 22, w, h], **json.loads(json.dumps(more))))
            x += w + 14
        y += 62
    boxes.append(box('panel-text', 'comment', [60, y + 8, 500, 20],
                     text=f'L{len(ROWS) + 1}  black text on a panel without a colour of its own: light grey panel'))
    boxes.append(box('panel', 'panel', [50, y, 560, 36]))
    y += 56
    boxes.append(box('sub-text', 'comment', [20, y, 760, 20], text=f'L{len(ROWS) + 2}  double-click both (locked window): '
                     'the first has a light page, the second a dark page with light cords'))
    boxes.append(box('sub', 'newobj', [50, y + 22, 100, 22], text='p light_page', numinlets=0,
                     patcher=small('light page, black text')))
    boxes.append(box('dark', 'newobj', [170, y + 22, 100, 22], text='p dark_page', numinlets=0,
                     patcher=small('dark page: white text, light cord', bgcolor=[0.36, 0.36, 0.36, 1.0])))
    patcher = {'fileversion': 1, 'appversion': {'major': 9, 'minor': 0, 'revision': 0, 'architecture': 'x64',
                                                'modernui': 1},
               'classnamespace': 'box', 'rect': [80.0, 100.0, 800.0, y + 70.0], 'default_fontname': 'Verdana',
               'default_fontsize': 11.0, 'boxes': boxes, 'lines': lines}
    mod = {}
    for name in ('check_light_style', 'check_contrast'):
        spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, name + '.py'))
        mod[name] = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod[name])
    light, found = mod['check_light_style'], []
    light.walk(patcher, 'test', found, 'Jamoma057')
    light.apply(found, 'Jamoma057')
    contrast = mod['check_contrast']
    contrast.check(patcher, 'test', {'Jamoma057': light.style_file('Jamoma057')}, contrast.THEMES, 4.5, [], do_fix=True)
    return {'patcher': patcher}


def main(argv):
    if len(argv) != 1 or argv[0].startswith('-') or not argv[0].endswith('.maxpat'):
        print(__doc__)
        return 2
    if os.path.exists(argv[0]):
        print(f'{argv[0]} exists; not overwritten')
        return 1
    with open(argv[0], 'w', encoding='utf-8', newline='\n') as f:
        json.dump(make(), f, indent='\t')
        f.write('\n')
    print(f'wrote {argv[0]}')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
