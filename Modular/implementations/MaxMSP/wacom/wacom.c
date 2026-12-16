/*
 * wacom: position, pressure, tilt and buttons of a Wacom tablet, for jmod.wacom on Windows.
 *
 * Jamoma057 (2026), not part of Jamoma 0.5.7. The module jmod.wacom needs an object "wacom", which existed for the Mac only (Richard
 * Dudas, Jean-Michel Couturier, CNMAT). This one is written anew, with the same messages, outlets and value ranges, and uses Wintab, the
 * interface that Wacom's Windows driver installs (Wintab32.dll; without the driver the object loads and says so).
 *
 * Messages: poll (everything as it comes), poll MS (the newest values every MS milliseconds), poll bang (a bang asks for them), nopoll,
 * xyrange 0/1/2 (position in tablet steps / 0 to 1 / 0 to 1 with the same scale for both), nopointer 1 (the pen does not move the mouse
 * pointer), bgrd 1 (also while another program is in front), flusheventqueue 1 (only the newest values), menu, getinfo, and a number:
 * the entry of the menu to listen to (0 = all). Argument: the device ID of one tool.
 * Everything runs on the main thread.
 *
 * License: BSD, as Jamoma (License.txt).
 */
#ifdef _WIN32
#include <windows.h>
#endif
#include "ext.h"
#include "ext_obex.h"
#include <math.h>
#ifdef _WIN32
#include "wacom.tablet.h"
#endif

#define EVENT_MS	5.0		// how often the queue of the driver is read in the mode "poll" (a tablet sends up to 200 points a second)

enum { POLL_OFF, POLL_EVENTS, POLL_NEWEST };

typedef struct _wacom {
	t_object	ob;
	void		*qelem, *clock;
	long		poll;			// POLL_...
	double		interval;		// ms, 0 = only on bang
	long		scale, nopointer, bgrd, flush, front;
	long		tablet, tool;	// what to listen to: tablet from 1 (0 = all), device ID (-1 = all)
	void		*out[10];
#ifdef _WIN32
	HWND		window;			// hidden, for the messages of the driver
	t_tablets	tablets;
	t_point		newest, shown;
	long		newestTablet;
	int			have, any;		// newest is new; shown is valid
#endif
} t_wacom;

enum { OUT_XY, OUT_PRESSURE, OUT_TILT, OUT_BUTTONS, OUT_ROTATION, OUT_Z, OUT_TANGENTIAL, OUT_DEVICE, OUT_PROX, OUT_MENU };

static t_class *s_wacom_class = NULL;

#ifdef _WIN32
/* ------------------------------------------------------------------ output */

static void wacom_show(t_wacom *x, const t_point *p, long tablet)		// only what has changed, right to left
{
	t_point	old = x->shown;
	int		all = !x->any;
	t_atom	a[2];

	x->shown = *p;		// before the outlets: what they trigger may come back to this object
	x->any = 1;
	if (all || p->device != old.device)
		outlet_int(x->out[OUT_DEVICE], p->device);
	if (all || p->tangential != old.tangential)
		outlet_int(x->out[OUT_TANGENTIAL], p->tangential);
	if (all || p->z != old.z)
		outlet_int(x->out[OUT_Z], p->z);
	if (all || p->rotation != old.rotation)
		outlet_int(x->out[OUT_ROTATION], p->rotation);
	if (all || p->buttons != old.buttons)
		outlet_int(x->out[OUT_BUTTONS], p->buttons);
	if (all || p->tiltx != old.tiltx || p->tilty != old.tilty) {
		atom_setlong(a, p->tiltx);
		atom_setlong(a + 1, p->tilty);
		outlet_list(x->out[OUT_TILT], NULL, 2, a);
	}
	if (all || p->pressure != old.pressure)
		outlet_int(x->out[OUT_PRESSURE], p->pressure);
	if (all || p->x != old.x || p->y != old.y) {
		if (x->scale && tablet > 0 && tablet <= x->tablets.ntablets) {
			const t_tablet	*t = &x->tablets.tablet[tablet - 1];
			double			w = (double)t->x.axMax - t->x.axMin, h = (double)t->y.axMax - t->y.axMin;

			atom_setfloat(a, p->x / w);
			atom_setfloat(a + 1, p->y / (x->scale == 2 ? w : h));
		}
		else {
			atom_setlong(a, p->x);
			atom_setlong(a + 1, p->y);
		}
		outlet_list(x->out[OUT_XY], NULL, 2, a);
	}
}

