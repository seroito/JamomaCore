#!/usr/bin/env python3
"""The identifier-like strings of an installed Max (its .exe/.dll/.mxe64 files), one per line, sorted.

    python3 -I port-tools/max_strings.py MAXDIR OUT.txt

Read-only. Used to check whether a Max message, attribute or API name that the old code sends still exists in
Max 9 before calling it "gone" or "old" (lesson 2026-12-11: html_ref, launch_browser and db.object_addinternal
were taken for Max 5 leftovers from the documentation alone, but Max.exe still has them). MaxRT*.exe (the
runtime copies) are skipped. Keep the output in build/local/maxstrings.txt (gitignored).
"""
import os, re, sys


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    root, out = sys.argv[1], sys.argv[2]
    names, n = set(), 0
    for dp, _, fn in os.walk(root):
        if dp.count(os.sep) - root.count(os.sep) > 3:
            continue
        for f in fn:
            if f.lower().endswith(('.exe', '.dll', '.mxe64')) and f not in ('MaxRT_nocef.exe', 'MaxRT.exe'):
                with open(os.path.join(dp, f), 'rb') as fh:
                    b = fh.read()
                n += 1
                names.update(m.decode() for m in re.findall(rb'[A-Za-z_][A-Za-z0-9_.~]{2,60}', b))
    with open(out, 'w') as fh:
        fh.write('\n'.join(sorted(names)))
    print(n, 'files', len(names), 'strings')


if __name__ == '__main__':
    main()
