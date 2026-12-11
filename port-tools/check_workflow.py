#!/usr/bin/env python3
"""Check GitHub Actions workflows for two mistakes that fail silently (found 2026-12-11: the vcpkg binary
cache was never saved and its key lacked the image version, and every run still went green).

Usage:  check_workflow.py WORKFLOW.yml...

Reported (exit status 1):
  CACHE-PATH  an actions/cache path with "." or ".." segments: the save step only warns ("Relative pathing
              '.' and '..' is not allowed") and stores nothing
  ENV         ${{ env.X }} for an X the workflow never sets (env: of workflow, job or step, or a line
              "X=..." written to GITHUB_ENV): the runner's own variables (e.g. ImageVersion) are not in the
              env context, so the expression is empty
"""
import re
import sys

import yaml


def walk(node, found):
    """Collect env keys and GITHUB_ENV writes anywhere in the workflow."""
    if isinstance(node, dict):
        env = node.get('env')
        if isinstance(env, dict):
            found.update(env)
        run = node.get('run')
        if isinstance(run, str):
            for line in run.splitlines():
                if 'GITHUB_ENV' in line:
                    m = re.search(r'["\']?([A-Za-z_][A-Za-z0-9_]*)=', line)
                    if m:
                        found.add(m.group(1))
        for v in node.values():
            walk(v, found)
    elif isinstance(node, list):
        for v in node:
            walk(v, found)


def steps(doc):
    for job in (doc.get('jobs') or {}).values():
        for step in job.get('steps') or []:
            yield step


def check(path):
    text = open(path, encoding='utf-8').read()
    doc = yaml.safe_load(text)
    problems = []
    for step in steps(doc):
        if str(step.get('uses', '')).startswith('actions/cache'):
            for p in str((step.get('with') or {}).get('path', '')).splitlines():
                if any(seg in ('.', '..') for seg in re.split(r'[\\/]', p.strip())):
                    problems.append(f'CACHE-PATH  {p.strip()}')
    defined = set()
    walk(doc, defined)
    for name in sorted(set(re.findall(r'\$\{\{[^}]*?\benv\.([A-Za-z_][A-Za-z0-9_]*)', text))):
        if name not in defined:
            problems.append(f'ENV         env.{name} is never set by the workflow')
    for p in problems:
        print(f'{path}: {p}')
    return len(problems)


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    n = sum(check(p) for p in sys.argv[1:])
    print(f'{n} problem(s)')
    return 1 if n else 0


if __name__ == '__main__':
    sys.exit(main())
