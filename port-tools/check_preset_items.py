#!/usr/bin/env python3
"""List parameters that some presets of a module's preset file have and others lack.

Usage:  check_preset_items.py FOLDER [--fail]
        check_preset_items.py --self-test

Reads every *.xml preset file (Jamoma 0.5 format: <preset number=... name=...> with <item name=...>) below FOLDER.
When jcom.hub mixes presets (preset/mix, the suite's mixpad) and the first mixed preset has a parameter another
mixed preset lacks, that parameter is left out of the mix and the hub reports it. Found in user test 8
(2026-12-13): only preset 1 ("default") of jmod.ag.granular.control has view/highlight, so every mixing step printed
"can't find match for parameter view/highlight of preset 0 in preset 1/2/3" (0.5.7 wording: positions in the mix,
not preset numbers). Such gaps are the authors' data, not a port fault: the check reports them (exit 0); with
--fail it exits 1 when it finds any. Only reads files.
"""
import os
import re
import sys
import tempfile

PRESET = re.compile(r"<preset\s+number=['\"](\d+)['\"](?:\s+name=['\"]([^'\"]*)['\"])?[^>]*>(.*?)</preset>", re.S)
ITEM = re.compile(r"<item\s+name=['\"]([^'\"]+)['\"]")


def gaps(text):
    """[(parameter, presets that have it, presets that lack it)] for one preset file."""
    presets = [(int(m.group(1)), set(ITEM.findall(m.group(3)))) for m in PRESET.finditer(text)]
    if len(presets) < 2:
        return []
    every = set().union(*(names for _, names in presets))
    out = []
    for name in sorted(every):
        have = [n for n, names in presets if name in names]
        lack = [n for n, names in presets if name not in names]
        if lack:
            out.append((name, have, lack))
    return out


def numbers(ns):
    return ' '.join(str(n) for n in ns) if len(ns) <= 8 else '%s ... %s (%d)' % (ns[0], ns[-1], len(ns))


def scan(folder):
    found = 0
    for root, dirs, files in os.walk(folder):
        dirs.sort()
        for f in sorted(files):
            if not f.endswith('.xml'):
                continue
            path = os.path.join(root, f)
            text = open(path, encoding='latin-1').read()
            if '<preset' not in text:
                continue
            for name, have, lack in gaps(text):
                found += 1
                print('%s: %s in presets %s, missing in %s' % (os.path.relpath(path, folder), name, numbers(have),
                                                              numbers(lack)))
    print('%d parameters missing in some presets' % found)
    return found


def self_test():
    text = ("<jamoma><preset number='1' name='default'><item name='a'>0</item><item name='view/highlight'>0</item>"
            "</preset><preset number='2' name='x'><item name='a'>1</item></preset></jamoma>")
    same = "<jamoma><preset number='1'><item name='a'>0</item></preset><preset number='2'><item name='a'>1</item></preset></jamoma>"
    ok = gaps(text) == [('view/highlight', [1], [2])] and gaps(same) == []
    with tempfile.TemporaryDirectory() as tmp:
        open(os.path.join(tmp, 'm.xml'), 'w').write(text)
        ok = ok and scan(tmp) == 1
    print('self-test', 'ok' if ok else 'FAILED')
    return 0 if ok else 1


def main(args):
    if args == ['--self-test']:
        return self_test()
    fail = '--fail' in args
    rest = [a for a in args if a != '--fail']
    if len(rest) != 1 or rest[0].startswith('-') or not os.path.isdir(rest[0]):
        print(__doc__)
        return 2
    found = scan(rest[0])
    return 1 if fail and found else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
