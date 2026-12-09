#!/usr/bin/env python3
"""The Max externals cmake/externals/CMakeLists.txt builds, with their .yml files.

    python3 -I port-tools/externals_list.py        prints  NAME  YML  (one per line)

Used by check_methods.py and class_closure.py. Reads the `set(XX path)` variables and every
`foreach(o ...)` block whose body calls `jamoma057_max_external(<name with ${o}> <yml with ${o}> ...)`,
plus single calls outside a loop. Only reads files.
"""
import os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CMAKE = os.path.join(ROOT, 'cmake', 'externals', 'CMakeLists.txt')


def _strip_comments(text):
    out = []
    for line in text.splitlines():
        # a # inside quotes is not a comment (names such as "jcom.op#")
        res, quoted = '', False
        for ch in line:
            if ch == '"':
                quoted = not quoted
            if ch == '#' and not quoted:
                break
            res += ch
        out.append(res)
    return '\n'.join(out)


def externals():
    """[(max name, yml path relative to ROOT)] in build order."""
    text = _strip_comments(open(CMAKE, encoding='utf-8').read())
    variables = dict(re.findall(r'^\s*set\((\w+)\s+([^\s)]+)\)', text, re.M))

    def expand(s, o=None):
        s = s.strip('"')
        if o is not None:
            s = s.replace('${o}', o)
        return re.sub(r'\$\{(\w+)\}', lambda m: variables.get(m.group(1), m.group(0)), s)

    call = re.compile(r'jamoma057_max_external\(\s*("[^"]+"|\S+)\s+("[^"]+"|\S+)')
    result, pos = [], 0
    loops = list(re.finditer(r'foreach\(o\s+([^)]*)\)(.*?)endforeach\(\)', text, re.S))
    spans = [(m.start(), m.end()) for m in loops]
    for m in loops:
        c = call.search(m.group(2))
        if c:
            for o in m.group(1).split():
                result.append((expand(c.group(1), o), expand(c.group(2), o)))
    for c in call.finditer(text):
        if c.group(1).startswith('${') or any(a <= c.start() < b for a, b in spans):
            continue
        if 'maxname' in c.group(1):
            continue                            # the function definition itself
        result.append((expand(c.group(1)), expand(c.group(2))))
    return result


if __name__ == '__main__':
    for name, yml in externals():
        print(f'{name}\t{yml}')
