#!/usr/bin/env python3
"""Compare every class_addmethod() of the built Max externals with the function it registers.

    python3 -I port-tools/check_methods.py [-v]
    python3 -I port-tools/check_methods.py --self-test

Max 9 (64 bit) calls a method with the types its registration names (Max SDK, x64 appendix):
A_LONG/A_DEFLONG -> t_atom_long (64 bit; `long` is 32 bit on Windows), A_FLOAT/A_DEFFLOAT -> double,
A_GIMME -> (t_symbol*, long argc, t_atom*), A_CANT -> whatever Max passes for the methods it calls itself.
Reports, per external (sources from cmake/externals via the old .yml files, plus the Max wrappers):
  ERROR   A_FLOAT with a float/long parameter, A_LONG with a float/double parameter, A_GIMME with a short/int argc
          (methods and the new method of class_new), a method Max calls itself
          (save, jsave, appendtodictionary, notify, assist, inletinfo, dblclick, dsp64, ...) not registered A_CANT,
          or a registration whose function takes a list (A_GIMME signature) for typed arguments,
          or a handler that takes more values than Max passes (jcom.gang's "float", registered without a type), or
          A_GIMME with a handler that takes a number (jcom.dataspace's "int" and "float"), both found 2026-12-16,
          or a type list without its closing 0 (class_addmethod then reads past its arguments),
          or bang/int/float/list/anything registered A_CANT,
          or more than one typed float argument (A_FLOAT/A_DEFFLOAT): jcom.ramp~'s "list" A_FLOAT, A_FLOAT did
          nothing in Max 9 on Windows (user test 8, 2026-12-13: no ramp, while its one-float "float" worked);
          read such lists with A_GIMME and atom_getfloat
  WARN    A_LONG with a long/int parameter (values above 2^31 truncated on Windows; works otherwise)
  ERROR   a 32-bit "dsp" method or a dsp_add()/dsp_addv() call: Max 9 calls only "dsp64"; the 32-bit audio code
          was removed on 2026-12-11 (proved unused: no caller, no patcher sends "dsp", the compiled 64-bit code
          unchanged), so it must not come back; an external with "dsp" but no "dsp64" would be silent
  ERROR   an external that uses Max's common symbols (_sym_..., directly or through the shared Max wrappers and the
          Modular library) but never calls common_symbols_init() (or wrap...AsMax..., which does): the symbols are
          NULL and the first use crashes (jcom.stencil%, jcom.gain% at their first matrix, user test 11, 2026-12-15)
Lessons: LitterPower (A_FLOAT registration of a list function crashed), JamomaMax3 (a message named like a
method Max calls on saving crashed Max). Only reads files.
"""
import os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CALLED_BY_MAX = {'save', 'jsave', 'appendtodictionary', 'notify', 'assist', 'inletinfo', 'dblclick', 'dsp64',
                 'dsp', 'paint', 'mousedown', 'mouseup', 'mousedrag', 'mouseenter', 'mouseleave', 'mousemove',
                 'mousewheel', 'key', 'keyfilter', 'focusgained', 'focuslost', 'oksize', 'getdrawparams',
                 'patcherview_vis', 'patcherview_invis', 'getvalueof', 'setvalueof', 'preset', 'edclose',
                 'okclose', 'fileusage', 'stdargs', 'acant', 'savestate', 'loadbang', 'closebang', 'attr_modified',
                 'documentation', 'quickref', 'connectupdate', 'linenotify', 'subpatcher', 'parentpatcher'}
# methods Max sends with plain atoms (not A_CANT): bang, int, float, list, anything, and user messages
TYPED = {'A_LONG', 'A_FLOAT', 'A_SYM', 'A_DEFLONG', 'A_DEFFLOAT', 'A_DEFSYM', 'A_OBJ'}

USES_SYMBOLS = re.compile(r'\b_sym_\w+|"(?:TTClassWrapperMax|TTGraphicsClassWrapperMax|TTModularClassWrapperMax|maxGraph|MaxGraph|'
                          r'maxAudioGraph|MaxAudioGraph|Jamoma)\.h"|\bTTMatrix\w*JitterMatrix\b')
