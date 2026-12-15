#!/usr/bin/env python3
"""Run the real subscription code of jcom.core.cpp and jcom.hub.cpp without Max and check who subscribes where.

User test 11 (TU-02): jmod.10harmonics~ typed into a patcher that has a jcom.hub of its own. Objects placed before the
jcom.hub in the module's file are created before it, found the outer hub and stayed there: "No message or parameter named
factors". The outer hub also kept pointers to deleted objects.

The functions are cut out of the sources and compiled with a small stand-in for Max (patchers, boxes, object_method).

  check_hub_subscribe.py [--root DIR] [--git REV]   --git REV: judge the sources of that revision (counter-test)
  exit code: 0 = right, 1 = a check failed, 2 = cannot run
"""
import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile

CORE = "Modular/library/source/jcom.core.cpp"
HUB = "Modular/implementations/MaxMSP/jcom.hub/jcom.hub.cpp"
LIST = "Modular/library/includes/jcom.list.h"

# function name -> needed (True) or only in newer sources (False)
CORE_FUNCS = [("jcom_core_find_hub", False), ("jcom_core_subscribe", True), ("jcom_core_unsubscribe", True),
              ("jcom_core_subscriber_subscribe", True), ("jcom_core_subscriber_common_free", True)]
HUB_FUNCS = [("hub_remove_subscriber", False), ("hub_meter_number", False), ("hub_forget_object", False),
             ("hub_subscribe", True), ("hub_unsubscribe", True)]

HEAD = r'''
#include <cstdio>
#include <cstring>
#include <string>
#include <map>
#include <vector>
#include <algorithm>
#include "jcom.list.h"
#define MAX_NUM_CHANNELS 32
struct t_symbol { const char *s_name; };
static t_symbol *gensym(const char *s) {
	static std::map<std::string, t_symbol*> table;
	t_symbol *&e = table[s];
	if (!e) e = new t_symbol{strdup(s)};
	return e;
}
struct Patcher;
// one struct for every kind of Max object of the test
struct t_object {
	std::string kind, name;			// "jcom.hub", "parameter", "in", "out", "remote", "patcher", "box"
	void *impl = nullptr;			// t_hub or t_jcom_core_subscriber_common
	t_object *linked = nullptr, *preview = nullptr, *meters[MAX_NUM_CHANNELS] = {};
	std::vector<t_object*> boxes;	// patcher: its boxes in the order of creation
	t_object *parent = nullptr, *object = nullptr, *next = nullptr;
};
#define SYM(v, s) static t_symbol *v = gensym(s);
SYM(_sym_firstobject, "firstobject") SYM(_sym_nextobject, "nextobject") SYM(_sym_maxclass, "maxclass")
SYM(_sym_object, "object") SYM(_sym_parentpatcher, "parentpatcher") SYM(_sym_nothing, "")
SYM(jps_jcom_hub, "jcom.hub") SYM(jps_subscribe, "subscribe") SYM(jps_unsubscribe, "unsubscribe")
SYM(jps_core_module_name_get, "core_module_name/get") SYM(jps__gui__, "__gui__")
SYM(jps_subscribe_in, "subscribe_in") SYM(jps_subscribe_out, "subscribe_out")
SYM(jps_subscribe_remote, "subscribe_remote") SYM(jps_subscribe_parameter, "subscribe_parameter")
SYM(jps_link_in, "link_in") SYM(jps_link_out, "link_out") SYM(jps_unlink_in, "unlink_in")
SYM(jps_unlink_out, "unlink_out") SYM(jps_register_meter, "register_meter")
SYM(jps_register_preview, "register_preview")
static t_object *object_attr_getobj(t_object *o, t_symbol *a) {
	if (a == _sym_firstobject) return o->boxes.empty() ? nullptr : o->boxes[0];
	if (a == _sym_nextobject) return o->next;
	if (a == _sym_object) return o->object;
	return o->parent;
}
static t_symbol *object_attr_getsym(t_object *o, t_symbol *) { return gensym(o->object->kind.c_str()); }
#define sysmem_newptr malloc
#define sysmem_freeptr free
#define critical_enter(x)
#define critical_exit(x)
#define object_error(...)
typedef struct _subscriber { t_object *object; t_symbol *name; t_symbol *type; } t_subscriber;
typedef jcomList<t_subscriber*> subscriberList;
typedef list<t_subscriber*>::iterator subscriberIterator;
static bool subscriberIsLess(const t_subscriber *a, const t_subscriber *b) { return strcmp(a->name->s_name, b->name->s_name) < 0; }
struct t_hub {
	t_object *self; subscriberList *subscriber = new subscriberList; t_symbol *attr_name, *osc_alias; bool editing = false;
	t_object *in_object = nullptr, *out_object = nullptr, *gui_object = nullptr, *meter_object[MAX_NUM_CHANNELS] = {};
	long num_parameters = 0;
};
typedef struct _common { t_object *container, *hub; t_symbol *attr_name, *module_name, *subscriber_type; void (*custom_subscribe)(void*); } t_jcom_core_subscriber_common;
t_symbol *hub_subscribe(t_hub*, t_symbol*, t_object*, t_symbol*);
void hub_unsubscribe(t_hub*, t_object*);
// the real code passes its struct where Max expects the object: both start with the same memory in Max
static std::map<void*, t_object*> objects;
static t_object *obj(void *p) { auto i = objects.find(p); return i == objects.end() ? (t_object*)p : i->second; }
static void *object_method(void *o_, t_symbol *m, void *a = nullptr, void *b = nullptr, void *c = nullptr) {
	t_object *o = obj(o_);
	if (m == jps_subscribe) return hub_subscribe((t_hub*)o->impl, (t_symbol*)a, obj(b), (t_symbol*)c);
	if (m == jps_unsubscribe) hub_unsubscribe((t_hub*)o->impl, obj(a));
	else if (m == jps_core_module_name_get) return ((t_hub*)o->impl)->attr_name;
	else if (m == jps_link_in || m == jps_link_out) o->linked = obj(a);
	else if (m == jps_unlink_in || m == jps_unlink_out) o->linked = nullptr;
	else if (m == jps_register_preview) o->preview = a ? obj(a) : nullptr;
	else if (m == gensym("remove_meters")) for (auto &x : o->meters) x = nullptr;
	return nullptr;
}
static void *object_method(void *o, t_symbol *, int n, t_object *meter) { obj(o)->meters[n] = meter; return nullptr; }
'''

