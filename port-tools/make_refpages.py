#!/usr/bin/env python3
"""Write Max 9 reference pages (<object>.maxref.xml) for the jcom.* objects of Jamoma057.

    python3 -I port-tools/make_refpages.py           write port-tools/package/docs/refpages/jamoma057/
    python3 -I port-tools/make_refpages.py --check PACKAGE_DIR
                                                     every external of PACKAGE_DIR/externals has a page in
                                                     PACKAGE_DIR/docs/refpages/jamoma057, and every page parses

Why (audit 2026-12-11, A1): Jamoma's help-file header (jcom.maxhelpui) opens `; max htmlref <name>`, which finds
<name>.html; the jmod.* modules have those, the jcom.* objects have neither an HTML page nor a Max reference page,
so their reference link, the reference sidebar and right-click "Open Reference" show nothing. Max 9 finds a
package's reference pages in docs/ (subfolders allowed, as Gen and Data Knot do).

Sources (all in this repository, unchanged):
  - the description each help file gives its header (jcom.maxhelpui @description), for every object;
  - the object's .maxref.yml (21 objects; Jamoma's own reference sources): inlets, outlets, arguments, messages,
    attributes, see also (PyYAML, so the pages are generated here and committed, not in CI);
  - for objects without one: the messages and attributes its C source registers (class_addmethod, CLASS_ATTR_*,
    jamoma_class_attr_new), without the internal ones (A_CANT, assist, dsp ...).
The pages are committed in port-tools/package/docs/refpages/jamoma057 and copied by make_package.py; rerun this
script when a source changes. jcom.place has its own data below (Jamoma057's own external).
"""
import glob
import json
import os
import re
import sys
import xml.dom.minidom
from xml.sax.saxutils import escape

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'port-tools', 'package', 'docs', 'refpages', 'jamoma057')
HELP = os.path.join(ROOT, 'Modular', 'Max', 'documentation', 'jamoma-help')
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
                 "(2026); the package scripts add it beside every thispatcher that gets front."),
        'messages': [('front', 'Move this patcher\'s window to the display of its parent window'),
                     ('place', 'Same as front'), ('bang', 'Same as front')],
        'inputs': [('left', 'front, place or bang')],
        'seealso': ['thispatcher', 'pcontrol'],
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
    d = source_dir(name)
    msgs, attrs = [], []
    if not d:
        return msgs, attrs
    code = ''
    for f in sorted(glob.glob(os.path.join(d, '*.c')) + glob.glob(os.path.join(d, '*.cpp'))):
        with open(f, encoding='utf-8', errors='replace') as fh:
            code += fh.read()
    code = re.sub(r'//[^\n]*|/\*.*?\*/', '', code, flags=re.S)
    for m in re.finditer(r'class_addmethod\s*\([^,]+,[^,]+,\s*"([^"]+)"\s*,\s*([^)]*)\)', code):
        n, a = m.group(1), m.group(2)
        if 'A_CANT' in a or n in SKIP_METHODS or n in [x for x, _ in msgs]:
            continue
        msgs.append((n, a.replace('0L', '').replace(', 0', '').strip(' ,')))
    for m in re.finditer(r'(?:CLASS_ATTR_[A-Z_]+|jamoma_class_attr_new)\s*\(\s*\w+\s*,\s*"([^"]+)"', code):
        if m.group(1) not in attrs:
            attrs.append(m.group(1))
    return msgs, attrs


def _t(s):
    return ' '.join(str(s if s is not None else '').split())


def _sentence(s):
    s = _t(s).strip('"')
    m = re.match(r'(.+?[.!?])(\s|$)', s)
    return (m.group(1) if m else s).rstrip('.')


ARG = {'A_LONG': 'int', 'A_FLOAT': 'float', 'A_SYM': 'symbol', 'A_GIMME': 'list', 'A_DEFLONG': 'int',
       'A_DEFFLOAT': 'float', 'A_DEFSYM': 'symbol'}