INITS_SYMBOLS = re.compile(r'\bcommon_symbols_init\s*\(|\bwrap\w*AsMax\w*\s*\(')


def external_sources():
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from externals_list import externals     # every external cmake/externals builds, with its .yml
    ymls = dict(externals())
    out = {}
    for name, yml in ymls.items():
        d = os.path.dirname(yml)
        text = open(os.path.join(ROOT, yml), encoding='latin-1').read()
        srcs = []
        for m in re.finditer(r'^\s*-\s*(\S+\.(?:cpp|c))\b', text.split('includes:')[0], re.M):
            p = re.sub(r'^(\.\./)+Core/', '', os.path.normpath(os.path.join(d, m.group(1))))
            p = os.path.normpath(p)
            if os.path.exists(os.path.join(ROOT, p)) and 'commonsyms' not in p:
                srcs.append(p)
        out[name] = srcs
    internals = sorted(os.path.join('Modular/library/Internals', f)
                       for f in os.listdir(os.path.join(ROOT, 'Modular/library/Internals')) if f.endswith('.cpp'))
    # the library registers these classes itself (jcom.send~, jcom.receive~, ...) in every external
    out['(Modular library)'] = ['Modular/library/source/jcom.core.cpp', 'Modular/library/source/Jamoma.cpp'] + internals
    return out


def no_comments(text):
    """Comments out, line numbers kept (registrations in comments are not registrations: jcom.hub)."""
    return re.sub(r'"(?:\\.|[^"\\\n])*"|//[^\n]*|/\*.*?\*/',
                  lambda m: m.group(0) if m.group(0)[0] == '"' else '\n' * m.group(0).count('\n') or ' ', text, flags=re.S)


def functions(text):
    """name -> parameter list text, for C/C++ function definitions."""
    defs = {}
    for m in re.finditer(r'^[A-Za-z_][\w\s\*:<>,]*?\b(\w+)\s*\(([^()]*)\)\s*\{', text, re.M):
        defs.setdefault(m.group(1), m.group(2))
    return defs


def params(plist):
    return [p.strip() for p in plist.split(',')] if plist.strip() not in ('', 'void') else []


