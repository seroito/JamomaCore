#!/usr/bin/env python3
"""Who owns the leaks? Groups an AddressSanitizer/LeakSanitizer report by the class that was being created.

Usage:  leak_owners.py LOG          (e.g. build/local/logs/ctest-basan.log, or ctest -V output)
        leak_owners.py --self-test

One line per group, largest first: bytes, blocks, the innermost classes created by name (TTObjectInstantiate <- who called it), and the source
line of the call. Leaks in a cycle are all "indirect", so both kinds are counted.
"""
import collections
import re
import sys

PLUMBING = re.compile(r'TTClass::|TTEnvironment::|TTObjectInstantiate|::instantiate|operator new|^std::|^main$|^_|TTObject::setAttributeValue|TTObject::sendMessage')


def groups(log):
    size, count = collections.Counter(), collections.Counter()
    for part in re.split(r'(?:Direct|Indirect) leak of ', log)[1:]:
        head = re.match(r'(\d+) byte\(s\) in (\d+) object', part)
        if not head:
            continue
        frames = re.findall(r'#\d+ 0x[0-9a-f]+ in (.+?) (?:\S*/)?([\w.+-]+:\d+)', part.split('\n\n')[0])
        names = [(re.sub(r'\(.*', '', f), where) for f, where in frames]
        made = [i for i, (f, _) in enumerate(names) if f.startswith('TTObjectInstantiate')]
        # the constructor just inside the outermost creation, then whoever asked for the innermost one
        own = [f'{f} {w}' for f, w in names if not PLUMBING.search(f)]
        inner = next((f'{f} {w}' for f, w in names[made[0] + 1:] if not PLUMBING.search(f)), 'the program itself') if made else 'not by name'
        key = f'{own[-1] if own else "?"}  |  innermost object created by: {inner}'
        size[key] += int(head[1])
        count[key] += int(head[2])
    return [(size[k], count[k], k) for k, _ in size.most_common()]


def self_test():
    log = '''Indirect leak of 24 byte(s) in 1 object(s) allocated from:
    #0 0x1 in operator new(unsigned long) ../x/asan_new.cpp:95
    #1 0x2 in TTOnePole::TTOnePole(TTValue&) /p/TTOnePole.cpp:39
    #2 0x3 in TTObjectInstantiate(TTSymbol const&, TTObject**) /p/TTDSP.cpp:134
    #3 0x4 in TTFilter::setType(TTValue const&) /p/TTFilter.h:51
    #4 0x5 in TTFilter::TTFilter(TTValue&) /p/TTFilter.cpp:34
    #5 0x6 in TTObjectInstantiate(TTSymbol const&, TTObject**) /p/TTEnvironment.cpp:291
    #6 0x7 in main /p/unit_tests.cpp:147

'''
    assert groups(log + log) == [(48, 2, 'TTFilter::TTFilter TTFilter.cpp:34  |  innermost object created by: TTFilter::setType TTFilter.h:51')], groups(log)
    assert not groups('all fine')
    print('self-test passed')


def main(args):
    if args == ['--self-test']:
        return self_test()
    if len(args) != 1 or args[0].startswith('-'):
        sys.exit(__doc__)
    found = groups(open(args[0], errors='replace').read())
    for b, n, k in found:
        print(f'{b:9d} {n:5d}  {k}')
    print(f'{sum(n for _, n, _ in found)} blocks leaked')


if __name__ == '__main__':
    main(sys.argv[1:])
