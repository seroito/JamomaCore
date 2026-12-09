/* 
 *	jcom.delay~
 *	External object for Max/MSP
 *	Delays a signal using several interpolation methods
 *	Example project for JamomaDSP
 *	Copyright © 2009 by Timothy Place
 * 
 * License: This code is licensed under the terms of the "New BSD License"
 * http://creativecommons.org/licenses/BSD/
 */

#include "TTClassWrapperMax.h"

static int jamoma057_main(void);
extern "C" C74_EXPORT void ext_main(void* r) { jamoma057_main(); }	// Jamoma057: the Max 9 entry point
static int jamoma057_main(void)
{
	TTDSPInit();
	return wrapTTClassAsMaxClass(TT("delay"), "jcom.delay~", NULL);
}