def check(name, files, verbose):
    texts = {f: no_comments(open(os.path.join(ROOT, f), encoding='latin-1').read()) for f in files}
    defs = {}
    for t in texts.values():
        defs.update(functions(t))
    found = []
    for f, t in texts.items():
        for m in re.finditer(r'class_addmethod\s*\(\s*[\w\->.]+\s*,\s*\(method\)\s*&?\s*(?:\w+::)?(\w+)\s*,\s*(?:"([^"]+)"|(\w+))\s*,\s*([^;]*?)\)\s*;', t):
            fn, msg, types = m.group(1), m.group(2) or '<' + m.group(3) + '>', [x.strip() for x in m.group(4).split(',')]
            line = t.count('\n', 0, m.start()) + 1
            where = f'{f}:{line}'
            if types[-1] not in ('0', '0L', 'NULL'):
                # class_addmethod reads its type list (varargs) up to a 0: without it, it reads past the arguments
                found.append(('ERROR', where, f'{msg}: argument type list {types} does not end with 0'))
            types = [x for x in types if x not in ('0', '0L', 'NULL')]
            ps = params(defs.get(fn, ''))
            if fn not in defs:
                if verbose:
                    found.append(('info', where, f'{msg}: {fn} not found in these sources'))
                continue
            args = ps[1:]  # after the object pointer
            if msg in CALLED_BY_MAX and types != ['A_CANT'] and msg not in ('dsp',):
                found.append(('ERROR', where, f'"{msg}" is called by Max with C arguments but registered {types}'))
            if msg in ('bang', 'int', 'float', 'list', 'anything') and types == ['A_CANT']:
                found.append(('ERROR', where, f'"{msg}" registered A_CANT: typed calls (typedmess, object_method_typed) do not reach it'))
            if msg == 'dsp':
                found.append(('ERROR', where, f'32-bit "dsp" ({types}): never called by 64-bit Max, use "dsp64"'))
                continue
            # 2026-12-16 (rules from LitterPower's check): what the handler takes and Max does not pass
            passed = 3 if types == ['A_GIMME'] else len(types)
            if types != ['A_CANT'] and len(args) > passed:
                found.append(('ERROR', where, f'{msg}: registered {types or "without types"} but {fn} takes {len(args)} value(s) ({", ".join(args)}): garbage'))
                continue
            if types == ['A_GIMME'] and args and '*' not in args[0] and not re.match(r'(Symbol|t_symbol)Ptr\b', args[0]):
                found.append(('ERROR', where, f'{msg}: A_GIMME but {fn} takes "{args[0]}" (Max passes a symbol, a count and atoms)'))
                continue
            if types == ['A_GIMME']:
                if len(args) >= 2 and re.match(r'(short|int|unsigned short)\b', args[1]):
                    found.append(('ERROR', where, f'{msg}: A_GIMME but argc is "{args[1]}" (Max passes long)'))
                continue
            if sum(t_ in ('A_FLOAT', 'A_DEFFLOAT') for t_ in types) > 1:
                found.append(('ERROR', where, f'{msg}: {types}: more than one typed float argument; use A_GIMME'))
                continue
            if any(t_ in TYPED for t_ in types):
                if len(args) >= 2 and re.search(r'\bt_atom\s*\*|\bAtomPtr\b|\bt_symbol\s*\*\s*\w*\s*$', args[0]) and \
                        re.search(r'long|short|int|AtomCount', args[1]):
                    found.append(('ERROR', where, f'{msg}: registered {types} but {fn} takes a list ({", ".join(args)})'))
                    continue
                for i, t_ in enumerate(types):
                    if i >= len(args):
                        found.append(('ERROR', where, f'{msg}: registered {types} but {fn} has only {len(args)} arguments'))
                        break
                    a = args[i]
                    if t_ in ('A_FLOAT', 'A_DEFFLOAT') and not re.match(r'(double|t_atom_float|TTFloat64)\b', a):
                        found.append(('ERROR', where, f'{msg}: {t_} but parameter is "{a}" (Max passes double)'))
                    if t_ in ('A_LONG', 'A_DEFLONG') and re.match(r'(double|float|t_atom_float|TTFloat\d+)\b', a):
                        found.append(('ERROR', where, f'{msg}: {t_} but parameter is "{a}" (an integer arrives, not a float)'))
                    elif t_ in ('A_LONG', 'A_DEFLONG') and not re.match(r'(t_atom_long|t_ptr_int|TTInt64|long long|int64_t)\b', a):
                        found.append(('WARN', where, f'{msg}: {t_} but parameter is "{a}" (Max passes t_atom_long)'))
    # the new method of class_new(..., A_GIMME, 0) gets (t_symbol*, long argc, t_atom*) as well
    for f, t in texts.items():
        for m in re.finditer(r'class_new\s*\(\s*"([^"]+)"\s*,\s*\(method\)\s*(\w+)\s*,[^;]*?\bA_GIMME\b[^;]*\)\s*;', t):
            ps = params(defs.get(m.group(2), ''))
            if len(ps) >= 2 and re.match(r'(short|int|unsigned short)\b', ps[1]):
                line = t.count('\n', 0, m.start()) + 1
                found.append(('ERROR', f'{f}:{line}', f'new method {m.group(2)} of "{m.group(1)}": A_GIMME but argc is "{ps[1]}" (Max passes long)'))
    # an audio object that registers only the 32-bit "dsp" is silent in 64-bit Max
    # (per file: a class defined in one file registers both there; a wrapper in another file does not count)
    for f, t in texts.items():
        if re.search(r'class_addmethod\s*\([^;]*"dsp"\s*,', t) and \
                not re.search(r'class_addmethod\s*\([^;]*"dsp64"\s*,', t):
            found.append(('ERROR', f, 'registers the 32-bit "dsp" but no "dsp64": no audio in 64-bit Max'))
    # 32-bit perform routines (t_float vectors): Max 9 audio is 64 bit, only dsp_add64 / object_method dsp_add64
    for f, t in texts.items():
        for m in re.finditer(r'(?m)^(?!\s*//).*\bdsp_addv?\s*\(', t):
            line = t.count('\n', 0, m.start()) + 1
            found.append(('ERROR', f'{f}:{line}', '32-bit dsp_add/dsp_addv: use dsp_add64 in a "dsp64" method'))
    # only the external's own files count: the shared wrapper in its source list calls common_symbols_init() in a
    # function that jcom.stencil% never used
    code = {f: re.sub(r'//[^\n]*', '', t) for f, t in texts.items()}
    mains = [f for f, t in code.items() if re.search(r'\bext_main\s*\(', t)]
    own = '\n'.join(t for f, t in code.items() if os.path.dirname(f) in {os.path.dirname(m) for m in mains})
    if mains and USES_SYMBOLS.search(own) and not INITS_SYMBOLS.search(own):
        found.append(('ERROR', mains[0], 'uses common symbols (_sym_...) but never calls common_symbols_init(): NULL, crash'))
    return found