static void wacom_on_point(void *owner, const t_point *p, long tablet)
{
	t_wacom *x = (t_wacom *)owner;

	if (x->poll == POLL_EVENTS && !x->flush)
		wacom_show(x, p, tablet);
	else {
		x->newest = *p;
		x->newestTablet = tablet;
		x->have = 1;
	}
}

static void wacom_newest(t_wacom *x)
{
	if (x->have) {
		t_point p = x->newest;

		x->have = 0;
		wacom_show(x, &p, x->newestTablet);
	}
}

static void wacom_on_prox(void *owner, const t_prox *r)
{
	t_wacom	*x = (t_wacom *)owner;
	t_prox	p = *r;
	t_atom	a[11];

	wacom_newest(x);			// keep the order: first the points from before
	atom_setlong(a, p.vendor);
	atom_setlong(a + 1, p.model);
	atom_setlong(a + 2, p.pointer);
	atom_setlong(a + 3, p.device);
	atom_setlong(a + 4, p.tablet);
	atom_setlong(a + 5, p.type);
	atom_setlong(a + 6, p.serial);
	atom_setlong(a + 7, p.unique);
	atom_setlong(a + 8, p.capabilities);
	atom_setlong(a + 9, p.kind);
	atom_setlong(a + 10, p.enter);
	outlet_list(x->out[OUT_PROX], NULL, 11, a);
	if (!p.enter && x->any && x->shown.pressure) {		// the tool is gone: no pressure
		x->shown.pressure = 0;
		outlet_int(x->out[OUT_PRESSURE], 0);
	}
}

static void wacom_read(t_wacom *x)
{
	if (x->poll != POLL_OFF)
		tablets_read(&x->tablets, x->tool, x, wacom_on_point, wacom_on_prox);
}

/* ------------------------------------------------------------------ driver */

static int wacom_driver(t_wacom *x)		// the driver's library; asked again each time, the driver may be installed later
{
	HMODULE		lib;
	t_wintab	f;

	if (x->tablets.loaded)
		return 1;
	lib = LoadLibraryExW(L"Wintab32.dll", NULL, LOAD_LIBRARY_SEARCH_SYSTEM32);
	if (!lib)
		return 0;
	*(FARPROC *)&f.info = GetProcAddress(lib, "WTInfoA");
	*(FARPROC *)&f.open = GetProcAddress(lib, "WTOpenA");
	*(FARPROC *)&f.close = GetProcAddress(lib, "WTClose");
	*(FARPROC *)&f.enable = GetProcAddress(lib, "WTEnable");
	*(FARPROC *)&f.overlap = GetProcAddress(lib, "WTOverlap");
	*(FARPROC *)&f.packets = GetProcAddress(lib, "WTPacketsGet");
	*(FARPROC *)&f.queuesize = GetProcAddress(lib, "WTQueueSizeSet");
	if (!f.info || !f.open || !f.close || !f.enable || !f.overlap || !f.packets || !f.queuesize) {
		FreeLibrary(lib);
		return 0;
	}
	x->tablets.f = f;		// the library stays loaded as long as Max runs
	x->tablets.loaded = 1;
	return 1;
}

static long wacom_find(t_wacom *x)		// tablets, with a message if there is none
{
	if (!wacom_driver(x))
		object_warn((t_object *)x, "no tablet driver found: please install Wacom's driver for Windows");
	else if (!tablets_find(&x->tablets))
		object_warn((t_object *)x, "the tablet driver is there, but no tablet");
	return x->tablets.ntablets;
}

static void wacom_open(t_wacom *x)		// (re)open what is wanted
{
	if (x->poll == POLL_OFF || !x->tablets.ntablets)
		return;
	if (!tablets_open(&x->tablets, x->window, x->tablet, !x->nopointer))
		object_error((t_object *)x, "the tablet cannot be opened");
	tablets_active(&x->tablets, x->front || x->bgrd);
}

static LRESULT CALLBACK wacom_wndproc(HWND w, UINT m, WPARAM wp, LPARAM lp)
{
	t_wacom *x = (t_wacom *)GetWindowLongPtrW(w, GWLP_USERDATA);

	if (x)
		switch (m) {
			case WT_PROXIMITY:		// wp: the context, low word of lp: 0 = the tool has left
				if (!LOWORD(lp)) {
					long i = tablets_index(&x->tablets, (HCTX)wp);

					wacom_read(x);		// first what is still waiting
					if (i && i == x->tablets.nearby) {
						wacom_newest(x);
						tablets_leave(&x->tablets, x, wacom_on_prox);
					}
				}
				return 0;
			case WT_INFOCHANGE:		// a tablet was plugged in or out
				if (x->poll != POLL_OFF) {
					tablets_find(&x->tablets);
					wacom_open(x);
				}
				return 0;
			case WM_ACTIVATEAPP:
				x->front = wp != 0;
				tablets_active(&x->tablets, x->front || x->bgrd);
				break;
		}
	return DefWindowProcW(w, m, wp, lp);
}

