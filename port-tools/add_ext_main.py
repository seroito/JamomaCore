#!/usr/bin/env python3
"""Give every Max external of Jamoma 0.5.7 the Max 9 entry point ext_main().

    python3 -I port-tools/add_ext_main.py [--check]

Max 6.1+ calls `ext_main(void *r)` (C linkage, exported); 0.5.7's externals have `int ... main(void)` with one
of the export macros JAMOMA_EXPORT_MAXOBJ, TTCLASSWRAPPERMAX_EXPORT, TTGRAPH_EXTERNAL_EXPORT or none. Each
such definition becomes

    static int jamoma057_main(void);
    extern "C" C74_EXPORT void ext_main(void* r) { jamoma057_main(); }	// Jamoma057: the Max 9 entry point
    static int jamoma057_main(void)

(the form the first 26 externals got by hand in 08b67587a), so the body stays unchanged. Only files under
*/implementations/MaxMSP are touched; files that already have ext_main are left alone (idempotent).
--check: only list what would change, exit 1 if anything would.
"""
import os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TREES = ('Foundation', 'DSP', 'AudioGraph', 'Graph', 'Modular')
MAIN = re.compile(r'^(?:extern\s+"C"\s+)?int\s+(?:(?:JAMOMA_EXPORT_MAXOBJ|TTCLASSWRAPPERMAX_EXPORT|'
                  r'TTGRAPH_EXTERNAL_EXPORT)\s+)?main\s*\(\s*(?:void)?\s*\)([^\n{]*)$', re.M)
NEW = ('static int jamoma057_main(void);\n'
       'extern "C" C74_EXPORT void ext_main(void* r) { jamoma057_main(); }\t// Jamoma057: the Max 9 entry point\n'
       'static int jamoma057_main(void)')


def main():
    if any(a != '--check' for a in sys.argv[1:]):
        print(__doc__)
        return 2
    check = '--check' in sys.argv
    changed = []
    for tree in TREES:
        base = os.path.join(ROOT, tree, 'implementations', 'MaxMSP')
        for root, dirs, files in os.walk(base):
            for f in files:
                if not f.endswith(('.cpp', '.c')):
                    continue
                p = os.path.join(root, f)
                text = open(p, encoding='utf-8', errors='surrogateescape').read()
                if 'ext_main' in text or not MAIN.search(text):
                    continue
                # keep a trailing comment on the old line, keep the file's line endings
                eol = '\r\n' if '\r\n' in text else '\n'
                new, n = MAIN.subn(lambda m: NEW.replace('\n', eol) + m.group(1), text)
                if n != 1:
                    sys.exit(f'{p}: {n} main() definitions, expected 1')
                changed.append(os.path.relpath(p, ROOT))
                if not check:
                    with open(p, 'w', encoding='utf-8', errors='surrogateescape', newline='') as fh:
                        fh.write(new)
    for c in changed:
        print(('would change ' if check else 'changed ') + c)
    print(f'{len(changed)} files')
    return 1 if (check and changed) else 0


if __name__ == '__main__':
    sys.exit(main())
