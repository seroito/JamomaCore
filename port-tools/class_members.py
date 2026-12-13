#!/usr/bin/env python3
"""The messages and attributes of the Jamoma classes behind the wrapped objects, from the classes themselves.

Usage:  class_members.py --write RUNNER     write port-tools/known/class_members.txt
        class_members.py --check RUNNER     exit status 1 if a class starts with a random value or the file is old
        class_members.py --self-test        counter-test of the comparison
RUNNER is the built jamoma057_unit_tests (Linux).

Most jcom.*~ and all jcom.*≈ objects are a wrapper around a class of the DSP or AudioGraph library: their C source names
no message and no attribute, so their reference pages listed none (found 2026-12-13). make_refpages.py reads the file.
Each class is also created three times with other bytes in fresh memory (MALLOC_PERTURB_; 0 = as it comes): a value or
member that differs was never initialized. That found 13 classes (jcom.pick≈ read a random number of channels, jcom.hmlshelf~ could start with a
random middle band).
"""
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILE = os.path.join(ROOT, 'port-tools', 'known', 'class_members.txt')
PARTS = ('DSP', 'AudioGraph', 'Graph')
# buffer: its name is made from the time; samplematrix, audiomatrix: the runner cannot print their dimensions;
# midi.*: depend on the devices; audio.object, the engine, plugtastic and audiounit need a host or a sound card
SKIP = {'buffer', 'samplematrix', 'midi.in', 'midi.out', 'audio.object', 'audio.engine', 'audiounit',
        'plugtastic.input', 'plugtastic.output', 'plugtastic.parameter'}
# every class has these; the reference pages describe them once
WRAP = re.compile(r'(?:wrapTTClassAsMaxClass|wrapAsMaxAudioGraph)\s*\(\s*TT\("([^"]+)"\)\s*,\s*(?:\(char\s*\*\)\s*)?"(jcom\.[^"]+)"')


def sources(parts, sub=''):
    for part in parts:
        for dp, dn, fn in os.walk(os.path.join(ROOT, part, sub)):
            dn[:] = [d for d in dn if d not in ('build', 'tests')]
            for f in sorted(fn):
                if f.endswith('.cpp'):
                    with open(os.path.join(dp, f), encoding='utf-8', errors='replace') as fh:
                        yield re.sub(r'(?m)^\s*//.*$', '', fh.read())


def wrapped():
    """{Max object: class} (the last wrap of an object wins, as in Max)."""
    out = {}
    for code in sources(PARTS + ('Foundation',), 'implementations/MaxMSP'):	# Foundation: jcom.net.*
        for cls, obj in WRAP.findall(re.sub(r'/\*.*?\*/', '', code, flags=re.S)):
            out[obj] = cls
    return out


def classes():
    out = set(wrapped().values())
    for code in sources(PARTS):
        out.update(re.findall(r'#define\s+thisTTClassName\s+"([^"]+)"', code))
    return sorted(out - SKIP)


def members(runner, cls, fill):
    env = dict(os.environ, MALLOC_PERTURB_=str(fill))
    r = subprocess.run([runner, 'audiograph', '--messages', cls], capture_output=True, text=True, errors='replace', env=env,
                       timeout=60)
    if r.returncode < 0:
        return None
    return [line[:200] for line in r.stdout.splitlines() if line.startswith(('message ', 'attribute '))]


def compare(cls, a, b):
    if a is None or b is None:
        return [f'{cls}: crashed']
    return [f'{cls}: not initialized: {x[:70]} / {y[:70]}' for x, y in zip(a, b) if x != y] + \
           ([f'{cls}: another number of members'] if len(a) != len(b) else [])


def member(line):
    """A line of the runner without its class; an unsigned number without its u (only that u, not those of the words)."""
    return re.sub(r'(= \d+)u$', r'\1', re.sub(r'^(\w+) \S+ ', r'\1 ', line))


def text(found):
    w = wrapped()
    out = ['# Written by port-tools/class_members.py --write: messages and attributes (type, value at the start) of the',
           '# classes behind the wrapped objects. Read by make_refpages.py; the ctest "members" compares it.']
    for obj in sorted(w):
        if found.get(w[obj]):
            out.append(f'object {obj} {w[obj]}')
            out += sorted(member(m) for m in found[w[obj]])
    return '\n'.join(out) + '\n'


def read():
    """{Max object: ([messages], [(attribute, type, value)])} from the file."""
    out = {}
    with open(FILE, encoding='utf-8') as fh:
        for line in fh:
            line = line.rstrip('\n')
            if line.startswith('object '):
                cur = out.setdefault(line.split()[1], ([], []))
            elif line.startswith('message '):
                cur[0].append(line.split()[1])
            elif line.startswith('attribute '):
                m = re.match(r'attribute (\S+) \((\w+)\) = ?(.*)', line)
                cur[1].append(m.groups())
    return out


def self_test():
    bad = []
    if compare('x', ['attribute x a (float) = 0'], ['attribute x a (float) = 0']):
        bad.append('equal runs reported')
    if not compare('x', ['attribute x a (float) = 0'], ['attribute x a (float) = 7']):
        bad.append('a random value not reported')
    if not compare('x', ['attribute x a (float) = 0', 'attribute x b (float) = 0'], ['attribute x a (float) = 0']):
        bad.append('a lost member not reported')
    if not compare('x', None, []):
        bad.append('a crash not reported')
    if member('attribute gain outputNumChannels (uint) = 2u') != 'attribute outputNumChannels (uint) = 2':
        bad.append('a line is garbled')		# 2026-12-13: every u was cut, "attribte sampleRate"
    if wrapped().get('jcom.degrade~') != 'degrade':
        bad.append('jcom.degrade~ not found')
    for b in bad:
        print('FAIL', b)
    print(f'self-test: {len(bad)} failed')
    return 1 if bad else 0


def main(argv):
    sys.stdout.reconfigure(encoding='utf-8')
    if argv == ['--self-test']:
        return self_test()
    if len(argv) != 2 or argv[0] not in ('--write', '--check') or not os.path.isfile(argv[1]):
        print(__doc__)
        return 2
    found, bad = {}, []
    for c in classes():
        a = members(argv[1], c, 0)
        for fill in (85, 170):	# 0 as well: jcom.trajectory\u2248 lost its frequency with both other bytes
            bad += [b for b in compare(c, a, members(argv[1], c, fill)) if b not in bad]
        found[c] = a
    new = text(found)
    if argv[0] == '--write':
        with open(FILE, 'w', encoding='utf-8', newline='\n') as fh:
            fh.write(new)
    else:
        with open(FILE, encoding='utf-8') as fh:
            if fh.read() != new:
                bad.append(f'{os.path.relpath(FILE, ROOT)} is old: run class_members.py --write')
    for b in bad:
        print(b)
    print(f'{len(found)} classes, {sum(not v for v in found.values())} without members, {len(bad)} problems')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
