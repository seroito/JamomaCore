#!/usr/bin/env python3
"""Run locally every Python check of the CI workflow that needs no built package (rule: before every push, run
every CI step that can run locally).

Usage:  run_ci_checks.py [WORKFLOW]     (default: .github/workflows/jamoma057.yml of this repository)

Takes each `python3 -I port-tools/...` line (also inside a shell `for` loop) from the workflow, skips the lines
that read a built package (build/package, build/ci-package: they run after the CI build), and runs the rest from
the repository root with bash -e. Prints one line per command; exit status 1 if any fails. The builds (ctest in
build/local/b and basan, the format build bfmt) are separate: see port-notes/restart-prompt.md step 2.
"""
import os
import subprocess
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def commands(workflow):
    out = []
    with open(workflow, encoding='utf-8') as f:
        for line in f:
            s = line.strip()
            if 'python3 -I port-tools/' not in s or s.startswith('#'):
                continue
            if 'build/package' in s or 'ci-package' in s:
                continue
            out.append(s)
    return out


def main(argv):
    if len(argv) > 1 or any(a.startswith('-') for a in argv):
        print(__doc__)
        return 2
    workflow = argv[0] if argv else os.path.join(REPO, '.github', 'workflows', 'jamoma057.yml')
    if not os.path.isfile(workflow):
        print(__doc__)
        return 2
    cmds = commands(workflow)
    failed = 0
    for c in cmds:
        r = subprocess.run(['bash', '-e', '-c', c], cwd=REPO, stdin=subprocess.DEVNULL, capture_output=True, text=True)
        print(f'{"ok  " if r.returncode == 0 else "FAIL"} {c[:110]}')
        if r.returncode:
            failed += 1
            print((r.stdout + r.stderr)[-2000:])
    print(f'{len(cmds)} commands, {failed} failed')
    return 1 if failed or not cmds else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
