/* 
 *	gain≈
 *	Jamoma AudioGraph external object for Max
 *	Copyright © 2008 by Timothy Place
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
	wrapAsMaxAudioGraph(TT("waveshaper"), "jcom.waveshaper≈", NULL);
	wrapAsMaxAudioGraph(TT("waveshaper"), "waveshaper≈", NULL);
	return 0;
}

