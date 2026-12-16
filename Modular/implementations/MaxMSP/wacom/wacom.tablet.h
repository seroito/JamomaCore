/*
 * wacom.tablet.h: the tablet side of the Max object "wacom": finds the tablets, opens a Wintab context for each, fetches the packets and
 * converts them to the values of the original Mac object (pressure 0 to 65535, tilt 512 per degree, position from the top left corner).
 * No Max calls here and the driver is called through a table of functions, so port-tools/wacom_test.c runs it with a stand-in driver.
 *
 * Jamoma057 (2026), BSD, as Jamoma (License.txt). wintab/WINTAB.H and PKTDEF.H: Wacom's, free to use and distribute (see there).
 */
#ifndef WACOM_TABLET_H
#define WACOM_TABLET_H

#include <math.h>
#include <string.h>
#define NOFIX32
#include "wintab/WINTAB.H"
#define PACKETDATA	(PK_STATUS | PK_CURSOR | PK_BUTTONS | PK_X | PK_Y | PK_Z | PK_NORMAL_PRESSURE | PK_TANGENT_PRESSURE | PK_ORIENTATION)
#define PACKETMODE	0
#include "wintab/PKTDEF.H"

#define TABLETS_MAX		16
#define TOOLS_MAX		16
#define PACKETS_MAX		64
#define FULL_PRESSURE	65535.0
#define TILT_PER_DEGREE	512.0

typedef struct {			// the functions of Wintab32.dll that are used
	UINT (API *info)(UINT, UINT, LPVOID);
	HCTX (API *open)(HWND, LPLOGCONTEXTA, BOOL);
	BOOL (API *close)(HCTX);
	BOOL (API *enable)(HCTX, BOOL);
	BOOL (API *overlap)(HCTX, BOOL);
	int (API *packets)(HCTX, int, LPVOID);
	BOOL (API *queuesize)(HCTX, int);
} t_wintab;

typedef struct {			// what the point outlets show
	long	x, y, z, pressure, tangential, tiltx, tilty, buttons, rotation, device;
} t_point;

typedef struct {			// the list of the proximity outlet
	long	vendor, model, pointer, device, tablet, type, serial, unique, capabilities, kind, enter;
} t_prox;

typedef struct {
	char	name[128];
	AXIS	x, y, pressure, tangential, turn[3];
	long	pressureLevels, resolution;
	int		tilt, twist;
	HCTX	context;
} t_tablet;

typedef struct {
	char	name[300];
	long	device, tablet;	// tablet from 1
} t_tool;

typedef struct {
	t_wintab	f;
	int			loaded;
	long		ntablets, ntools;
	t_tablet	tablet[TABLETS_MAX];
	t_tool		tool[TOOLS_MAX];
	long		nearby;		// tablet (from 1) whose tool is near it, 0 = none
	t_prox		prox;
} t_tablets;

typedef void (*t_on_point)(void *owner, const t_point *p, long tablet);
typedef void (*t_on_prox)(void *owner, const t_prox *p);

static long tablet_clip(double v, double low, double high)
{
	return (long)floor((v < low ? low : v > high ? high : v) + 0.5);
}

static long tablet_scale(long v, const AXIS *a, double low, double high)	// full range of the axis to low ... high
{
	if (a->axMax <= a->axMin)
		return 0;
	return tablet_clip(low + ((double)v - a->axMin) / ((double)a->axMax - a->axMin) * (high - low), low, high);
}

static double tablet_degrees(int v, const AXIS *a)		// axResolution: steps per full circle, normally 3600
{
	double steps = a->axUnits == TU_CIRCLE ? a->axResolution / 65536.0 : 0;
	return v * 360.0 / (steps >= 1 ? steps : 3600.0);
}

