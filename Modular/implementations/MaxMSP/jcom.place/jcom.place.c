/*
 * jcom.place: put the window of the patcher this object sits in on the display of the window it
 * belongs to (its parent patcher's window).
 *
 * Jamoma057 (2026), not part of Jamoma 0.5.7. Max opens a subpatcher window ("thispatcher" "front")
 * at the position saved in the file, which is on the main display; with two or three monitors a
 * module's panel then opens far away from the module. The package scripts put a hidden jcom.place
 * to the left of every thispatcher that gets "front" (Max sends right to left, so it runs after the
 * window is open). Same approach as the window placement added in 2026 to the user's LitterPower
 * fork (lp.mrsnorris "front"), written anew here.
 *
 * Messages: front, place, bang: move the window if it is on another display than the parent's
 * window: same distance from the display's top left corner, smaller if it does not fit. Nothing
 * else (it does not open or raise the window). Always deferred to the main thread, and retried until
 * the window exists (see place_tick).
 * load NAME: open the patcher or help file NAME (found by name in the search path, as pcontrol's "load"),
 * on the display of this patcher's window and not larger than it. For the packages' start pages.
 *
 * License: BSD, as Jamoma (License.txt).
 */
#include "ext.h"
#include "ext_obex.h"
#include "ext_path.h"
#include "ext_systhread.h"
#include "jpatcher_api.h"
#include "Jamoma057WindowPlace.h"	// the placement, shared with jcom.hub and jcom.in

typedef struct _place {
	t_object	ob;
	t_object	*patcher;	// the patcher this object sits in
	void		*qelem;		// runs the placement on the main thread; freed with the object
	void		*clock;		// waits between tries; freed with the object
	long		tries;		// tries left while the window has no view yet
	long		settle;		// placements left after the view exists
} t_place;

static t_class *s_place_class = NULL;

// Test 7 (user, 2026-12-11): the first "front" opened the window on the main display, the second on the
// right one. Max makes a new window's view only after the "front" message has been handled, so the
// placement found no view and did nothing. Now it always runs deferred, tries again every
// PLACE_WAIT_MS until the view exists (at most PLACE_TRIES times), and places once more after that, in
// case Max moves a new window to its saved position as it shows it.
#define PLACE_WAIT_MS	25
#define PLACE_TRIES		40
#define PLACE_SETTLE	2

static void place_tick(t_place *x)		// main thread (qelem)
{
	if (!x->patcher)
		return;
	if (!jpatcher_get_firstview(x->patcher)) {
		if (x->tries-- > 0)
			clock_fdelay(x->clock, PLACE_WAIT_MS);
		return;
	}
	jamoma057_window_place(x->patcher, jpatcher_get_parentpatcher(x->patcher));
	if (--x->settle > 0)
		clock_fdelay(x->clock, PLACE_WAIT_MS);
}

static void place_clock(t_place *x)		// scheduler or main thread: hand over to the main thread
{
	qelem_set(x->qelem);
}

static void place_front(t_place *x)
{
	x->tries = PLACE_TRIES;
	x->settle = PLACE_SETTLE;
	qelem_set(x->qelem);	// always deferred: the window is not there yet while "front" is being sent
}

static void place_doload(t_place *x, t_symbol *name, long argc, t_atom *argv)	// main thread (defer_low)
{
	char		file[MAX_PATH_CHARS];
	short		path = 0;
	t_fourcc	type = 0;
	t_object	*p;

	strncpy_zero(file, name->s_name, MAX_PATH_CHARS);
	if (locatefile_extended(file, &path, &type, NULL, 0)) {
		object_error((t_object *)x, "%s: can't find file", name->s_name);
		return;
	}
	p = (t_object *)fileload(file, path);		// opens the window and brings it to the front
	if (!p || !x->patcher || !jpatcher_is_patcher(p))
		return;
	if (!jpatcher_get_firstview(p))
		object_method(p, gensym("vis"));		// the window now, not deferred (as jcom.hub's preset window)
	jamoma057_window_open_place(p, x->patcher);
}

static void place_load(t_place *x, t_symbol *name)
{
	if (name && *name->s_name)
		defer_low(x, (method)place_doload, name, 0, NULL);
}

static void place_assist(t_place *x, void *b, long m, long a, char *s)
{
	if (m == ASSIST_INLET)
		snprintf_zero(s, 256, "front: put this patcher's window on its parent window's display; load NAME: open a file on this one");
}

static void *place_new(t_symbol *s, long argc, t_atom *argv)
{
	t_place *x = (t_place *)object_alloc(s_place_class);

	if (x) {
		x->patcher = NULL;
		object_obex_lookup(x, gensym("#P"), &x->patcher);
		x->tries = x->settle = 0;
		x->qelem = qelem_new(x, (method)place_tick);
		x->clock = clock_new(x, (method)place_clock);
	}
	return x;
}

static void place_free(t_place *x)
{
	if (x->clock)
		object_free(x->clock);
	if (x->qelem)
		qelem_free(x->qelem);
}

void ext_main(void *r)
{
	t_class *c = class_new("jcom.place", (method)place_new, (method)place_free, sizeof(t_place), NULL,
						   A_GIMME, 0);

	class_addmethod(c, (method)place_front, "front", 0);
	class_addmethod(c, (method)place_front, "place", 0);
	class_addmethod(c, (method)place_front, "bang", 0);
	class_addmethod(c, (method)place_load, "load", A_SYM, 0);
	class_addmethod(c, (method)place_assist, "assist", A_CANT, 0);
	class_register(CLASS_BOX, c);
	s_place_class = c;
}
