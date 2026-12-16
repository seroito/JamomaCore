#!/usr/bin/env python3
"""Run locally every Python check of the CI workflow that needs no built package (rule: before every push, run
every CI step that can run locally).

Usage:  run_ci_checks.py [WORKFLOW]     (default: .github/workflows/jamoma057.yml of this repository)

        run_ci_checks.py --package DIR  the lines that assemble and check the package instead, on the folder DIR (a COPY of a
                                        build's package folder, it is changed; build_all.sh does this with the MinGW build);
                                        with the character set of the Windows console, which has no ≈ (2026-12-16)

Takes each `python3 -I port-tools/...` line (also inside a shell `for` loop) from the workflow, skips the lines
that read a built package (build/package, build/ci-package: they run after the CI build), and runs the rest from
the repository root with bash -e. Prints one line per command; exit status 1 if any fails. The builds (ctest in
build/local/b and basan, the format build bfmt) are separate: see port-notes/restart-prompt.md step 2.
"""
import os
import subprocess
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


# Starts a script as python -I does, but printing in the Windows console's character set
AS_WINDOWS = ("python3 -I -c 'import runpy, sys; sys.stdout.reconfigure(encoding=\"cp1252\"); "
              "del sys.argv[0]; runpy.run_path(sys.argv[0], run_name=\"__main__\")'")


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


def package_commands(workflow, folder):
    with open(workflow, encoding='utf-8') as f:
        lines = [line.strip() for line in f]
    return [s.replace('python -I', AS_WINDOWS, 1).replace('build/package/Jamoma057', "'" + folder + "'")
            for s in lines if s.startswith('python -I port-tools/') and 'build/package/Jamoma057' in s]


def main(argv):
    package = argv[:1] == ['--package']
    folder = os.path.abspath(argv[1]) if package and len(argv) == 2 else ''
    if package:
        if not os.path.isdir(os.path.join(folder, 'externals')) or argv[1].startswith('-') or "'" in folder:
            print(__doc__)
            return 2
        argv = []
    if len(argv) > 1 or any(a.startswith('-') for a in argv):
        print(__doc__)
        return 2
    workflow = argv[0] if argv else os.path.join(REPO, '.github', 'workflows', 'jamoma057.yml')
    if not os.path.isfile(workflow):
        print(__doc__)
        return 2
    cmds = package_commands(workflow, folder) if package else commands(workflow)
    failed = 0
    for c in cmds:
        r = subprocess.run(['bash', '-e', '-c', c], cwd=REPO, stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding='utf-8', errors='replace')
        print(f'{"ok  " if r.returncode == 0 else "FAIL"} {c.replace(AS_WINDOWS, 'python -I')[:110]}')
        if r.returncode:
            failed += 1
            print((r.stdout + r.stderr)[-2000:])
    print(f'{len(cmds)} commands, {failed} failed')
    return 1 if failed or not cmds else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
