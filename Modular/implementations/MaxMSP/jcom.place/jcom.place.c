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
 * else (it does not open or raise the window). Main thread only; from other threads deferred.
 *
 * License: BSD, as Jamoma (License.txt).
 */
#include "ext.h"
#include "ext_obex.h"
#include "ext_systhread.h"
#include "jpatcher_api.h"

typedef struct _place {
	t_object	ob;
	t_object	*patcher;	// the patcher this object sits in
	void		*qelem;		// deferral from other threads; freed with the object
} t_place;

static t_class *s_place_class = NULL;

// The patcher whose window shows p: p if it has a view, else the nearest parent with one; for a
// patcher seen inside a bpatcher or a tab, the patcher of the window's top view.
static t_object *place_window_patcher(t_object *p)
{
	while (p) {
		t_object *view = jpatcher_get_firstview(p);
		if (view) {
			t_object *top = patcherview_get_topview(view);
			t_object *tp = top ? patcherview_get_patcher(top) : NULL;
			return tp ? tp : p;
		}
		p = jpatcher_get_parentpatcher(p);
	}
	return NULL;
}

static int place_same_rect(const t_rect *a, const t_rect *b)
{
	return a->x == b->x && a->y == b->y && a->width == b->width && a->height == b->height;
}

// Move the window of patcher win to the display holding the top middle of rectangle from.
static void place_move(t_object *win, const t_rect *from)
{
	const double margin = 40.0;
	t_rect r, src, dst;
	t_pt pt;

	if (!win || jpatcher_get_rect(win, &r) != MAX_ERR_NONE)
		return;
	pt.x = from->x + 0.5 * from->width;
	pt.y = from->y + 10.0;
	jmonitor_getdisplayrect_forpoint(1, pt, &dst);		// 1: work area (without task bar)
	pt.x = r.x + 10.0;
	pt.y = r.y + 10.0;
	jmonitor_getdisplayrect_forpoint(1, pt, &src);
	if (place_same_rect(&src, &dst) || dst.width < margin || dst.height < margin)
		return;

	r.x = dst.x + (r.x - src.x);
	r.y = dst.y + (r.y - src.y);
	if (r.width > dst.width - margin)
		r.width = dst.width - margin;
	if (r.height > dst.height - margin)
		r.height = dst.height - margin;
	if (r.x + r.width > dst.x + dst.width)
		r.x = dst.x + dst.width - r.width;
	if (r.y + r.height > dst.y + dst.height)
		r.y = dst.y + dst.height - r.height;
	if (r.x < dst.x)
		r.x = dst.x;
	if (r.y < dst.y)
		r.y = dst.y;
	jpatcher_set_rect(win, &r);
}

static void place_now(t_place *x)
{
	t_object *parent;
	t_rect from;

	if (!x->patcher)
		return;
	parent = place_window_patcher(jpatcher_get_parentpatcher(x->patcher));
	if (parent && jpatcher_get_rect(parent, &from) == MAX_ERR_NONE)
		place_move(x->patcher, &from);
}

static void place_front(t_place *x)
{
	if (systhread_ismainthread())
		place_now(x);
	else
		qelem_set(x->qelem);
}

static void place_assist(t_place *x, void *b, long m, long a, char *s)
{
	if (m == ASSIST_INLET)
		snprintf_zero(s, 256, "front: put this patcher's window on its parent window's display");
}

static void *place_new(t_symbol *s, long argc, t_atom *argv)
{
	t_place *x = (t_place *)object_alloc(s_place_class);

	if (x) {
		x->patcher = NULL;
		object_obex_lookup(x, gensym("#P"), &x->patcher);
		x->qelem = qelem_new(x, (method)place_now);
	}
	return x;
}

static void place_free(t_place *x)
{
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
	class_addmethod(c, (method)place_assist, "assist", A_CANT, 0);
	class_register(CLASS_BOX, c);
	s_place_class = c;
}