MAIN = r'''
static int failed = 0;
static void expect(bool ok, const char *what) { printf("  %s: %s\n", ok ? "ok" : "FAILED", what); failed += !ok; }
static t_object *add(t_object *patcher, t_object *o) {
	t_object *box = new t_object; box->kind = "box"; box->object = o;
	if (!patcher->boxes.empty()) patcher->boxes.back()->next = box;
	patcher->boxes.push_back(box);
	return o;
}
static t_object *new_patcher(t_object *parent) { t_object *p = new t_object; p->kind = "patcher"; p->parent = parent; return p; }
static t_hub *new_hub(t_object *patcher, const char *name) {
	t_object *o = new t_object; t_hub *h = new t_hub; o->kind = "jcom.hub"; o->impl = h; h->self = o; h->attr_name = h->osc_alias = gensym(name);
	add(patcher, o); return h;
}
static t_object *new_client(t_object *patcher, const char *name, t_symbol *type) {
	t_object *o = new t_object; auto *c = new t_jcom_core_subscriber_common();
	o->kind = "client"; o->name = name; o->impl = c; objects[c] = o;
	c->container = patcher; c->attr_name = gensym(name); c->subscriber_type = type;
	jcom_core_subscriber_subscribe(c);		// as the externals do when they are created; their box comes after
	return add(patcher, o);
}
static void refresh(t_object *patcher) {	// hub_subscriptions_refresh: every object is asked to subscribe
	for (auto *b : patcher->boxes) if (b->object->kind == "client") jcom_core_subscriber_subscribe((t_jcom_core_subscriber_common*)b->object->impl);
}
static void remove(t_object *o) { jcom_core_subscriber_common_free((t_jcom_core_subscriber_common*)o->impl); }
static int count(t_hub *h, const char *name) {
	int n = 0;
	for (auto i = h->subscriber->begin(); i != h->subscriber->end(); ++i) n += (*i)->name == gensym(name);
	return n;
}
int main() {
	printf("a module in a patcher that has its own hub\n");
	t_object *outer = new_patcher(nullptr);
	t_hub *ohub = new_hub(outer, "outer");
	t_object *oin = new_client(outer, "in", jps_subscribe_in), *oout = new_client(outer, "out", jps_subscribe_out);
	t_object *ogui = new_client(outer, "__gui__", jps_subscribe_remote), *ometer = new_client(outer, "1__meter__", jps_subscribe_remote);
	new_client(outer, "gain", jps_subscribe_parameter);
	refresh(outer);

	t_object *inner = new_patcher(outer), *sub = new_patcher(inner);
	new_client(inner, "factors", jps_subscribe_parameter);			// before the hub, as in jmod.10harmonics~
	new_client(sub, "harmonic.1/gain", jps_subscribe_parameter);
	t_object *iin = new_client(inner, "in", jps_subscribe_in), *iout = new_client(inner, "out", jps_subscribe_out);
	t_object *igui = new_client(inner, "__gui__", jps_subscribe_remote), *imeter = new_client(inner, "1__meter__", jps_subscribe_remote);
	t_hub *ihub = new_hub(inner, "10harmonics~");
	new_client(inner, "frequency", jps_subscribe_parameter);
	refresh(inner); refresh(sub);

	expect(count(ihub, "factors") == 1, "factors is in the module's hub");
	expect(count(ihub, "harmonic.1/gain") == 1, "harmonic.1/gain (in a subpatcher) is in the module's hub");
	expect(count(ihub, "frequency") == 1, "frequency (after the hub) is in the module's hub");
	expect(count(ohub, "factors") == 0 && count(ohub, "harmonic.1/gain") == 0, "the outer hub does not have them");
	expect(ihub->num_parameters == 3 && ohub->num_parameters == 1, "both hubs count their own parameters");
	expect(ihub->in_object == iin && ihub->out_object == iout && ihub->gui_object == igui && ihub->meter_object[0] == imeter, "the module's hub has the module's in, out, ui and meter");
	expect(iin->linked == iout && iout->linked == iin && iout->meters[0] == imeter && iout->preview == igui, "the module's in, out, meter and ui are linked");
	expect(ohub->in_object == oin && ohub->out_object == oout && ohub->gui_object == ogui && ohub->meter_object[0] == ometer, "the outer hub has its own in, out, ui and meter again");
	expect(oin->linked == oout && oout->linked == oin && oout->meters[0] == ometer && oout->preview == ogui, "the outer in, out, meter and ui are linked again");

	printf("asked again (both hubs refresh)\n");
	refresh(outer); refresh(inner); refresh(sub);
	expect(count(ihub, "factors") == 1 && ihub->num_parameters == 3 && ohub->num_parameters == 1, "nothing is subscribed twice");

	printf("deleted objects\n");
	remove(iin); remove(imeter); remove(igui);
	expect(!ihub->in_object && !iout->linked, "nothing points to a deleted jcom.in");
	expect(!ihub->meter_object[0] && !iout->meters[0], "nothing points to a deleted meter");
	expect(!ihub->gui_object && !iout->preview, "nothing points to a deleted jcom.ui");
	remove(iout);
	expect(!ihub->out_object, "nothing points to a deleted jcom.out");

	printf("an object without a hub of its own uses the outer one\n");
	t_object *plain = new_patcher(outer);
	new_client(plain, "depth", jps_subscribe_parameter); refresh(plain);
	expect(count(ohub, "depth") == 1, "depth is in the outer hub");
	return failed ? 1 : 0;
}
'''


