#!/usr/bin/env python3
"""Which Jamoma classes the built code creates by name, and whether a built library or extension defines them.

    python3 -I port-tools/class_closure.py

Scans the sources CMake builds (the five libraries, the extensions in cmake/extensions, the Max externals in
cmake/externals and the Max wrappers they compile) for TTObjectInstantiate / wrapAsMaxAudioGraph /
wrapTTClassAsMaxClass with a literal name, TT("...") or kTTSym_<x> (resolved through TTSymbolCache.cpp),
and for each class name prints where `#define thisTTClassName "<name>"` is. A class defined only in an
extension that is not built crashes or fails at run time (first Max test, 2026-12-09: audio.offset,
dcblock). Names built by other means (variables, attributes such as ramp/function) are not seen.
Also counted as created: a TT("<name>") of a class defined anywhere, passed as a value, as the Graph objects
do (v.set(0, TT("midi.in")) for TTObjectInstantiate(TT("graph.object"), ..., v)); this missed MidiLib and
DictionaryLib until 2026-12-11 (jcom.midi.*#, jcom.append# were built without their classes). Definitions:
`#define thisTTClassName` and TTClassRegister(TT("<name>"), ...). Exit 1 if a created class is defined
nowhere in the built code, except the KNOWN ones below.
"""
import os, re, sys

# created by name, defined nowhere in Jamoma 0.5.7 (work in progress there; the code handles the failure)
KNOWN = {'audiomatrix': 'SpatLib SpatDBAP/SpatMatrix: no such class in 0.5.7, the Jamoma057 comments there'}

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
cache = {}
for m in re.finditer(r'(kTTSym_\w+)\s*\(\s*\(?\s*"([^"]*)"', open(os.path.join(ROOT, 'Foundation/library/source/TTSymbolCache.cpp'), encoding='latin-1').read()):
    cache[m.group(1)] = m.group(2)

def files(d):
    p = os.path.join(ROOT, d)
    if os.path.isfile(p):
        return [p]
    return [os.path.join(a, f) for a, _, fs in os.walk(p) for f in fs if f.endswith(('.cpp', '.h'))]

# what CMake builds
ext_cmake = open(os.path.join(ROOT, 'cmake/extensions/CMakeLists.txt'), encoding='utf-8').read()
built_ext = re.findall(r'^\s*jamoma057_extension\((\w+)\s+(\S+)', ext_cmake, re.M)
built = ['Foundation/library', 'DSP/library', 'Graph/library', 'AudioGraph/library', 'Modular/library'] + [d for _, d in built_ext]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from externals_list import externals     # every external cmake/externals builds, with its .yml
users = sorted({os.path.dirname(yml) for _, yml in externals()}) + \
        ['AudioGraph/implementations/MaxMSP/MaxAudioGraph.cpp', 'Shared/max/maxGraph.cpp', 'Shared/max/TTClassWrapperMax.cpp',
         'Shared/max/TTGraphicsClassWrapperMax.cpp']
# (Shared/max/TTModularClassWrapperMax.cpp is not compiled and included nowhere: a later Jamoma's code)
users = [u for u in users if os.path.exists(os.path.join(ROOT, u))]

defined = {}
for a, _, fs in os.walk(ROOT):
    if '/build' in a or '/.git' in a or 'max-sdk-base' in a:
        continue
    for f in fs:
        if f.endswith(('.cpp', '.h')):
            text = open(os.path.join(a, f), encoding='latin-1').read()
            for m in re.finditer(r'#define\s+thisTTClassName\s+"([^"]+)"|TTClassRegister\s*\(\s*TT\(\s*"([^"]+)"', text):
                rel = os.path.relpath(a, ROOT)
                defined.setdefault(m.group(1) or m.group(2), set()).add(rel)

call = re.compile(r'(?:TTObjectInstantiate|wrapAsMaxAudioGraph|wrapAsMaxGraph|wrapTTClassAsMaxClass)\s*\(\s*'
                  r'(?:TT\(\s*"([^"]+)"\s*\)|TTSymbol\(\s*"([^"]+)"\s*\)|"([^"]+)"|(kTTSym_\w+))')
def no_comments(t):
    t = re.sub(r'/\*.*?\*/', ' ', t, flags=re.S)
    return re.sub(r'//[^\n]*', '', t)

used = {}
for d in built + users:
    for p in files(d):
        text = no_comments(open(p, encoding='latin-1').read())
        for m in call.finditer(text):
            name = m.group(1) or m.group(2) or m.group(3) or cache.get(m.group(4), m.group(4))
            used.setdefault(name, set()).add(os.path.relpath(p, ROOT))
        for m in re.finditer(r'TT\(\s*"([^"]+)"\s*\)', text):      # class names passed as values
            if m.group(1) in defined:
                used.setdefault(m.group(1), set()).add(os.path.relpath(p, ROOT))

missing = 0
for name in sorted(used):
    where = defined.get(name, set())
    ok = any(w.startswith(tuple(built)) for w in where) or name in KNOWN
    if not ok:
        missing += 1
    flag = '' if ok else ('   <== NOT BUILT' if where else '   <== no definition found (other macro?)')
    print(f'{name:26} {",".join(sorted(where))[:55]:55} {len(used[name])} users{flag}')
print(f'\n{missing} class names not defined in the built code (known exceptions: {", ".join(sorted(KNOWN))})')
sys.exit(1 if missing else 0)
