#!/usr/bin/env python3
"""Write or check interfaces/jamoma057-obj-qlookup.json: Max 9's object lookup for the package (the digest, module,
categories and see-also of each object, shown by the object box's autocomplete and the object browser).

Usage:  make_qlookup.py                write port-tools/package/interfaces/jamoma057-obj-qlookup.json (committed;
                                       make_package.py copies it) from the committed reference pages
        make_qlookup.py --check PKG    check a built package: every external in PKG/externals has an entry,
                                       every entry has a reference page in PKG/docs, and the file is up to date

Format as in Max's own resources/interfaces/obj-qlookup.json and the packages bach and ears: name -> {digest,
module, category [list], seealso [list, if any]}. Categories: "Jamoma057" and the library the object comes from
("Jamoma Foundation", "Jamoma Modular", "Jamoma DSP", "Jamoma AudioGraph", "Jamoma Graph"; user's decision 2026-12-11). Objects that
are not externals (abstractions, and the classes jcom.loader registers such as jcom.send) are Modular's.
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import externals_list  # noqa: E402

REFPAGES = os.path.join(ROOT, 'port-tools', 'package', 'docs', 'refpages', 'jamoma057')
OUT = os.path.join(ROOT, 'port-tools', 'package', 'interfaces', 'jamoma057-obj-qlookup.json')
LIBRARIES = {'Foundation': 'Jamoma Foundation', 'Modular': 'Jamoma Modular', 'DSP': 'Jamoma DSP', 'AudioGraph': 'Jamoma AudioGraph',
             'Graph': 'Jamoma Graph'}

# Objects whose reference page has no description (its digest is just the name): the description from their
# source, nearly word for word (no invented texts).
SOURCE_DIGESTS = {
    'jcom.iter#': 'Iterate key/value pairs from a dictionary to a sequence of Max messages',  # jcom.iter.cpp
    'jcom.midi.format#': 'Format common types of MIDI events into raw MIDI event dictionaries',  # TTMidiFormat.h
    'jcom.midi.in#': 'Receive MIDI input from an external device',  # TTMidiInput.h
    'jcom.pulsesub≈': 'Pulse-based envelope substitution: a repeating ADSR envelope applied to the gain of the input',
    # TTPulseSub.h
    'jcom.unfocus': 'Remove the focus from any specific object in a patcher',  # jcom.unfocus.cpp
}


def unescape(s):
    return (s.replace('&lt;', '<').replace('&gt;', '>').replace('&quot;', '"').replace('&apos;', "'")
            .replace('&amp;', '&'))


def build(refpages=REFPAGES):
    library = {name: LIBRARIES[yml.split('/')[0]] for name, yml in externals_list.externals()}
    lookup = {}
    for f in sorted(os.listdir(refpages)):
        if not f.endswith('.maxref.xml'):
            continue
        text = open(os.path.join(refpages, f), encoding='utf-8').read()
        name = unescape(re.search(r"<c74object name='([^']+)'", text).group(1))
        # the object's own digest: the first one, before the method list
        digest = unescape(re.search(r'<digest>(.*?)</digest>', text, re.S).group(1).strip())
        seealso = re.search(r'<seealsolist>(.*?)</seealsolist>', text, re.S)
        seealso = [unescape(n) for n in re.findall(r"<seealso name='([^']+)'", seealso.group(1))] if seealso else []
        seealso = [n for i, n in enumerate(seealso) if n != name and n not in seealso[:i]]   # no doubles, not itself
        if digest == name or not digest:
            digest = SOURCE_DIGESTS.get(name, digest)
        entry = {'digest': digest, 'module': 'Jamoma057',
                 'category': ['Jamoma057', library.get(name, LIBRARIES['Modular'])]}
        if seealso:
            entry['seealso'] = seealso
        lookup[name] = entry
    return lookup


def dump(lookup):
    return json.dumps(lookup, indent='\t', ensure_ascii=False, sort_keys=True) + '\n'


def check(pkg):
    problems = []
    path = os.path.join(pkg, 'interfaces', 'jamoma057-obj-qlookup.json')
    try:
        text = open(path, encoding='utf-8').read()
        lookup = json.loads(text)
    except (OSError, ValueError) as e:
        return [f'{path}: {e}']
    if text != dump(build()):
        problems.append(f'{path}: not up to date (run port-tools/make_qlookup.py, then make_package.py)')
    pages = {f[:-len('.maxref.xml')] for f in os.listdir(os.path.join(pkg, 'docs', 'refpages', 'jamoma057'))
             if f.endswith('.maxref.xml')}
    for name in sorted(lookup):
        if name not in pages:
            problems.append(f'entry without a reference page: {name}')
    for f in sorted(os.listdir(os.path.join(pkg, 'externals'))):
        name = os.path.splitext(f)[0]
        if f.endswith(('.mxe64', '.mxo')) and name not in lookup:
            problems.append(f'external without an entry: {name}')
    return problems


def main():
    args = sys.argv[1:]
    if args[:1] == ['--check'] and len(args) == 2 and os.path.isdir(args[1]):
        problems = check(args[1])
        for p in problems:
            print(p)
        print(f'qlookup: {len(problems)} problems')
        return 1 if problems else 0
    if args:
        print(__doc__)
        return 2
    lookup = build()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, 'w', encoding='utf-8', newline='\n') as f:
        f.write(dump(lookup))
    cats = {}
    for e in lookup.values():
        cats[e['category'][1]] = cats.get(e['category'][1], 0) + 1
    print(f'{OUT}: {len(lookup)} objects {cats}')
    return 0


if __name__ == '__main__':
    sys.stdout.reconfigure(errors='replace')   # Windows console: names with ≈
    sys.exit(main())
