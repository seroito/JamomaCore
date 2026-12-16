/* Test of wacom.tablet.h (the tablet side of the Max object "wacom") with a stand-in for Wacom's driver: two tablets, pen, eraser and puck.
 * Runs in ctest on Linux and Windows. No tablet, no Max. What only a real tablet shows (does the driver deliver, does the pointer stand
 * still) stays a user test. */
#include <stdio.h>
#include <stdlib.h>
#ifdef _WIN32
#include <windows.h>
#else		/* the few Windows types of WINTAB.H, with their sizes on Windows */
#include <stdint.h>
#include <stddef.h>
typedef uint32_t UINT, DWORD;
typedef int32_t LONG, BOOL;
typedef uint16_t WORD, WCHAR;
typedef uint8_t BYTE;
typedef void *LPVOID, *HWND;
typedef int *LPINT;
typedef BYTE *LPBYTE;
typedef char *LPSTR;
typedef WCHAR *LPWSTR;
typedef uintptr_t WPARAM;
typedef intptr_t LPARAM, LRESULT;
#define DECLARE_HANDLE(n) typedef struct n##__ { int unused; } *n
#define NEAR
#define FAR
#define WINAPI
#define CALLBACK
#define TRUE 1
#define FALSE 0
#define WIN32 1
#endif
#include "wacom.tablet.h"

static int failed, count;
#define CHECK(text, ok) do { int good = (ok); count++; if (!good) failed++; printf("%s -- %s\n", good ? "PASS" : "FAIL", text); } while (0)

/* ---- the stand-in driver */
static int devices = 2, refuseSizes, perDevice = 1, longName, opened, closed;
static LOGCONTEXTA contexts[8];
static int enabled[8], ontop[8];
static PACKET queue[8][1000];
static int queued[8];
static struct HCTX__ places[8];

static int place(HCTX c) { return (int)((struct HCTX__ *)c - places); }

static UINT give(LPVOID out, const void *data, size_t size)
{
	if (out)
		memcpy(out, data, size);
	return (UINT)size;
}

static UINT API fake_info(UINT category, UINT index, LPVOID out)
{
	if (!category)
		return 1;
	if (category == WTI_INTERFACE && index == IFC_NDEVICES) {
		UINT n = (UINT)devices;
		return give(out, &n, sizeof(n));
	}
	if (category >= WTI_DEVICES && category < WTI_DEVICES + (UINT)devices) {
		AXIS a = {0, 0, TU_INCHES, 5080u << 16}, turn[3] = {{0, 3600, TU_CIRCLE, 3600u << 16}, {-900, 900, TU_CIRCLE, 3600u << 16}, {0, 3600, TU_CIRCLE, 3600u << 16}};
		int second = category == WTI_DEVICES + 1;
		switch (index) {
			case DVC_NAME: {
				static char name[400];
				memset(name, 'x', sizeof(name));
				name[longName] = 0;
				return longName ? give(out, name, (size_t)longName + 1) : second ? give(out, "Small", 6) : give(out, "Intuos", 7);
			}
			case DVC_X: a.axMax = second ? 1000 : 44704; return give(out, &a, sizeof(a));
			case DVC_Y: a.axMax = second ? 500 : 27940; return give(out, &a, sizeof(a));
			case DVC_NPRESSURE: a.axMax = 2047; return give(out, &a, sizeof(a));
			case DVC_ORIENTATION: if (second) return 0;		/* the second one does not know tilt */
				turn[2].axResolution = 0; return give(out, turn, sizeof(turn));
		}
		return 0;
	}
	if ((category >= WTI_DDCTXS && category < WTI_DDCTXS + (UINT)devices) || (category >= WTI_DSCTXS && category < WTI_DSCTXS + (UINT)devices)
		|| category == WTI_DEFCONTEXT || category == WTI_DEFSYSCTX) {
		LOGCONTEXTA c;
		if (!perDevice && category >= WTI_DDCTXS)
			return 0;
		memset(&c, 0, sizeof(c));
		c.lcDevice = category >= WTI_DSCTXS ? category - WTI_DSCTXS : category >= WTI_DDCTXS ? category - WTI_DDCTXS : 0;
		c.lcOptions = category >= WTI_DSCTXS || category == WTI_DEFSYSCTX ? CXO_SYSTEM : 0;
		c.lcBtnDnMask = 0xFFFFFFFF;
		return give(out, &c, sizeof(c));
	}
	if (category >= WTI_CURSORS && category < WTI_CURSORS + 6) {
		static const UINT types[3] = {0x094, 0x822, 0x82A};
		static const char *names[3] = {"Puck", "Pressure Stylus", "Eraser"};
		UINT k = (category - WTI_CURSORS) % 3;
		DWORD id = 0x1234;
		WTPKT data = PK_X | PK_Y | PK_BUTTONS | PK_NORMAL_PRESSURE;
		if (index == CSR_TYPE) return give(out, &types[k], sizeof(UINT));
		if (index == CSR_PHYSID) return give(out, &id, sizeof(id));
		if (index == CSR_PKTDATA) return give(out, &data, sizeof(data));
		if (index == CSR_NAME) return give(out, names[k], strlen(names[k]) + 1);
	}
	return 0;
}