def page(name, desc, y, src):
    q = {"'": '&apos;'}
    brief = _t(y.get('brief')) or _sentence(desc) or name
    long = _t(y.get('desc')).strip('"') or desc or brief
    x = ["<?xml version='1.0' encoding='utf-8' standalone='yes'?>", '',
         '<!-- Generated by port-tools/make_refpages.py from the help file, the .maxref.yml and the C source. -->',
         '', f"<c74object name='{escape(name, q)}' module='Jamoma057' category='Jamoma057'>", '',
         f'\t<digest>{escape(brief)}</digest>', f'\t<description>{escape(long)}</description>', '',
         '\t<metadatalist>', "\t\t<metadata name='author'>Jamoma</metadata>",
         "\t\t<metadata name='tag'>Jamoma057</metadata>"]
    for t in (y.get('tags') or [])[:6]:
        x.append(f"\t\t<metadata name='tag'>{escape(_t(t))}</metadata>")
    x += ['\t</metadatalist>', '']
    ins = y.get('inputs') or y.get('inlets') or []
    outs = y.get('outputs') or y.get('outlets') or []
    if ins:
        x.append('\t<inletlist>')
        for i, e in enumerate(ins):
            e = e if isinstance(e, dict) else {'name': e}
            x += [f"\t\t<inlet id='{i}' type='{escape(_t(e.get('type')) or 'anything', q)}'>",
                  f"\t\t\t<digest>{escape(_t(e.get('desc')) or _t(e.get('name')))}</digest>", '\t\t</inlet>']
        x += ['\t</inletlist>', '']
    if outs:
        x.append('\t<outletlist>')
        for i, e in enumerate(outs):
            e = e if isinstance(e, dict) else {'name': e}
            x += [f"\t\t<outlet id='{i}' type='{escape(_t(e.get('type')) or 'anything', q)}'>",
                  f"\t\t\t<digest>{escape(_t(e.get('desc')) or _t(e.get('name')))}</digest>", '\t\t</outlet>']
        x += ['\t</outletlist>', '']
    x.append('\t<objarglist>')
    for e in (y.get('args') or []):
        if not isinstance(e, dict):
            continue
        x += [f"\t\t<objarg name='{escape(_t(e.get('name')), q)}' optional='{1 if e.get('optional') else 0}' "
              f"type='{escape(_t(e.get('type')) or 'symbol', q)}'>",
              f"\t\t\t<digest>{escape(_sentence(e.get('desc')) or _t(e.get('name')))}</digest>",
              f"\t\t\t<description>{escape(_t(e.get('desc')).strip(chr(34)))}</description>", '\t\t</objarg>']
    x += ['\t</objarglist>', '', '\t<methodlist>']
    msgs = [(_t(e.get('name')), _t(e.get('desc')).strip('"'), '') for e in (y.get('messages') or [])
            if isinstance(e, dict) and e.get('name')]
    if not msgs:
        msgs = [(n, '', a) for n, a in src[0]]
    for n, d, a in msgs:
        x.append(f"\t\t<method name='{escape(n, q)}'>")
        types = [ARG[t] for t in re.findall(r'A_[A-Z]+', a) if t in ARG]
        if types:
            x.append('\t\t\t<arglist>')
            for i, t in enumerate(types):
                x.append(f"\t\t\t\t<arg name='{'list' if t == 'list' else 'value'}{i + 1 if len(types) > 1 else ''}' "
                         f"optional='{1 if 'DEF' in a else 0}' type='{t}' />")
            x.append('\t\t\t</arglist>')
        x += [f'\t\t\t<digest>{escape(_sentence(d) or n)}</digest>',
              f'\t\t\t<description>{escape(d or "See the help file.")}</description>', '\t\t</method>']
    x += ['\t</methodlist>', '', '\t<attributelist>']
    attrs = [(_t(e.get('name')), _t(e.get('desc')).strip('"'), _t(e.get('type')), _t(e.get('default')))
             for e in (y.get('attributes') or []) if isinstance(e, dict) and e.get('name')]
    if not attrs:
        attrs = [(n, '', '', '') for n in src[1]]
    for n, d, t, dflt in attrs:
        t = t if t in ('int', 'float', 'symbol', 'atom', 'long', 'char') else {
            'toggle': 'int', 'integer': 'int', 'decimal': 'float', 'boolean': 'int'}.get(t, 'atom')
        x += [f"\t\t<attribute name='{escape(n, q)}' get='1' set='1' type='{t}' size='1'>",
              f'\t\t\t<digest>{escape(_sentence(d) or n)}</digest>',
              f'\t\t\t<description>{escape((d or "See the help file.") + (f" Default: {dflt}." if dflt else ""))}'
              '</description>', '\t\t</attribute>']
    x += ['\t</attributelist>', '', '\t<seealsolist>']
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
    for f in glob.glob(os.path.join(OUT, '*.maxref.xml')):
        os.remove(f)
    every = sorted((names() | set(ymls) | set(OWN)) - NOT_BUILT)
    counts = {'yml': 0, 'source': 0, 'help only': 0}
    for name in every:
        y = dict(ymls.get(name, {}))
        if name in OWN:
            o = OWN[name]
            y = {'brief': o['brief'], 'desc': o['desc'], 'seealso': o['seealso'],
                 'inputs': [{'name': n, 'desc': d} for n, d in o['inputs']],
                 'messages': [{'name': n, 'desc': d} for n, d in o['messages']]}
        src = from_source(name)
        kind = 'yml' if name in ymls or name in OWN else ('source' if src[0] or src[1] else 'help only')
        counts[kind] += 1
        with open(os.path.join(OUT, name + '.maxref.xml'), 'w', encoding='utf-8', newline='\n') as f:
            f.write(page(name, descs.get(name, ''), y, src))
    print(f'{OUT}: {len(every)} reference pages ({counts["yml"]} from .maxref.yml, {counts["source"]} from the C '
          f'source, {counts["help only"]} from the help file only)')


def check(pkg):
    """Problems: an external without a page, a page that does not parse or names another object."""
    bad = []
    ref = os.path.join(pkg, 'docs', 'refpages', 'jamoma057')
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
        except Exception as e:  # noqa: BLE001 - every parse error is a finding
            bad.append(f'{f}: {e}')
    return bad


def main():
    sys.stdout.reconfigure(errors='replace')
    if sys.argv[1:2] == ['--check'] and len(sys.argv) == 3:
        bad = check(sys.argv[2])
        for b in bad:
            print(b)
        print(f'reference pages: {len(bad)} problems')
        return 1 if bad else 0
    if len(sys.argv) != 1:
        print(__doc__)
        return 2
    write()
    return 0


if __name__ == '__main__':
    sys.exit(main())
