/* 
 *	window≈
 *	Jamoma AudioGraph external object for Max
 *	Copyright © 2010 by Timothy Place
 * 
 * License: This code is licensed under the terms of the "New BSD License"
 * http://creativecommons.org/licenses/BSD/
 */

#include "maxAudioGraph.h"

static int jamoma057_main(void);
extern "C" C74_EXPORT void ext_main(void* r) { jamoma057_main(); }	// Jamoma057: the Max 9 entry point
static int jamoma057_main(void)
{
	TTAudioGraphInit();
	wrapAsMaxAudioGraph(TT("WindowFunction"), "jcom.window≈", NULL);
	wrapAsMaxAudioGraph(TT("WindowFunction"), "window≈", NULL);
	return 0;
}

