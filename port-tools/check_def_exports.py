#!/usr/bin/env python3
"""Every name the Windows build exports from Jamoma057Modular.dll must still be defined in the sources.

    python3 -I port-tools/check_def_exports.py

The MSVC linker fails with LNK2001 on an exported name that no longer exists; Linux and macOS builds do not
use .def files, so they do not see it. Lesson: the Max 5/6 flag `max5` was removed from Jamoma.cpp but stayed
in Modular/library/jamoma.def, and only the Windows CI job failed. The build uses only that .def file, minus
the names cmake/Modular/CMakeLists.txt drops (its `foreach(gone ...)` list); this check reads the same list.
Only reads files.
"""
import os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def strip_comments(t):
    t = re.sub(r'/\*.*?\*/', ' ', t, flags=re.S)
    return re.sub(r'//[^\n]*', '', t)


def main():
    files = subprocess.run(['git', 'ls-files', '-z'], cwd=ROOT, capture_output=True, text=True).stdout.split('\0')
    words = set()
    for f in files:
        if f.endswith(('.c', '.cpp', '.h', '.hpp')):
            try:
                t = open(os.path.join(ROOT, f), encoding='latin-1').read()
            except (IsADirectoryError, FileNotFoundError):
                continue
            words.update(re.findall(r'\b\w+\b', strip_comments(t)))
    cm = open(os.path.join(ROOT, 'cmake/Modular/CMakeLists.txt'), encoding='utf-8').read()
    gone = set(re.search(r'foreach\(gone([^)]*)\)', cm).group(1).split())
    bad = 0
    for f in ['Modular/library/jamoma.def']:
        exports = False
        for n, line in enumerate(open(os.path.join(ROOT, f), encoding='latin-1'), 1):
            line = line.split(';', 1)[0].strip()
            if not line:
                continue
            if re.match(r'(LIBRARY|NAME|DESCRIPTION|VERSION|HEAPSIZE|STACKSIZE|SECTIONS)\b', line):
                exports = False
                continue
            if line.startswith('EXPORTS'):
                exports = True
                continue
            if exports:
                name = re.split(r'[\s=@]', line)[0]
                if name not in words and name not in gone:
                    print(f'ERROR {f}:{n}: export "{name}" is not defined in any source')
                    bad += 1
    print(f'{bad} missing exports')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