static HWND wacom_window(t_wacom *x)
{
	static ATOM	registered = 0;
	HINSTANCE	module = NULL;
	HWND		w;

	GetModuleHandleExW(GET_MODULE_HANDLE_EX_FLAG_FROM_ADDRESS | GET_MODULE_HANDLE_EX_FLAG_UNCHANGED_REFCOUNT, (LPCWSTR)wacom_wndproc, &module);
	if (!registered) {
		WNDCLASSW c;

		memset(&c, 0, sizeof(c));
		c.lpfnWndProc = wacom_wndproc;
		c.hInstance = module;
		c.lpszClassName = L"Jamoma057wacom";
		registered = RegisterClassW(&c);
	}
	// a normal window that is never shown: one for messages only would not hear WM_ACTIVATEAPP
	w = CreateWindowExW(WS_EX_TOOLWINDOW | WS_EX_NOACTIVATE, L"Jamoma057wacom", L"", WS_POPUP, 0, 0, 1, 1, NULL, NULL, module, NULL);
	if (w)
		SetWindowLongPtrW(w, GWLP_USERDATA, (LONG_PTR)x);
	return w;
}

static int wacom_in_front(void)
{
	DWORD process = 0;

	GetWindowThreadProcessId(GetForegroundWindow(), &process);
	return process == GetCurrentProcessId();
}
#endif	/* _WIN32 */

/* ------------------------------------------------------------------ messages (main thread) */

static void wacom_tick(t_wacom *x)		// qelem
{
	if (x->poll == POLL_OFF)
		return;
#ifdef _WIN32
	wacom_read(x);
	wacom_newest(x);
#endif
	if (x->poll == POLL_EVENTS)			// asked again: an outlet may have sent nopoll
		clock_fdelay(x->clock, EVENT_MS);
	else if (x->poll == POLL_NEWEST && x->interval > 0)
		clock_fdelay(x->clock, x->interval);
}

static void wacom_clock(t_wacom *x)
{
	qelem_set(x->qelem);
}

static void wacom_dobang(t_wacom *x, t_symbol *s, long argc, t_atom *argv)
{
#ifdef _WIN32
	wacom_read(x);
	wacom_newest(x);
#endif
}

static void wacom_dopoll(t_wacom *x, t_symbol *s, long argc, t_atom *argv)
{
	double ms = 0;

	if (argc && atom_gettype(argv) == A_SYM) {
		if (atom_getsym(argv) != gensym("bang"))
			return;
	}
	else if (argc) {
		ms = fabs(atom_getfloat(argv));
		if (!(ms > 0))			// as the original: poll 0 changes nothing
			return;
		if (ms < 1)
			ms = 1;
	}
	x->poll = argc ? POLL_NEWEST : POLL_EVENTS;
	x->interval = ms;
	clock_unset(x->clock);
#ifdef _WIN32
	x->any = x->have = 0;		// the first values all come out
	x->front = wacom_in_front();
	if (!wacom_find(x)) {
		x->poll = POLL_OFF;
		return;
	}
	wacom_open(x);
	if (x->poll == POLL_EVENTS || ms > 0)
		clock_fdelay(x->clock, 0);
#else
	object_warn((t_object *)x, "tablets are read on Windows only");
#endif
}

static void wacom_donopoll(t_wacom *x, t_symbol *s, long argc, t_atom *argv)
{
	x->poll = POLL_OFF;
	clock_unset(x->clock);
	qelem_unset(x->qelem);
#ifdef _WIN32
	x->have = 0;
	tablets_close(&x->tablets);
#endif
}

static void wacom_doselect(t_wacom *x, t_symbol *s, long argc, t_atom *argv)		// a number from the menu
{
	long n = (long)atom_getlong(argv);

#ifdef _WIN32
	if (n < 0 || n > x->tablets.ntablets + x->tablets.ntools) {
		object_error((t_object *)x, "there is no menu entry %ld", n);
		return;
	}
	x->tool = -1;
	if (n <= x->tablets.ntablets)
		x->tablet = n;
	else {
		x->tool = x->tablets.tool[n - x->tablets.ntablets - 1].device;
		x->tablet = x->tablets.tool[n - x->tablets.ntablets - 1].tablet;
	}
	wacom_open(x);
#endif
}

