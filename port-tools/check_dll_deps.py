#!/usr/bin/env python3
"""Find DLLs that Windows externals need but that are not found ("Error 126 loading external X" in Max).

Usage:  check_dll_deps.py WINDOWS_ROOT MAX_DIR PACKAGES_DIR TARGET... [-v]

WINDOWS_ROOT  the mounted Windows drive (read-only use), e.g. <WINDOWS>
MAX_DIR       the Max 9 install (MaxAPI.dll, MaxAudio.dll, jitlib.dll in resources/support/), e.g. "<WINDOWS>/Program Files/Cycling '74/Max 9"
PACKAGES_DIR  the Packages folder; every package's support/ folder counts as found, as in Max
TARGET        .mxe64/.dll files or folders (searched recursively for .mxe64)

Imports are followed into the DLLs found next to the binary, in a support/ folder or in the Max folder;
DLLs found in Windows/System32 are not followed further. API sets (api-ms-*, ext-ms-*) count as found.
Lesson from user test 3 (2026-12-10): FTM's pthreadVC2.dll needs MSVCR100.dll (Visual C++ 2010 runtime),
which was not installed, so 68 of FTM's 88 externals failed with error 126. Needs objdump (binutils).
Exit status 1 when a DLL is missing. Only reads files.
"""
import os
import subprocess
import sys


def imports(path, cache={}):
    if path not in cache:
        out = subprocess.run(['objdump', '-p', path], capture_output=True, text=True).stdout
        cache[path] = [l.split('DLL Name:')[1].strip() for l in out.splitlines() if 'DLL Name:' in l]
    return cache[path]


def index(folder):
    """lower-case file name -> path, for the files directly in folder."""
    try:
        return {f.lower(): os.path.join(folder, f) for f in os.listdir(folder)}
    except OSError:
        return {}


def main():
    args = [a for a in sys.argv[1:] if a != '-v']
    verbose = '-v' in sys.argv
    if len(args) < 4:
        print(__doc__)
        return 2
    winroot, maxdir, packages, targets = args[0], args[1], args[2], args[3:]
    system = index(os.path.join(winroot, 'Windows', 'System32'))
    shared = {}
    for p in sorted(os.listdir(packages)):
        for k, v in index(os.path.join(packages, p, 'support')).items():
            shared.setdefault(k, v)
    shared.update(index(maxdir))
    shared.update(index(os.path.join(maxdir, 'resources', 'support')))

    binaries = []
    for t in targets:
        if os.path.isdir(t):
            for dp, dn, fn in os.walk(t):
                binaries += [os.path.join(dp, f) for f in sorted(fn) if f.endswith('.mxe64')]
        else:
            binaries.append(t)

    missing = {}   # dll -> set of binaries that need it (directly or through other DLLs)
    for b in binaries:
        local = index(os.path.dirname(b))
        todo, seen = [b], set()
        while todo:
            cur = todo.pop()
            for dll in imports(cur):
                key = dll.lower()
                if key in seen or key.startswith(('api-ms-', 'ext-ms-')):
                    continue
                seen.add(key)
                found = local.get(key) or index(os.path.dirname(cur)).get(key) or shared.get(key)
                if found:
                    todo.append(found)
                elif key not in system:
                    missing.setdefault(dll, set()).add(os.path.basename(b) + ('' if cur == b else
                                                                             ' (via %s)' % os.path.basename(cur)))
        if verbose:
            print('checked', b)
    for dll in sorted(missing):
        users = sorted(missing[dll])
        print('MISSING %s  needed by %d: %s%s' % (dll, len(users), ', '.join(users[:5]),
                                                  ' ...' if len(users) > 5 else ''))
    print('%d binaries checked, %d DLLs missing' % (len(binaries), len(missing)))
    return 1 if missing else 0


if __name__ == '__main__':
    sys.exit(main())
