/* 
 	tt.onepole~
 	External object for Max/MSP

 	Simple One Pole Filter Object
 	Copyright © 2010 by Timothy Place
  
	License: This code is licensed under the terms of the GNU LGPL
	http://www.gnu.org/licenses/lgpl.html 
 */

#include "TTClassWrapperMax.h"

static int jamoma057_main(void);
extern "C" C74_EXPORT void ext_main(void* r) { jamoma057_main(); }	// Jamoma057: the Max 9 entry point
static int jamoma057_main(void)
{
	TTDSPInit();
	return wrapTTClassAsMaxClass(TT("onepole"), "jcom.onepole~", NULL);
}
