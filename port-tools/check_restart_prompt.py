#!/usr/bin/env python3
"""Check port-notes/restart-prompt.md, the prompt that starts the next session after a reboot.

Usage:  check_restart_prompt.py [--suite DIR] [FILE]
        check_restart_prompt.py --self-test

FILE defaults to port-notes/restart-prompt.md of this repository. --suite DIR: the ag.granular.suite fork, so
that `scripts/NAME.py` references are checked too (without it they are skipped; CI has only this repository).

Reported (exit status 1):
- the "State now" block (between "<!-- STATE NOW" and "<!-- /STATE NOW -->") is missing, appears twice, has no
  "State now (YYYY-MM-DD)" line or more than MAX_STATE_LINES lines: the current state belongs in this one short
  place, history goes to first-test-windows.md (user, 2026-12-11; before, the state was spread over a long
  paragraph here, both CLAUDE.md files and a memory note, and parts of it went stale);
- a named port-tools/ or scripts/ script or port-notes/ file that does not exist, or a named script that does not
  compile (the next session would start with a broken step);
- a local absolute path (/home/, /media/, /mnt/, a drive letter): only the placeholders <DATA>, <WINDOWS>,
  <user> belong here (no private data in the repository).
--self-test runs the check on broken examples and fails if any of them passes (the counter-test, also in CI).
"""
import os
import re
import sys
import tempfile

MAX_STATE_LINES = 12
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
START, END = '<!-- STATE NOW', '<!-- /STATE NOW -->'
LOCAL_PATH = re.compile(r'(?<![\w<])(/home/|/media/|/mnt/|/Users/(?!<user>)|\b[A-Za-z]:[\\/])')


def check(text, repo=REPO, suite=None):
    problems = []
    starts, ends = text.count(START), text.count(END)
    if starts != 1 or ends != 1:
        problems.append(f'"State now" block: {starts} start and {ends} end markers (want 1 each)')
    else:
        a = text.index(START)
        b = text.index(END)
        block = text[text.index('-->', a) + 3:b] if b > a else ''
        lines = [l for l in block.splitlines() if l.strip()]
        if not re.search(r'^State now \(\d{4}-\d{2}-\d{2}\):', block, re.M):
            problems.append('"State now" block: no line "State now (YYYY-MM-DD):"')
        if len(lines) > MAX_STATE_LINES:
            problems.append(f'"State now" block: {len(lines)} lines (at most {MAX_STATE_LINES}; history goes to '
                            'first-test-windows.md)')
    if suite is not None:
        # tools kept as identical copies in both repos
        for name in ('check_contrast.py', 'check_light_style.py', 'package_layout.py', 'help_design.py',
                     'patcher_design.py'):
            mine, theirs = os.path.join(repo, 'port-tools', name), os.path.join(suite, 'scripts', name)
            try:
                with open(mine, 'rb') as f1, open(theirs, 'rb') as f2:
                    same = f1.read() == f2.read()
            except OSError:
                same = False
            if not same:
                problems.append(f'scripts/{name} in the suite differs from port-tools/{name} (copy it over)')
    seen = set()
    for m in re.finditer(r'(?<![\w/.-])((?:port-tools|scripts|port-notes)/)?([\w.-]+\.(?:py|sh|md|cmake))\b', text):
        prefix, name = m.group(1) or '', m.group(2)
        if (prefix, name) in seen or name == 'CLAUDE.md':
            continue
        seen.add((prefix, name))
        if prefix == 'scripts/':
            if suite is None:
                continue
            path = os.path.join(suite, 'scripts', name)
        elif prefix == 'port-notes/' or (not prefix and name.endswith('.md')):
            path = os.path.join(repo, 'port-notes', name)
        else:
            path = os.path.join(repo, 'port-tools', name)
        if not os.path.isfile(path):
            problems.append(f'{prefix}{name}: not found ({os.path.relpath(path, repo)})')
        elif name.endswith('.py'):
            try:
                with open(path, 'rb') as f:
                    compile(f.read(), path, 'exec')
            except (SyntaxError, ValueError) as e:
                problems.append(f'{prefix}{name}: does not compile: {e}')
    for n, line in enumerate(text.splitlines(), 1):
        if LOCAL_PATH.search(line):
            problems.append(f'line {n}: local absolute path (use <DATA>, <WINDOWS>, <user>): {line.strip()[:80]}')
    return problems


def self_test():
    good = (f'x\n{START} note -->\nState now (2026-12-11):\n- Waiting for: test.\n{END}\n'
            'Run `port-tools/check_cli.py` and read port-notes/first-test-windows.md.\n')
    bad = {
        'no block': good.replace(START, '<!-- other').replace(END, ''),
        'two blocks': good + f'{START} -->\nState now (2026-12-12):\n{END}\n',
        'no date line': good.replace('State now (2026-12-11):', 'State:'),
        'too long': good.replace('- Waiting for: test.', '\n'.join(f'- line {i}' for i in range(MAX_STATE_LINES + 1))),
        'missing script': good + 'Then `port-tools/no_such_tool.py`.\n',
        'missing note': good + 'See port-notes/no-such-note.md.\n',
        'local path': good + 'Open /media/someone/disk/x.\n',
        'drive letter': good + 'Open D:\\DEV\\x.\n',
    }
    failed = 0
    if check(good):
        failed += 1
        print('self-test: the good example fails:', check(good))
    with tempfile.TemporaryDirectory() as tmp:
        os.makedirs(os.path.join(tmp, 'port-tools'))
        os.makedirs(os.path.join(tmp, 'port-notes'))
        with open(os.path.join(tmp, 'port-tools', 'broken.py'), 'w') as f:
            f.write('def x(:\n')
        if not check('`port-tools/broken.py`', repo=tmp):
            failed += 1
            print('self-test: a script that does not compile passes')
    for name, text in bad.items():
        if not check(text):
            failed += 1
            print(f'self-test: "{name}" passes')
    print(f'self-test: {len(bad) + 2} examples, {failed} wrong')
    return 1 if failed else 0


def main(argv):
    if argv == ['--self-test']:
        return self_test()
    suite = None
    if len(argv) >= 2 and argv[0] == '--suite':
        suite, argv = argv[1], argv[2:]
        if suite.startswith('-') or not os.path.isdir(os.path.join(suite, 'scripts')):
            print(__doc__)
            return 2
    if len(argv) > 1 or any(a.startswith('-') for a in argv):
        print(__doc__)
        return 2
    path = argv[0] if argv else os.path.join(REPO, 'port-notes', 'restart-prompt.md')
    if not os.path.isfile(path):
        print(__doc__)
        return 2
    with open(path, encoding='utf-8') as f:
        problems = check(f.read(), suite=suite)
    for p in problems:
        print(f'{path}: {p}')
    print(f'{len(problems)} problems')
    return 1 if problems else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
