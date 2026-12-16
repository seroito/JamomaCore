#!/usr/bin/env python3
"""Run the real value code of jcom.parameter and jcom.cueManager without Max: messages with and without values (2026-12-16).

- jcom.parameter: a message without a value set list_size to 0, and for integer, decimal, boolean and string nothing set it
  again: every later value reached the hub without the value. The current value must stay available to the callbacks of
  jcom.ui and jcom.hub (they read atom_list[0] although the count is 0).
- jcom.cueManager: looking for "ramp" and "comment" read one atom past the end of every cue line; a line that ends with
  "ramp" or "comment" without a value took whatever lay behind it as the value. Such a line must still be recognized.

The functions are cut out of the sources and compiled with a small stand-in for Max (as check_hub_subscribe.py).

  check_values.py [--root DIR] [--git REV]   --git REV: judge the sources of that revision (counter-test)
  exit code: 0 = right, 1 = a check failed, 2 = cannot run
"""
import argparse
import os
import shutil
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check_hub_subscribe import cut, read                        # noqa: E402

PARAM = "Modular/implementations/MaxMSP/jcom.parameter/jcom.parameter.cpp"
CUE = "Modular/implementations/MaxMSP/jcom.cuemanager/jcom.cuemanager.cpp"

HEAD = r'''
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cmath>
#include <map>
#include <string>
#include <vector>
struct t_symbol { const char *s_name; };
typedef t_symbol *SymbolPtr;
static t_symbol *gensym(const char *s) {
	static std::map<std::string, t_symbol*> table;
	t_symbol *&e = table[s];
	if (!e) e = new t_symbol{strdup(s)};
	return e;
}
struct t_object {};
enum { A_NOTHING, A_LONG, A_FLOAT, A_SYM };
struct t_atom { short a_type; union { long long w_long; double w_float; t_symbol *w_sym; } a_w; };
typedef t_atom *AtomPtr; typedef long AtomCount; typedef void (*method)(void*);
// Max's own functions: a missing atom (NULL) is 0 or the empty name (read in Max.exe 9, 2026-12-16)
static long atom_gettype(const t_atom *a) { return a ? a->a_type : 0; }
static long long atom_getlong(const t_atom *a) { return !a ? 0 : a->a_type == A_LONG ? a->a_w.w_long : a->a_type == A_FLOAT ? (long long)a->a_w.w_float : 0; }
static double atom_getfloat(const t_atom *a) { return !a ? 0 : a->a_type == A_LONG ? a->a_w.w_long : a->a_type == A_FLOAT ? a->a_w.w_float : 0; }
static t_symbol *atom_getsym(const t_atom *a) { return a && a->a_type == A_SYM ? a->a_w.w_sym : gensym(""); }
static void atom_setlong(t_atom *a, long long v) { a->a_type = A_LONG; a->a_w.w_long = v; }
static void atom_setfloat(t_atom *a, double v) { a->a_type = A_FLOAT; a->a_w.w_float = v; }
static void atom_setsym(t_atom *a, t_symbol *v) { a->a_type = A_SYM; a->a_w.w_sym = v; }
static void jcom_core_atom_copy(t_atom *a, t_atom *b) { *a = *b; }
#define sysmem_copyptr(a, b, n) memcpy(b, a, n)
#define qelem_set(x)
#define outlet_int(...)
#define outlet_bang(...)
#define object_notify(...)
#define JAMOMA_LISTSIZE 512
#define YES true
#define NO false
#define _sym_nothing gensym("")
#define jps_integer gensym("integer")
#define jps_decimal gensym("decimal")
#define jps_boolean gensym("boolean")
#define jps_string gensym("string")
#define jps_decimalArray gensym("decimalArray")
#define jps_integerArray gensym("integerArray")
#define jps_feedback gensym("__feedback__")
#define attr_value atom_list[0]
#define attr_valueTemp atom_listTemp[0]
enum { k_outlet_direct };
struct Ramper { void stop() {} };
typedef void (*t_jcom_valuecallback)(void*, t_symbol*, long, t_atom*);
struct t_param {
	struct { t_symbol *attr_name, *attr_type; long attr_repetitions; t_object *hub; } common;
	t_atom atom_list[JAMOMA_LISTSIZE], atom_listTemp[JAMOMA_LISTSIZE]; long list_size, listTemp_size;
	void *outlets[4], *ui_qelem, *callback, *callbackArg; long attr_ui_freeze; Ramper *ramper;
	bool isSending, isOverriding, isInitialised, receivedCallback; void (*param_output)(void*);
};
static void param_convert_units(t_param*, long, t_atom*, long*, AtomPtr*, bool*) {}
static bool param_clip_int(t_param*) { return false; }
static void param_list(t_param*, t_symbol*, long, t_atom*) {}
void param_send_feedback(t_param *x);
static std::vector<t_atom> sent; static long long shown = -1;
static void object_method_typed(t_object*, t_symbol*, long n, t_atom *a, void*) { sent.assign(a, a + n); }
static void ui_gain(void*, t_symbol*, long, t_atom *argv) { shown = atom_getlong(argv); }	// as in jcom.ui.internals.cpp
struct t_cuemng { t_symbol *ps_ramp, *ps_comment; };
static t_symbol *ps_ramp_global = gensym("global");
#define NO_RAMP -1
#define GLOBAL_RAMP -2
'''

