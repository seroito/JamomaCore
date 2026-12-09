#!/usr/bin/env python3
"""Read a Windows minidump of a Max crash on Linux: exception, registers and a heuristic stack.

Usage:  read_minidump.py DUMP [--all] [--depth N]

Needs the Python package `minidump` (pip install minidump, e.g. in a venv). Prints the exception code
(0xC0000005 access violation, 0xC0000374 heap corruption in RBX when the code is unknown), the faulting
address as module+offset, the registers of the faulting thread, and every value on its stack that points
into a loaded module (return addresses, but also stale ones: read the order, deepest frame first).
Without --all, frames of Windows system DLLs are left out after the first three.

Map module+offset to code: `objdump -d -M intel <binary>` (image base 0x180000000 for DLLs/externals,
so offset 0x2b80 is address 0x180002b80), `objdump -p <binary>` for imports and exports.
Where the dumps are (Windows drive): AppData/Local/CrashDumps/Max.exe.<pid>.dmp (full) and
AppData/Roaming/Cycling '74/Logs/Max-<date>.dmp (small).
"""
import argparse
import struct
import sys

from minidump.minidumpfile import MinidumpFile

SYSTEM = ('ntdll', 'kernel', 'KERNEL', 'ucrt', 'VCRUNTIME', 'MSVCP', 'win32u', 'USER32', 'combase')
REGS = ['rax', 'rcx', 'rdx', 'rbx', 'rsp', 'rbp', 'rsi', 'rdi',
        'r8', 'r9', 'r10', 'r11', 'r12', 'r13', 'r14', 'r15', 'rip']


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('dump')
    ap.add_argument('--all', action='store_true', help='also list system DLL frames')
    ap.add_argument('--depth', type=int, default=80, help='most frames to print')
    args = ap.parse_args()

    md = MinidumpFile.parse(args.dump)
    mods = sorted(md.modules.modules, key=lambda m: m.baseaddress)

    def where(a):
        for m in mods:
            if m.baseaddress <= a < m.endaddress:
                return '%s+0x%x' % (m.name.split('\\')[-1], a - m.baseaddress)
        return None

    exc = md.exception.exception_records[0]
    er = exc.ExceptionRecord
    info = [hex(x) for x in er.ExceptionInformation[:er.NumberParameters]]
    print('thread %d  code %s  at %s  %s  info %s' % (
        exc.ThreadId, er.ExceptionCode, hex(er.ExceptionAddress), where(er.ExceptionAddress), info))

    f = md.file_handle
    f.seek(exc.ThreadContext.Rva)
    raw = f.read(exc.ThreadContext.DataSize)
    regs = dict(zip(REGS, struct.unpack_from('<17Q', raw, 0x78)))   # AMD64 CONTEXT: Rax at 0x78
    print(' '.join('%s=%x' % (k, v) for k, v in regs.items()))
    if regs['rbx'] == 0xC0000374:
        print('RBX = 0xC0000374: STATUS_HEAP_CORRUPTION (the heap was damaged earlier; this is where it was noticed)')

    reader = md.get_reader()
    data = b''
    for off in range(0, 0x10000, 0x100):        # read in pages: a large read fails at a region boundary
        try:
            data += reader.read(regs['rsp'] + off, 0x100)
        except Exception:
            break
    print('stack: %d bytes from rsp' % len(data))
    shown = 0
    for i in range(0, len(data) - 7, 8):
        w = where(struct.unpack_from('<Q', data, i)[0])
        if not w:
            continue
        if args.all or not w.startswith(SYSTEM) or shown < 3:
            print('  [rsp+%04x] %s' % (i, w))
            shown += 1
            if shown >= args.depth:
                break


if __name__ == '__main__':
    sys.exit(main())
