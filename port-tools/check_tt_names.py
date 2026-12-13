#!/usr/bin/env python3
"""Names the C++ code sends to the Jamoma libraries must be registered there with exactly that spelling.

Usage:  check_tt_names.py [--self-test]     exit status 1 if a name is used but registered nowhere

User test 10 (2026-12-13): jcom.ramp~ sent "stop", TTRamp had registered "Stop" (addMessage keeps the capital, only
addAttribute lowers the first letter), so "stop" did nothing and no error showed. Compares
sendMessage(TT("x")) with the registered messages, setAttributeValue / getAttributeValue(TT("x")) with the
registered attributes, over all classes. A name that another class happens to have is not found that way, so:
a message registered with a capital first letter is a fault (user, 2026-12-13: lower case, as everywhere else).
Sources: DSP, Graph, AudioGraph, Foundation (tests and comments left out).
"""
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIRS = ('DSP/', 'Graph/', 'AudioGraph/', 'Foundation/')
COMMENT = re.compile(r'//[^\n]*|/\*.*?\*/', re.S)
MESSAGE = re.compile(r'(?:addMessage(?:WithArguments)?|registerMessage(?:Simple|WithArguments))\s*\(\s*(\w+)\s*\)'
                     r'|registerMessage\s*\(\s*(?:TT\()?\s*"([^"]+)"')
UPDATE = re.compile(r'addUpdates\s*\(\s*(\w+)\s*\)')
ATTRIBUTE = re.compile(r'addAttribute\w*\s*\(\s*(\w+)\s*,')
OLD_ATTRIBUTE = re.compile(r'(?:registerAttribute\w*|extendAttribute)\s*\(\s*(?:TT\()?\s*"?([\w.]+)"?')
SYMBOL = re.compile(r'(kTTSym_(\w+))\s*(?:,|\(|=)\s*(?:TT\()?\s*"([^"]+)"')
USE = re.compile(r'(sendMessage|[sg]etAttributeValue)\s*\(\s*TT\(\s*"([^"]+)"\s*\)')


def sources():
    names = subprocess.run(['git', 'ls-files', *DIRS], cwd=ROOT, capture_output=True, text=True, check=True).stdout
    for n in names.split('\n'):
        if n.endswith(('.cpp', '.h')) and '/tests/' not in n and '.test.' not in n:
            with open(os.path.join(ROOT, n), encoding='utf-8', errors='replace') as f:
                yield n, f.read()


def check(files):
    messages, attributes, uses, bad = set(), set(), [], []
    for name, text in files:
        text = COMMENT.sub(lambda m: '\n' * m[0].count('\n'), text)
        here = {a or b for a, b in MESSAGE.findall(text) if (a or b) != 'name'}     # "name": the macros themselves
        messages |= here
        for m in sorted(here):
            if m[0].isupper():
                bad.append(f'{name}: message "{m}" starts with a capital letter')
        messages.update('update' + u for u in UPDATE.findall(text))
        attributes.update(a[0].lower() + a[1:] for a in ATTRIBUTE.findall(text))
        attributes.update(OLD_ATTRIBUTE.findall(text))
        for m in SYMBOL.finditer(text):
            if re.search(r'registerAttribute\w*\s*\(\s*' + m[1], text):
                attributes.add(m[3])
        attributes.update(re.findall(r'registerAttribute\w*\s*\(\s*kTTSym_(\w+)', text))
        for m in USE.finditer(text):
            uses.append((name, text.count('\n', 0, m.start()) + 1, m[1], m[2]))
    for name, line, how, what in uses:
        known = messages if how == 'sendMessage' else attributes
        if what not in known:
            near = [k for k in known if k.lower() == what.lower()]
            bad.append(f'{name}:{line}: {how} "{what}" is registered nowhere' + (f' (but "{near[0]}")' if near else ''))
    return bad, len(uses)


def self_test():
    """The state before the fix must be found, the fixed one must not."""
    old = 'addMessage(Stop);\naddAttributeWithSetter(Size, kTypeUInt32);\n'
    use = 'x->sendMessage(TT("stop"));\nx->setAttributeValue(TT("Size"), 1);\n'
    new = old.replace('Stop', 'stop')
    errors = 0
    for what, files, want in (('old', [('a.cpp', old), ('b.cpp', use)], 3),
                              ('fixed', [('a.cpp', new), ('b.cpp', use.replace('Size', 'size'))], 0),
                              ('comment', [('a.cpp', old), ('b.cpp', '// x->sendMessage(TT("stop"));')], 1)):
        n = len(check(files)[0])
        if n != want:
            errors += 1
            print(f'FAIL {what}: {n} found, {want} expected')
    print(f'self-test: {errors} failed')
    return 1 if errors else 0


def main(argv):
    if argv == ['--self-test']:
        return self_test()
    if argv:
        print(__doc__)
        return 2
    bad, n = check(list(sources()))
    for b in bad:
        print(b)
    print(f'library names: {n} uses, {len(bad)} problems')
    return 1 if bad or not n else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