def self_test():
    """The rules on a small source: the old jcom.ramp~ registration must fail, the A_GIMME one pass."""
    import tempfile
    head = '#include "ext.h"\n'
    old = head + ('void ramp_list(t_ramp *x, double endValue, double time) {}\n'
                  'void f(t_class *c) { class_addmethod(c, (method)ramp_list, "list", A_FLOAT, A_FLOAT, 0L); }\n')
    new = head + ('void ramp_list(t_ramp *x, t_symbol *s, long argc, t_atom *argv) {}\n'
                  'void f(t_class *c) { class_addmethod(c, (method)ramp_list, "list", A_GIMME, 0L); }\n')
    one = head + ('void ramp_float(t_ramp *x, double v) {}\n'
                  'void f(t_class *c) { class_addmethod(c, (method)ramp_float, "float", A_FLOAT, 0L); }\n')
    untyped = one.replace('A_FLOAT, 0L', '0L')
    number = one.replace('A_FLOAT, 0L', 'A_GIMME, 0L')
    comment = untyped.replace('void f(', '//void f(')
    nosym = head + '#include "TTClassWrapperMax.h"\nextern "C" void ext_main(void* r) { TTFoundationInit(); }\n'
    sym = nosym.replace('TTFoundationInit();', 'common_symbols_init(); TTFoundationInit();')
    ok = True
    with tempfile.TemporaryDirectory() as tmp:
        for name, text, want in (('old', old, 1), ('new', new, 0), ('one float', one, 0),
                                 ('float without a type', untyped, 1), ('A_GIMME for a number', number, 1),
                                 ('in a comment', comment, 0),
                                 ('no symbols init', nosym, 1), ('symbols init', sym, 0)):
            f = os.path.join(tmp, name.replace(' ', '_') + '.cpp')
            open(f, 'w').write(text)
            errors = [r for r in check(name, [f], False) if r[0] == 'ERROR']
            good = len(errors) == want
            ok = ok and good
            print(f"{'ok  ' if good else 'FAIL'} {name}: {len(errors)} errors (expected {want})")
    return 0 if ok else 1


def main():
    args = sys.argv[1:]
    if args == ['--self-test']:
        return self_test()
    if any(a != '-v' for a in args):
        print(__doc__)
        return 2
    verbose = '-v' in args
    total = {'ERROR': 0, 'WARN': 0, 'info': 0}
    for name, files in external_sources().items():
        res = check(name, files, verbose)
        if res:
            print(f'== {name}')
            for kind, where, text in res:
                total[kind] += 1
                print(f'  {kind:5} {where}: {text}')
    print(f"\n{total['ERROR']} errors, {total['WARN']} warnings, {total['info']} notes")
    return 1 if total['ERROR'] else 0


if __name__ == '__main__':
    sys.exit(main())