static void wacom_dopointer(t_wacom *x, t_symbol *s, long argc, t_atom *argv)
{
	long on = atom_getlong(argv) != 0;

	if (on == x->nopointer)
		return;
	x->nopointer = on;
#ifdef _WIN32
	wacom_open(x);
#endif
}

static void wacom_dobgrd(t_wacom *x, t_symbol *s, long argc, t_atom *argv)
{
	x->bgrd = atom_getlong(argv) != 0;
#ifdef _WIN32
	tablets_active(&x->tablets, x->front || x->bgrd);
#endif
}

static void wacom_domenu(t_wacom *x, t_symbol *s, long argc, t_atom *argv)
{
#ifdef _WIN32
	t_atom	a;
	long	i;

	if (!x->tablets.ntablets)
		wacom_find(x);
	outlet_anything(x->out[OUT_MENU], gensym("clear"), 0, NULL);
	atom_setsym(&a, gensym("All tablets and tools"));
	outlet_anything(x->out[OUT_MENU], gensym("append"), 1, &a);
	for (i = 0; i < x->tablets.ntablets; i++) {
		char name[200];

		snprintf_zero(name, sizeof(name), "%s / all tools", x->tablets.tablet[i].name);
		atom_setsym(&a, gensym(name));
		outlet_anything(x->out[OUT_MENU], gensym("append"), 1, &a);
	}
	for (i = 0; i < x->tablets.ntools; i++) {
		atom_setsym(&a, gensym(x->tablets.tool[i].name));
		outlet_anything(x->out[OUT_MENU], gensym("append"), 1, &a);
	}
#endif
}

static void wacom_doinfo(t_wacom *x, t_symbol *s, long argc, t_atom *argv)
{
#ifdef _WIN32
	long i;

	if (!x->tablets.ntablets && !wacom_find(x))
		return;
	for (i = 0; i < x->tablets.ntablets; i++) {
		const t_tablet *t = &x->tablets.tablet[i];

		if (x->tablet > 0 && x->tablet != i + 1)
			continue;
		object_post((t_object *)x, "Tablet %ld name: %s", i + 1, t->name);
		object_post((t_object *)x, "X dimension: %ld", (long)(t->x.axMax - t->x.axMin));
		object_post((t_object *)x, "Y dimension: %ld", (long)(t->y.axMax - t->y.axMin));
		object_post((t_object *)x, "Resolution: %ld", t->resolution);
		object_post((t_object *)x, "Pressure levels: %ld", t->pressureLevels);
		object_post((t_object *)x, "Tilt: %s, rotation: %s", t->tilt ? "yes" : "no", t->twist ? "yes" : "no");
	}
#endif
}

// what Max calls: hand over to the main thread if the message comes from the scheduler
static void wacom_bang(t_wacom *x)
{
	defer(x, (method)wacom_dobang, NULL, 0, NULL);
}

static void wacom_int(t_wacom *x, t_atom_long n)
{
	t_atom a;

	atom_setlong(&a, n);
	defer(x, (method)wacom_doselect, NULL, 1, &a);
}

static void wacom_poll(t_wacom *x, t_symbol *s, long argc, t_atom *argv)
{
	defer(x, (method)wacom_dopoll, s, (short)argc, argv);
}

static void wacom_nopoll(t_wacom *x)
{
	defer(x, (method)wacom_donopoll, NULL, 0, NULL);
}

static void wacom_xyrange(t_wacom *x, t_symbol *s, long argc, t_atom *argv)
{
	if (argc && atom_getlong(argv) >= 0 && atom_getlong(argv) <= 2)
		x->scale = (long)atom_getlong(argv);
}

static void wacom_nopointer(t_wacom *x, t_symbol *s, long argc, t_atom *argv)
{
	if (argc)
		defer(x, (method)wacom_dopointer, s, 1, argv);
}

static void wacom_movecurs(t_wacom *x, t_symbol *s, long argc, t_atom *argv)		// the old name, the other way round
{
	t_atom a;

	if (argc) {
		atom_setlong(&a, !atom_getlong(argv));
		defer(x, (method)wacom_dopointer, s, 1, &a);
	}
}