static HCTX API fake_open(HWND w, LPLOGCONTEXTA c, BOOL on)
{
	contexts[opened] = *c;
	enabled[opened] = on;
	return (HCTX)&places[opened++];
}
static BOOL API fake_close(HCTX c) { (void)c; closed++; return TRUE; }
static BOOL API fake_enable(HCTX c, BOOL on) { enabled[place(c)] = on; return TRUE; }
static BOOL API fake_overlap(HCTX c, BOOL on) { ontop[place(c)] = on; return TRUE; }
static BOOL API fake_queue(HCTX c, int n) { (void)c; return n <= refuseSizes ? TRUE : FALSE; }
static int API fake_packets(HCTX c, int n, LPVOID out)
{
	int k = place(c), m = queued[k] < n ? queued[k] : n;
	memcpy(out, queue[k], sizeof(PACKET) * (size_t)m);
	memmove(queue[k], queue[k] + m, sizeof(PACKET) * (size_t)(queued[k] - m));
	queued[k] -= m;
	return m;
}

/* ---- what the object would send out */
static t_point points[2000];
static long from[2000];
static int npoints, nprox, closeAfter;
static t_prox proxes[50];
static t_tablets s;

static void on_point(void *owner, const t_point *p, long tablet)
{
	points[npoints] = *p;
	from[npoints++] = tablet;
	if (owner && npoints == closeAfter)
		tablets_close((t_tablets *)owner);		/* a patch that answers with nopoll */
}
static void on_prox(void *owner, const t_prox *p) { (void)owner; proxes[nprox++] = *p; }

static void put(int c, UINT cursor, LONG x, LONG y, UINT pressure, int azimuth, int altitude)
{
	PACKET p;
	memset(&p, 0, sizeof(p));
	p.pkCursor = cursor;
	p.pkX = x;
	p.pkY = y;
	p.pkNormalPressure = pressure;
	p.pkButtons = pressure ? 1 : 0;
	p.pkOrientation.orAzimuth = azimuth;
	p.pkOrientation.orAltitude = altitude;
	queue[c][queued[c]++] = p;
}
static void start(void) { opened = closed = npoints = nprox = closeAfter = 0; memset(queued, 0, sizeof(queued)); }

