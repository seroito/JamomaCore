/*
 * Jamoma057 (2026): put a patcher window on the display of another patcher's window.
 *
 * Max opens a window at the position saved in its file, on the main display; with two or three
 * monitors a module's panel, preset window or internals then opens far from the module. Used by
 * jcom.place ("thispatcher front" in patchers), by jcom.hub's preset interface window and by
 * jcom.in's "View internals". Same approach as the 2026 window placement in the user's LitterPower
 * fork (lp.mrsnorris), which works there with several monitors. Main thread only.
 *
 * License: BSD, as Jamoma (License.txt).
 */
#ifndef JAMOMA057_WINDOW_PLACE_H
#define JAMOMA057_WINDOW_PLACE_H

#include "ext.h"
#include "jpatcher_api.h"

// The patcher whose window shows p: p if it has a view, else the nearest parent with one; for a
// patcher seen inside a bpatcher or a tab, the patcher of the window's top view.
static t_object *jamoma057_window_patcher(t_object *p)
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

// Move the window of patcher win to the display that holds the window of patcher ref (its top
// middle): same distance from the display's top left corner, smaller if it does not fit, nothing if
// both are on the same display already.
static void jamoma057_window_place(t_object *win, t_object *ref)
{
	const double margin = 40.0;
	t_object *refwin = jamoma057_window_patcher(ref);
	t_rect r, from, src, dst;
	t_pt pt;

	if (!win || !refwin || refwin == win || !jpatcher_get_firstview(win))
		return;
	if (jpatcher_get_rect(refwin, &from) != MAX_ERR_NONE || jpatcher_get_rect(win, &r) != MAX_ERR_NONE)
		return;
	pt.x = from.x + 0.5 * from.width;
	pt.y = from.y + 10.0;
	jmonitor_getdisplayrect_forpoint(1, pt, &dst);		// 1: work area (without task bar)
	pt.x = r.x + 10.0;
	pt.y = r.y + 10.0;
	jmonitor_getdisplayrect_forpoint(1, pt, &src);
	if ((src.x == dst.x && src.y == dst.y && src.width == dst.width && src.height == dst.height)
		|| dst.width < margin || dst.height < margin)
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

// For a window just opened by the window of ref (a start page's button): always onto ref's display, and no
// larger than it. The rectangle is the patcher's page; Max 9 draws title, menu and tool bars outside it, so
// room is left for them (user test 9, 2026-12-13: a help window's left edge lay on the display beside).
static void jamoma057_window_open_place(t_object *win, t_object *ref)
{
	const double left = 60.0, top = 100.0, right = 50.0, bottom = 45.0;
	t_object *refwin = jamoma057_window_patcher(ref);
	t_rect r, from, dst;
	t_pt pt;

	if (!win || !refwin || refwin == win || !jpatcher_get_firstview(win))
		return;
	jamoma057_window_place(win, ref);
	if (jpatcher_get_rect(refwin, &from) != MAX_ERR_NONE || jpatcher_get_rect(win, &r) != MAX_ERR_NONE)
		return;
	pt.x = from.x + 0.5 * from.width;
	pt.y = from.y + 10.0;
	jmonitor_getdisplayrect_forpoint(1, pt, &dst);
	if (dst.width < 400.0 || dst.height < 300.0)
		return;
	if (r.width > dst.width - left - right)
		r.width = dst.width - left - right;
	if (r.height > dst.height - top - bottom)
		r.height = dst.height - top - bottom;
	if (r.x + r.width > dst.x + dst.width - right)
		r.x = dst.x + dst.width - right - r.width;
	if (r.y + r.height > dst.y + dst.height - bottom)
		r.y = dst.y + dst.height - bottom - r.height;
	if (r.x < dst.x + left)
		r.x = dst.x + left;
	if (r.y < dst.y + top)
		r.y = dst.y + top;
	jpatcher_set_rect(win, &r);
}

#endif