// Wintab: direction the pen leans to (azimuth, clockwise from the top edge) and height over the tablet (90 = upright, below 0 with the
// eraser). Wanted: how far it leans to the right and to the top edge.
static void tablet_tilt(const t_tablet *t, const ORIENTATION *o, long *tiltx, long *tilty)
{
	double rad = 3.14159265358979323846 / 180.0, height = fabs(tablet_degrees(o->orAltitude, &t->turn[1])) * rad;
	double side = tablet_degrees(o->orAzimuth, &t->turn[0]) * rad, lean;

	*tiltx = *tilty = 0;
	if (!t->tilt)
		return;
	lean = cos(height) / (sin(height) < 1e-6 ? 1e-6 : sin(height));
	*tiltx = tablet_clip(atan(sin(side) * lean) / rad * TILT_PER_DEGREE, -32767, 32767);
	*tilty = tablet_clip(atan(cos(side) * lean) / rad * TILT_PER_DEGREE, -32767, 32767);
}

static void tablet_point(const t_tablet *t, const PACKET *p, t_point *out)
{
	out->x = p->pkX;
	out->y = p->pkY;
	out->z = p->pkZ;
	out->pressure = tablet_scale((long)p->pkNormalPressure, &t->pressure, 0, FULL_PRESSURE);
	out->tangential = tablet_scale((long)p->pkTangentPressure, &t->tangential, -32767, 32767);
	tablet_tilt(t, &p->pkOrientation, &out->tiltx, &out->tilty);
	out->rotation = 0;
	if (t->twist)
		out->rotation = tablet_clip(tablet_degrees(p->pkOrientation.orTwist, &t->turn[2]) / 360.0 * FULL_PRESSURE, 0, FULL_PRESSURE);
	out->buttons = (long)p->pkButtons;
	out->device = (long)p->pkCursor;
}

// a text of the driver: its length is asked first, so a long name cannot write past the end
static void tablet_text(const t_wintab *f, UINT category, UINT index, char *out, size_t size, const char *none)
{
	char	text[512];
	UINT	n = f->info(category, index, NULL);

	out[0] = 0;
	memset(text, 0, sizeof(text));
	if (n && n < sizeof(text) && f->info(category, index, text)) {
		text[sizeof(text) - 1] = 0;
		strncpy(out, text, size - 1);
		out[size - 1] = 0;
	}
	if (!out[0]) {
		strncpy(out, none, size - 1);
		out[size - 1] = 0;
	}
}

static void tablets_close(t_tablets *s)
{
	long i;

	for (i = 0; i < s->ntablets; i++) {
		if (s->tablet[i].context)
			s->f.close(s->tablet[i].context);
		s->tablet[i].context = NULL;
	}
	s->nearby = 0;
}

static long tablets_find(t_tablets *s)		// reads names and ranges; returns the number of tablets
{
	UINT	n = 0, i;

	tablets_close(s);
	s->ntablets = 0;
	if (!s->loaded || !s->f.info(0, 0, NULL) || !s->f.info(WTI_INTERFACE, IFC_NDEVICES, &n))
		return 0;
	for (i = 0; i < n && s->ntablets < TABLETS_MAX; i++) {
		t_tablet *t = &s->tablet[s->ntablets];

		memset(t, 0, sizeof(*t));
		if (!s->f.info(WTI_DEVICES + i, DVC_X, &t->x) || !s->f.info(WTI_DEVICES + i, DVC_Y, &t->y) || t->x.axMax <= t->x.axMin || t->y.axMax <= t->y.axMin)
			break;		// the places of a tablet (index = category) have to stay without gaps
		tablet_text(&s->f, WTI_DEVICES + i, DVC_NAME, t->name, sizeof(t->name), "Unknown");
		s->f.info(WTI_DEVICES + i, DVC_NPRESSURE, &t->pressure);
		s->f.info(WTI_DEVICES + i, DVC_TPRESSURE, &t->tangential);
		s->f.info(WTI_DEVICES + i, DVC_ORIENTATION, t->turn);
		t->tilt = t->turn[0].axResolution && t->turn[1].axResolution;
		t->twist = t->turn[2].axResolution != 0;
		t->pressureLevels = t->pressure.axMax > t->pressure.axMin ? (long)t->pressure.axMax - t->pressure.axMin + 1 : 0;
		t->resolution = (long)(t->x.axResolution / 65536.0 * (t->x.axUnits == TU_CENTIMETERS ? 2.54 : 1.0) + 0.5);	// lines per inch
		s->ntablets++;
	}
	return s->ntablets;
}

