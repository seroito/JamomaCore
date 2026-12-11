#!/usr/bin/env python3
"""Look for bugs in the Jamoma 0.5.7 sources with clang-tidy (Debian packages clang-tidy; local audit, not CI).

Usage:  tidy_audit.py BUILD_DIR OUT_DIR [-j N] [--only SUBSTRING]

BUILD_DIR  a Linux build configured with -DCMAKE_EXPORT_COMPILE_COMMANDS=ON (e.g. build/local/b)
OUT_DIR    gets report.txt (every finding once, sorted by file and line) and summary.txt (counts per check
           and per file); raw clang-tidy output per source in OUT_DIR/raw/

Only bug checks run (clang's static analyzer: NULL use, use after free, leaks, uninitialized values, division
by zero; and a few bugprone-* checks that point at bugs), no style checks. Sources: everything compiled except
the bundled Boost, the Max SDK and port-tools. Findings in headers are reported once. A finding is a hint, not
proof: read the code path before changing anything (user rule: nothing with a working function is removed).
"""
import json
import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

CHECKS = ','.join([
    '-*',
    'clang-analyzer-core.*', 'clang-analyzer-cplusplus.*', 'clang-analyzer-unix.*',
    'clang-analyzer-security.FloatLoopCounter', 'clang-analyzer-deadcode.DeadStores',
    'bugprone-use-after-move', 'bugprone-undefined-memory-manipulation', 'bugprone-sizeof-expression',
    'bugprone-suspicious-memset-usage', 'bugprone-infinite-loop', 'bugprone-misplaced-operator-in-strlen-in-alloc',
    'bugprone-not-null-terminated-result', 'bugprone-string-constructor', 'bugprone-assignment-in-if-condition',
    'bugprone-suspicious-string-compare', 'bugprone-bool-pointer-implicit-conversion', 'bugprone-dangling-handle',
    'bugprone-integer-division', 'bugprone-misplaced-widening-cast', 'bugprone-signed-char-misuse',
    'bugprone-copy-constructor-init', 'bugprone-parent-virtual-call', 'bugprone-unhandled-self-assignment',
    'bugprone-suspicious-semicolon', 'bugprone-swapped-arguments', 'bugprone-terminating-continue',
    'bugprone-virtual-near-miss', 'bugprone-macro-repeated-side-effects', 'bugprone-multiple-statement-macro',
    'bugprone-inaccurate-erase', 'bugprone-fold-init-type', 'bugprone-forward-declaration-namespace',
    'misc-redundant-expression', 'misc-new-delete-overloads',
])
SKIP = ('/Foundation/library/boost/', '/max-sdk-base/', '/port-tools/', '/build/')
LINE = re.compile(r'^(/[^:]+):(\d+):(\d+): (warning|error): (.*) \[([\w.,-]+)\]$')


def main():
    args = sys.argv[1:]
    if len(args) < 2:
        print(__doc__)
        return 2
    build, out = os.path.abspath(args[0]), os.path.abspath(args[1])
    jobs, only = os.cpu_count() or 4, None
    if '-j' in args:
        jobs = int(args[args.index('-j') + 1])
    if '--only' in args:
        only = args[args.index('--only') + 1]
    root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
    db = json.load(open(os.path.join(build, 'compile_commands.json')))
    files = sorted({e['file'] for e in db if e['file'].startswith(root) and not any(s in e['file'] for s in SKIP)
                    and (only is None or only in e['file'])})
    os.makedirs(os.path.join(out, 'raw'), exist_ok=True)
    header_filter = '^' + re.escape(root) + '/(?!Foundation/library/boost/|max-sdk-base/|port-tools/|build/).*'

    def run(f):
        r = subprocess.run(['clang-tidy', '-p', build, '--quiet', '--checks=' + CHECKS,
                            '--header-filter=' + header_filter, '--extra-arg=-Wno-everything', f],
                           capture_output=True, text=True)
        name = os.path.relpath(f, root).replace('/', '__')
        with open(os.path.join(out, 'raw', name + '.txt'), 'w') as fh:
            fh.write(r.stdout + r.stderr)
        return r.stdout

    findings = {}
    with ThreadPoolExecutor(jobs) as ex:
        for i, text in enumerate(ex.map(run, files), 1):
            for line in text.splitlines():
                m = LINE.match(line)
                if m:
                    path, ln, col, kind, msg, check = m.groups()
                    if any(s in path for s in SKIP):
                        continue
                    key = (os.path.relpath(path, root), int(ln), check)
                    findings.setdefault(key, f'{kind}: {msg} [{check}]')
            if i % 50 == 0:
                print(f'{i}/{len(files)} sources', file=sys.stderr)
    with open(os.path.join(out, 'report.txt'), 'w') as fh:
        for (path, ln, check), text in sorted(findings.items()):
            fh.write(f'{path}:{ln}: {text}\n')
    per_check, per_file = {}, {}
    for path, ln, check in findings:
        per_check[check] = per_check.get(check, 0) + 1
        per_file[path] = per_file.get(path, 0) + 1
    with open(os.path.join(out, 'summary.txt'), 'w') as fh:
        fh.write(f'{len(files)} sources, {len(findings)} findings\n\nper check:\n')
        for c, n in sorted(per_check.items(), key=lambda x: -x[1]):
            fh.write(f'{n:6d}  {c}\n')
        fh.write('\nper file:\n')
        for p, n in sorted(per_file.items(), key=lambda x: -x[1]):
            fh.write(f'{n:6d}  {p}\n')
    print(f'{len(files)} sources, {len(findings)} findings: {out}/report.txt, {out}/summary.txt')
    return 0


if __name__ == '__main__':
    sys.exit(main())
