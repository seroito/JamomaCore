#!/usr/bin/env python3
"""Find (or fix) theme-coloured controls in a package: the 2014 light look through a package style.

Usage:  check_light_style.py [--fix] [--style NAME] PACKAGE_DIR

User test 6, 2026-12-11: number boxes, toggles, menus ... that have no colours of their own are drawn by
Max 9's dark theme, deep black in the light module panels of Jamoma 0.5.7 and the ag.granular.suite
(written for Max 5/6, whose defaults were light). The user chose "A": the original light look.

The fix, in package copies only:
  - PACKAGE_DIR/styles/NAME.maxstyle (default NAME: the package folder's name) with one section per class:
    number, flonum, toggle, button, umenu, textedit. A section only sets Max 9's style slots, which the
    object maps to its colour attributes (refpages, dynamiccolor_default): number textcolor ->
    textcolor_inverse, tricolor -> accentcolor, htricolor -> selectioncolor; toggle checkedcolor -> color,
    uncheckedcolor -> elementcolor; button blinkcolor -> color, outlinecolor -> elementcolor; umenu
    bgfillcolor, textcolor -> textcolor_inverse; textedit bordercolor -> elementcolor. Other classes
    (newobj, message, comment, panels) are not in the style and stay as they are.
  - every patcher (and subpatcher) in patchers/ and help/ without a style of its own gets "style": NAME.
    Colours set on an object keep priority over the style, so the authors' own colours stay.
  - every patcher with "style": NAME also carries the style itself in its "styles" list, as Max 9 saves it
    (survey of the user's Max 9 packages, 2026-12-11: 1050 patchers that name a style carry it, 23 do not;
    user test 7: controls still drawn by the theme with only the name and styles/NAME.maxstyle).
  - textbutton draws with Live colours (live_control_*), which a style cannot set: a textbutton without a
    bgcolor gets the 2014 grey, black text and orange when on, explicitly.

Without --fix: lists what is missing, exit status 1 if anything (run it on a built package). With --fix:
writes it (port-tools/make_package.py; the suite's scripts/make_package.py has the same rule).
"""
import json
import os
import sys

GREY, PAPER, BORDER = [0.87, 0.87, 0.87, 1.0], [0.97, 0.97, 0.97, 1.0], [0.39, 0.39, 0.39, 1.0]
BLACK, DARK, ORANGE = [0.0, 0.0, 0.0, 1.0], [0.2, 0.2, 0.2, 1.0], [1.0, 0.5, 0.0, 1.0]
_NUMBER = {'bgcolor': GREY, 'textcolor_inverse': BLACK, 'accentcolor': BORDER, 'selectioncolor': ORANGE}
SECTIONS = {
    'number': _NUMBER, 'flonum': dict(_NUMBER),
    'toggle': {'bgcolor': GREY, 'color': DARK, 'elementcolor': [0.75, 0.75, 0.75, 1.0]},
    'button': {'bgcolor': GREY, 'color': ORANGE, 'elementcolor': BORDER},
    'umenu': {'bgfillcolor': {'type': 'color', 'color': GREY, 'color1': GREY, 'color2': GREY,
                              'angle': 270.0, 'proportion': 0.39},
              'textcolor_inverse': BLACK, 'color': BORDER, 'elementcolor': BORDER},
    'textedit': {'bgcolor': PAPER, 'textcolor_inverse': BLACK, 'elementcolor': BORDER},
}
TEXTBUTTON = {'bgcolor': [0.83, 0.83, 0.83, 1.0], 'textcolor': BLACK, 'bgoncolor': ORANGE, 'textoncolor': BLACK}


def style_file(name):
    return dict({'name': name, 'parentstyle': '', 'multi': 0}, **SECTIONS)


def embedded(patcher, name):
    return any(isinstance(s, dict) and s.get('name') == name for s in patcher.get('styles') or [])