// only: tablet from 1, or 0 = all. cursor: the pen also moves the mouse pointer. Returns the number of open contexts.
static long tablets_open(t_tablets *s, HWND window, long only, int cursor)
{
	static const int sizes[] = {256, 128, PACKETS_MAX, 32};
	long	i, n = 0;
	size_t	q;

	tablets_close(s);
	for (i = 0; i < s->ntablets; i++) {
		t_tablet	*t = &s->tablet[i];
		LOGCONTEXTA	c;

		if (only > 0 && only != i + 1)
			continue;
		memset(&c, 0, sizeof(c));
		if (!s->f.info((cursor ? WTI_DSCTXS : WTI_DDCTXS) + (UINT)i, 0, &c)) {		// the defaults of this tablet, or of any
			memset(&c, 0, sizeof(c));
			if (!s->f.info(cursor ? WTI_DEFSYSCTX : WTI_DEFCONTEXT, 0, &c))
				continue;
			c.lcDevice = (UINT)i;
		}
		strcpy(c.lcName, "Max wacom");
		c.lcOptions |= CXO_MESSAGES | (cursor ? CXO_SYSTEM : 0);		// messages: only for the tool coming near and going away
		if (!cursor)
			c.lcOptions &= ~(UINT)CXO_SYSTEM;
		c.lcMsgBase = WT_DEFBASE;
		c.lcPktData = PACKETDATA;
		c.lcPktMode = PACKETMODE;
		c.lcMoveMask = PACKETDATA;
		c.lcBtnUpMask = c.lcBtnDnMask;
		c.lcInOrgX = t->x.axMin;									// the whole tablet in its own steps; y is turned round in tablets_read
		c.lcInOrgY = t->y.axMin;
		c.lcInExtX = t->x.axMax - t->x.axMin + 1;
		c.lcInExtY = t->y.axMax - t->y.axMin + 1;
		c.lcOutOrgX = c.lcOutOrgY = 0;
		c.lcOutExtX = c.lcInExtX;
		c.lcOutExtY = c.lcInExtY;
		t->context = s->f.open(window, &c, TRUE);
		if (!t->context)
			continue;
		for (q = 0; q < sizeof(sizes) / sizeof(sizes[0]); q++)		// a refused size leaves no queue at all: ask until one is accepted
			if (s->f.queuesize(t->context, sizes[q]))
				break;
		s->f.overlap(t->context, TRUE);
		n++;
	}
	return n;
}

static void tablets_active(t_tablets *s, int on)		// Max in front: first in line; else the pen belongs to the other programs
{
	long i;

	for (i = 0; i < s->ntablets; i++)
		if (s->tablet[i].context) {
			if (on)
				s->f.enable(s->tablet[i].context, TRUE);
			s->f.overlap(s->tablet[i].context, on ? TRUE : FALSE);
			if (!on)
				s->f.enable(s->tablet[i].context, FALSE);
		}
}

static long tablets_index(const t_tablets *s, HCTX context)
{
	long i;

	for (i = 0; i < s->ntablets; i++)
		if (context && s->tablet[i].context == context)
			return i + 1;
	return 0;
}

static void tablets_leave(t_tablets *s, void *owner, t_on_prox prox)
{
	if (!s->nearby)
		return;
	s->nearby = 0;
	s->prox.enter = 0;
	prox(owner, &s->prox);
}