static void wacom_bgrd(t_wacom *x, t_symbol *s, long argc, t_atom *argv)
{
	if (argc)
		defer(x, (method)wacom_dobgrd, s, 1, argv);
}

static void wacom_flush(t_wacom *x, t_symbol *s, long argc, t_atom *argv)
{
	if (argc)
		x->flush = atom_getlong(argv) != 0;
}

static void wacom_menu(t_wacom *x)
{
	defer(x, (method)wacom_domenu, NULL, 0, NULL);
}

static void wacom_getinfo(t_wacom *x)
{
	defer(x, (method)wacom_doinfo, NULL, 0, NULL);
}

static void wacom_assist(t_wacom *x, void *b, long m, long a, char *s)
{
	static const char *texts[] = {"(list) x, y position", "(int) pressure, 0 to 65535", "(list) x, y tilt, 512 per degree", "(int) button flags",
		"(int) rotation, 0 to 65535", "(int) z axis", "(int) tangential pressure", "(int) device ID", "(list) tool near the tablet", "(list) menu"};

	if (m == ASSIST_INLET)
		snprintf_zero(s, 256, "poll, nopoll, and the other messages to the tablet");
	else if (a >= 0 && a < 10)
		snprintf_zero(s, 256, "%s", texts[a]);
}

static void *wacom_new(t_symbol *s, long argc, t_atom *argv)
{
	t_wacom	*x = (t_wacom *)object_alloc(s_wacom_class);
	long	i;

	if (!x)
		return NULL;
	x->poll = POLL_OFF;
	x->interval = 0;
	x->scale = x->nopointer = x->bgrd = x->flush = 0;
	x->front = 1;
	x->tablet = 0;
	x->tool = -1;
	if (argc && atom_gettype(argv) == A_LONG)
		x->tool = (long)atom_getlong(argv);
	else if (argc && atom_gettype(argv) == A_SYM)
		object_error((t_object *)x, "\"%s\" is not supported; for the mouse use mousestate", atom_getsym(argv)->s_name);
	for (i = 9; i >= 0; i--)		// right to left
		x->out[i] = (i == OUT_MENU || i == OUT_PROX || i == OUT_TILT || i == OUT_XY) ? outlet_new(x, NULL) : intout(x);
	x->qelem = qelem_new(x, (method)wacom_tick);
	x->clock = clock_new(x, (method)wacom_clock);
#ifdef _WIN32
	memset(&x->tablets, 0, sizeof(x->tablets));
	memset(&x->newest, 0, sizeof(x->newest));
	memset(&x->shown, 0, sizeof(x->shown));
	x->newestTablet = 0;
	x->have = x->any = 0;
	x->window = wacom_window(x);
#endif
	return x;
}

static void wacom_free(t_wacom *x)
{
	x->poll = POLL_OFF;
	if (x->clock) {
		clock_unset(x->clock);
		object_free(x->clock);
	}
	if (x->qelem)
		qelem_free(x->qelem);
#ifdef _WIN32
	tablets_close(&x->tablets);
	if (x->window) {
		SetWindowLongPtrW(x->window, GWLP_USERDATA, 0);
		DestroyWindow(x->window);
	}
#endif
}

void ext_main(void *r)
{
	t_class *c = class_new("wacom", (method)wacom_new, (method)wacom_free, sizeof(t_wacom), NULL, A_GIMME, 0);

	class_addmethod(c, (method)wacom_bang, "bang", 0);
	class_addmethod(c, (method)wacom_int, "int", A_LONG, 0);
	class_addmethod(c, (method)wacom_poll, "poll", A_GIMME, 0);
	class_addmethod(c, (method)wacom_nopoll, "nopoll", 0);
	class_addmethod(c, (method)wacom_xyrange, "xyrange", A_GIMME, 0);
	class_addmethod(c, (method)wacom_nopointer, "nopointer", A_GIMME, 0);
	class_addmethod(c, (method)wacom_movecurs, "movecurs", A_GIMME, 0);
	class_addmethod(c, (method)wacom_bgrd, "bgrd", A_GIMME, 0);
	class_addmethod(c, (method)wacom_flush, "flusheventqueue", A_GIMME, 0);
	class_addmethod(c, (method)wacom_menu, "menu", 0);
	class_addmethod(c, (method)wacom_getinfo, "getinfo", 0);
	class_addmethod(c, (method)wacom_assist, "assist", A_CANT, 0);
	class_register(CLASS_BOX, c);
	s_wacom_class = c;
}