int main(void)
{
	int i, same;

	memset(&s, 0, sizeof(s));
	CHECK("without a driver: no tablet, no call", tablets_find(&s) == 0);
	s.f.info = fake_info; s.f.open = fake_open; s.f.close = fake_close; s.f.enable = fake_enable;
	s.f.overlap = fake_overlap; s.f.packets = fake_packets; s.f.queuesize = fake_queue;
	s.loaded = 1;
	refuseSizes = 128;
	CHECK("two tablets", tablets_find(&s) == 2 && !strcmp(s.tablet[0].name, "Intuos") && !strcmp(s.tablet[1].name, "Small"));
	CHECK("pressure levels, resolution, tilt", s.tablet[0].pressureLevels == 2048 && s.tablet[0].resolution == 5080 && s.tablet[0].tilt && !s.tablet[0].twist && !s.tablet[1].tilt);

	start();
	CHECK("both are opened", tablets_open(&s, NULL, 0, 1) == 2 && opened == 2 && contexts[1].lcDevice == 1);
	CHECK("the pen moves the pointer", (contexts[0].lcOptions & CXO_SYSTEM) && contexts[0].lcOutExtX == 44705 && contexts[0].lcPktData == PACKETDATA);
	put(0, 1, 0, 27940, 0, 0, 900);
	put(0, 1, 44704, 0, 2047, 900, 450);
	put(0, 1, 100, 100, 1024, 0, 300);
	put(0, 2, 100, 100, 1024, 2700, -450);
	put(1, 4, 10, 20, 5, 900, 450);
	CHECK("five points", tablets_read(&s, -1, NULL, on_point, on_prox) == 5);
	CHECK("top left corner is 0 0", points[0].x == 0 && points[0].y == 0 && points[0].pressure == 0 && points[0].tiltx == 0 && points[0].tilty == 0);
	CHECK("bottom right, full pressure, leaning 45 degrees to the right", points[1].x == 44704 && points[1].y == 27940 && points[1].pressure == 65535
		&& labs(points[1].tiltx - 45 * 512) <= 1 && labs(points[1].tilty) <= 1 && points[1].buttons == 1);
	CHECK("leaning 60 degrees to the top: 30720, the end of the module's range", labs(points[2].tilty - 30720) <= 1 && labs(points[2].tiltx) <= 1);
	CHECK("the eraser leans to the left", labs(points[3].tiltx + 45 * 512) <= 1);
	CHECK("a tablet without tilt gives 0", points[4].tiltx == 0 && points[4].y == 480 && from[4] == 2);
	CHECK("pen comes, leaves; eraser comes, leaves; pen of the other tablet comes", nprox == 5 && proxes[0].enter == 1 && proxes[0].kind == 1
		&& proxes[1].enter == 0 && proxes[1].kind == 1 && proxes[2].kind == 3 && proxes[2].enter == 1 && proxes[4].tablet == 2 && proxes[4].enter == 1);
	CHECK("the tools are in the menu", s.ntools == 3 && !strcmp(s.tool[0].name, "Intuos / Pressure Stylus") && !strcmp(s.tool[1].name, "Intuos / Eraser"));
	put(0, 0, 1, 1, 0, 0, 900);
	tablets_read(&s, -1, NULL, on_point, on_prox);
	CHECK("the puck", proxes[nprox - 1].kind == 2 && proxes[nprox - 1].enter == 1);
	tablets_leave(&s, NULL, on_prox);
	i = nprox;
	tablets_leave(&s, NULL, on_prox);
	CHECK("leaving is said once", proxes[nprox - 1].enter == 0 && nprox == i);

	start();
	CHECK("pointer stays: no system context", tablets_open(&s, NULL, 0, 0) == 2 && !(contexts[0].lcOptions & CXO_SYSTEM));
	CHECK("the old ones were closed first", closed == 2);
	tablets_active(&s, 0);
	same = !enabled[0] && !ontop[0] && !enabled[1];
	tablets_active(&s, 1);
	CHECK("another program in front: off; Max in front: on", same && enabled[0] && ontop[0] && enabled[1] && ontop[1]);

	start();
	CHECK("only the second tablet", tablets_open(&s, NULL, 2, 1) == 1 && contexts[0].lcDevice == 1 && tablets_index(&s, (HCTX)&places[0]) == 2);
	start();
	tablets_open(&s, NULL, 0, 1);
	put(0, 1, 5, 5, 0, 0, 900);
	put(0, 2, 6, 6, 0, 0, 900);
	CHECK("only the eraser", tablets_read(&s, 2, NULL, on_point, on_prox) == 1 && points[0].x == 6);

	start();
	tablets_open(&s, NULL, 0, 1);
	for (i = 0; i < 300; i++)
		put(0, 1, i, 0, 0, 0, 900);
	same = tablets_read(&s, -1, NULL, on_point, on_prox) == 300;
	for (i = 0; i < 300; i++)
		same = same && points[i].x == i;
	CHECK("300 waiting points come out in order", same);
	start();
	tablets_open(&s, NULL, 0, 1);
	for (i = 0; i < 900; i++)
		put(0, 1, i, 0, 0, 0, 900);
	CHECK("reading ends, the rest comes next time", tablets_read(&s, -1, NULL, on_point, on_prox) == 512 && tablets_read(&s, -1, NULL, on_point, on_prox) == 388);

	start();
	tablets_open(&s, NULL, 0, 1);
	for (i = 0; i < 10; i++)
		put(0, 1, i, 0, 0, 0, 900);
	closeAfter = 3;
	CHECK("nopoll in the middle ends it at once", tablets_read(&s, -1, &s, on_point, on_prox) == 3 && npoints == 3);

	perDevice = 0;
	start();
	CHECK("a driver without defaults per tablet", tablets_open(&s, NULL, 0, 1) == 2 && contexts[1].lcDevice == 1);
	tablets_close(&s);
	longName = 399;
	tablets_find(&s);
	CHECK("a long name is cut, not written past the end", strlen(s.tablet[0].name) == sizeof(s.tablet[0].name) - 1);
	longName = 0;
	devices = 40;
	CHECK("more tablets than places", tablets_find(&s) == TABLETS_MAX);
	devices = 0;
	CHECK("unplugged", tablets_find(&s) == 0 && tablets_open(&s, NULL, 0, 1) == 0 && tablets_read(&s, -1, NULL, on_point, on_prox) == 0);
	printf("wacom: %d tests, %d failed\n", count, failed);
	return failed != 0;
}