static void tablets_enter(t_tablets *s, long tablet, const PACKET *p, void *owner, t_on_prox prox)
{
	UINT	type = 0;
	DWORD	physid = 0;
	WTPKT	data = 0;
	char	name[128];
	long	i;
	int		puck;
	t_prox	*r = &s->prox;

	tablets_leave(s, owner, prox);		// another tool: the old one is gone
	s->f.info(WTI_CURSORS + p->pkCursor, CSR_TYPE, &type);
	s->f.info(WTI_CURSORS + p->pkCursor, CSR_PHYSID, &physid);
	s->f.info(WTI_CURSORS + p->pkCursor, CSR_PKTDATA, &data);
	memset(r, 0, sizeof(*r));
	r->vendor = 0x056A;
	r->model = tablet;
	r->pointer = r->device = (long)p->pkCursor;
	r->tablet = tablet;
	r->type = (long)type;
	r->serial = (long)physid;
	r->unique = (long)(((physid & 0xFFFFF) << 4) | (p->pkCursor & 15));
	r->capabilities = 1 | (data & PK_X ? 2 : 0) | (data & PK_Y ? 4 : 0) | (data & PK_BUTTONS ? 0x40 : 0)
		| (s->tablet[tablet - 1].tilt ? 0x180 : 0) | (data & PK_Z ? 0x200 : 0) | (data & PK_NORMAL_PRESSURE ? 0x400 : 0)
		| (data & PK_TANGENT_PRESSURE ? 0x800 : 0) | (s->tablet[tablet - 1].twist ? 0x2000 : 0);
	// 1 pen, 2 puck, 3 eraser. Wacom's driver counts puck, pen, eraser per tablet.
	puck = type ? (type & 4) && (type & 0x0F06) != 0x0804 : p->pkCursor % 3 == 0;		// 0x0804: the Art Pen, which can be turned
	if ((p->pkStatus & TPS_INVERT) || (!puck && p->pkCursor % 3 == 2))
		r->kind = 3;
	else if (puck)
		r->kind = 2;
	else
		r->kind = 1;
	r->enter = 1;
	s->nearby = tablet;
	for (i = 0; i < s->ntools; i++)
		if (s->tool[i].device == r->device && s->tool[i].tablet == tablet)
			break;
	if (i == s->ntools && s->ntools < TOOLS_MAX) {		// for the menu
		tablet_text(&s->f, WTI_CURSORS + p->pkCursor, CSR_NAME, name, sizeof(name), "Unknown");
		strcpy(s->tool[i].name, s->tablet[tablet - 1].name);
		strcat(s->tool[i].name, " / ");
		strcat(s->tool[i].name, name);
		s->tool[i].device = r->device;
		s->tool[i].tablet = tablet;
		s->ntools++;
	}
	prox(owner, r);
}

// Fetches what has arrived and hands it over in order; tool: the only one wanted, or -1. Returns the number of points.
static long tablets_read(t_tablets *s, long tool, void *owner, t_on_point point, t_on_prox prox)
{
	PACKET	p[PACKETS_MAX];
	long	i, total = 0;
	int		n, k, rounds;

	for (i = 0; i < s->ntablets; i++)
		for (rounds = 0; s->tablet[i].context && rounds < 8; rounds++) {		// an end, also if the driver delivers faster than we read
			HCTX context = s->tablet[i].context;

			n = s->f.packets(context, PACKETS_MAX, p);
			for (k = 0; k < n && k < PACKETS_MAX; k++) {
				t_point out;

				if (tool >= 0 && tool != (long)p[k].pkCursor)
					continue;
				if (s->nearby != i + 1 || s->prox.device != (long)p[k].pkCursor)
					tablets_enter(s, i + 1, &p[k], owner, prox);
				if (s->tablet[i].context != context)		// what we sent out closed it (nopoll, or another tablet)
					return total;
				tablet_point(&s->tablet[i], &p[k], &out);
				out.y = s->tablet[i].y.axMax - s->tablet[i].y.axMin - out.y;	// from the top edge, as on the Mac
				point(owner, &out, i + 1);
				total++;
				if (s->tablet[i].context != context)
					return total;
			}
			if (n < PACKETS_MAX)
				break;
		}
	return total;
}

#endif