def walk(patcher, where, found, name):
    if not patcher.get('style'):
        found.append(('patcher', where, patcher))
    elif patcher['style'] == name and not embedded(patcher, name):
        found.append(('embed', where, patcher))
    for b in patcher.get('boxes', []):
        b = b.get('box', {})
        if b.get('maxclass') == 'textbutton' and 'bgcolor' not in b:
            found.append(('textbutton', f'{where} {b.get("id")}', b))
        if isinstance(b.get('patcher'), dict):
            walk(b['patcher'], f'{where}/{str(b.get("text", b.get("maxclass")))[:30]}', found, name)


def run(pkg, name=None, do_fix=False):
    """Returns (problems, counts): problems = text lines left after the run."""
    name = name or os.path.basename(os.path.normpath(pkg))
    problems, counts = [], {'patcher': 0, 'embed': 0, 'textbutton': 0, 'files': 0}
    sf = os.path.join(pkg, 'styles', name + '.maxstyle')
    try:
        with open(sf, encoding='utf-8') as f:
            st = json.load(f)
        missing = [k for k in SECTIONS if k not in st] + ([] if st.get('name') == name else ['name'])
    except (OSError, ValueError):
        missing = ['file']
    if missing and do_fix:
        os.makedirs(os.path.dirname(sf), exist_ok=True)
        with open(sf, 'w', encoding='utf-8', newline='\n') as f:
            json.dump(style_file(name), f, indent='\t')
            f.write('\n')
    elif missing:
        problems.append(f'{sf}: missing {", ".join(missing)}')
    for sub in ('patchers', 'help'):
        for dp, dn, fn in os.walk(os.path.join(pkg, sub)):
            for fname in sorted(fn):
                if not fname.endswith(('.maxpat', '.maxhelp')):
                    continue
                path = os.path.join(dp, fname)
                try:
                    with open(path, encoding='utf-8') as f:
                        data = json.load(f)
                except (OSError, ValueError):
                    continue
                found = []
                walk(data.get('patcher', {}), os.path.relpath(path, pkg), found, name)
                if not found:
                    continue
                counts['files'] += 1
                for kind, where, obj in found:
                    counts[kind] += 1
                    if do_fix and kind in ('patcher', 'embed'):
                        obj['style'] = name
                        if not embedded(obj, name):
                            obj.setdefault('styles', []).append(style_file(name))
                    elif do_fix:
                        for k, v in TEXTBUTTON.items():
                            obj.setdefault(k, list(v))
                    else:
                        problems.append(f'{where}: ' + {'patcher': 'no style', 'embed': 'style not embedded',
                                                        'textbutton': 'textbutton without colours'}[kind])
                if do_fix:
                    with open(path, 'w', encoding='utf-8', newline='\n') as f:
                        json.dump(data, f, indent='\t', ensure_ascii=False)
                        f.write('\n')
    return problems, counts


def main():
    sys.stdout.reconfigure(errors='replace')
    args = sys.argv[1:]
    do_fix = '--fix' in args
    args = [a for a in args if a != '--fix']
    name = None
    if '--style' in args:
        i = args.index('--style')
        name = args[i + 1]
        del args[i:i + 2]
    if len(args) != 1 or args[0].startswith('-'):
        print(__doc__)
        return 2
    if not os.path.isdir(os.path.join(args[0], 'patchers')):
        print(f'check_light_style.py: {args[0]}: not a package (no patchers folder)')
        return 2
    problems, c = run(args[0], name, do_fix)
    for p in problems[:50]:
        print(p)
    if len(problems) > 50:
        print(f'... {len(problems) - 50} more')
    print(f"{'fixed' if do_fix else 'to fix'}: {c['patcher']} patchers without a style, {c['embed']} with the "
          f"style not embedded, {c['textbutton']} "
          f"textbuttons without colours, in {c['files']} files")
    return 1 if problems else 0


if __name__ == '__main__':
    sys.exit(main())