def cut(source, name):
    """All definitions of a function, from its first line to the closing brace in column 1."""
    out = []
    for m in re.finditer(r"^(?!typedef)[A-Za-z_][^\n;(=]*\b%s\([^;{]*\)\s*\n\{.*?^\}" % re.escape(name), source, re.M | re.S):
        out.append(m.group(0))
    return out


def read(root, rev, path):
    if rev:
        return subprocess.run(["git", "-C", root, "show", "%s:%s" % (rev, path)], check=True, capture_output=True).stdout.decode("utf-8", "replace")
    with open(os.path.join(root, path), encoding="utf-8", errors="replace") as f:
        return f.read()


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
    for path, funcs in ((CORE, CORE_FUNCS), (HUB, HUB_FUNCS)):
        source = read(args.root, args.git, path)
        for name, needed in funcs:
            found = cut(source, name)
            if needed and not found:
                print("%s: function %s not found" % (path, name))
                return 2
            parts += found
    with tempfile.TemporaryDirectory() as tmp:
        with open(os.path.join(tmp, "jcom.list.h"), "w") as f:
            f.write(read(args.root, args.git, LIST))
        src, exe = os.path.join(tmp, "t.cpp"), os.path.join(tmp, "t")
        with open(src, "w") as f:
            f.write(HEAD + "\n".join(parts) + MAIN)
        r = subprocess.run([compiler, "-std=c++11", "-fpermissive", "-w", "-g", "-fsanitize=address", "-o", exe, src], capture_output=True, text=True)
        if r.returncode:
            print("does not compile:\n" + r.stderr[:3000])
            return 2
        r = subprocess.run([exe], capture_output=True, text=True, env=dict(os.environ, ASAN_OPTIONS="detect_leaks=0"))
        print(r.stdout + r.stderr[:2000], end="")
        print("hub subscriptions: %s" % ("right" if r.returncode == 0 else "WRONG"))
        return 1 if r.returncode else 0


if __name__ == "__main__":
    sys.exit(main())