MAIN = r'''
static int failed = 0;
static void expect(bool ok, const char *what) { printf("  %s: %s\n", ok ? "ok" : "FAILED", what); failed += !ok; }
// the line in a block of exactly its size, so that AddressSanitizer sees every read behind it
static t_atom *line(std::vector<t_atom> v) { t_atom *a = (t_atom*)malloc(sizeof(t_atom) * v.size()); memcpy((void*)a, v.data(), sizeof(t_atom) * v.size()); return a; }
static t_atom L(long v) { t_atom a; atom_setlong(&a, v); return a; }
static t_atom S(const char *s) { t_atom a; atom_setsym(&a, gensym(s)); return a; }
int main() {
	for (const char *type : {"integer", "boolean"}) {
		printf("jcom.parameter, type %s\n", type);
		static t_object hub; t_param *x = new t_param(); t_atom v;
		x->common = {gensym("gain"), gensym(type), 1, &hub}; x->list_size = 1; x->param_output = &param_output_int; x->callback = (void*)ui_gain;
		atom_setlong(&x->atom_list[0], 0); atom_setlong(&x->atom_listTemp[0], 0);
		v = L(100); param_dispatched(x, gensym("dispatched"), 1, &v);
		expect(sent.size() == 2 && atom_getlong(&sent[1]) == 100 && shown == 100, "a value reaches the hub and jcom.ui");
		param_dispatched(x, gensym("dispatched"), 0, NULL);
		expect(shown == 100, "a message without a value: jcom.ui keeps the current value");
		v = L(80); param_dispatched(x, gensym("dispatched"), 1, &v);
		expect(sent.size() == 2 && atom_getlong(&sent[sent.size() - 1]) == 80 && shown == 80, "the next value reaches the hub with its value");
	}
	printf("jcom.cueManager\n");
	t_cuemng c = {gensym("ramp"), gensym("comment")}; long pos;
	t_atom *a = line({L(1), S("ramp"), L(500)});
	expect(cuemng_check_ramp(&c, &pos, 3, a) == 500 && pos == 1, "value ramp 500: the ramp is found");
	expect(cuemng_check_ramp(&c, &pos, 1, a) == NO_RAMP && pos == -1, "a leftover ramp 500 behind the line is not taken");
	expect(cuemng_check_ramp(&c, &pos, 2, a) == NO_RAMP && pos == 1, "ramp without a value at the end: recognized, no ramp");
	a = line({S("ramp"), S("global")});
	expect(cuemng_check_ramp(&c, &pos, 2, a) == GLOBAL_RAMP && pos == 0, "ramp global");
	a = line({S("x"), S("comment"), S("text")});
	expect(cuemng_check_comment(&c, &pos, 3, a) == gensym("text") && pos == 1, "comment text: the comment is found");
	expect(cuemng_check_comment(&c, &pos, 1, a) == gensym("") && pos == -1, "a leftover comment behind the line is not taken");
	expect(cuemng_check_comment(&c, &pos, 2, a) == gensym("") && pos == 1, "comment without a text at the end: recognized, empty");
	expect(cuemng_check_ramp(&c, &pos, -1, a) == NO_RAMP && pos == -1, "nothing after the cue's name");
	fflush(stdout);
	a = line({L(1), L(2)});
	cuemng_check_ramp(&c, &pos, 2, a); cuemng_check_comment(&c, &pos, 2, a);	// AddressSanitizer stops here if one reads too far
	printf("  ok: no read behind the line\n");
	return failed ? 1 : 0;
}
'''


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    ap.add_argument("--git", metavar="REV")
    args = ap.parse_args()
    compiler = shutil.which("g++") or shutil.which("clang++")
    if not compiler:
        print("no C++ compiler (g++ or clang++)")
        return 2
    parts = []
    for path, names in ((PARAM, ("param_output_int", "param_dispatched", "param_send_feedback")),
                        (CUE, ("cuemng_check_ramp", "cuemng_check_comment"))):
        source = read(args.root, args.git, path).replace("\r\n", "\n")
        for name in names:
            found = cut(source, name)
            if not found:
                print("%s: function %s not found" % (path, name))
                return 2
            parts += found
    with tempfile.TemporaryDirectory() as tmp:
        src, exe = os.path.join(tmp, "t.cpp"), os.path.join(tmp, "t")
        with open(src, "w") as f:
            f.write(HEAD + "\n".join(parts) + MAIN)
        r = subprocess.run([compiler, "-std=c++11", "-fpermissive", "-w", "-g", "-fsanitize=address", "-o", exe, src], capture_output=True, text=True)
        if r.returncode:
            print("does not compile:\n" + r.stderr[:3000])
            return 2
        r = subprocess.run([exe], capture_output=True, text=True, env=dict(os.environ, ASAN_OPTIONS="detect_leaks=0"))
        print(r.stdout + r.stderr[:600], end="")
        print("values: %s" % ("right" if r.returncode == 0 else "WRONG"))
        return 1 if r.returncode else 0


if __name__ == "__main__":
    sys.exit(main())
