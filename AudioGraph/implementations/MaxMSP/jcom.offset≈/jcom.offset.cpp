/* 
 *	offset≈
 *	External object for Jamoma AudioGraph
 *	Copyright © 2008 by Nils Peters
 * 
 * License: This code is licensed under the terms of the "New BSD License"
 * http://creativecommons.org/licenses/BSD/
 */

#include "maxAudioGraph.h"


static int jamoma057_main(void);
extern "C" C74_EXPORT void ext_main(void* r) { jamoma057_main(); }	// Jamoma057: the Max 9 entry point
static int jamoma057_main(void)
{
	MaxAudioGraphWrappedClassOptionsPtr	options = new MaxAudioGraphWrappedClassOptions;
	TTValue								value(0);

	TTAudioGraphInit();
	options->append(TT("nonadapting"), value); // don't change the number of out-channels in response to changes in the number of in-channels
	options->append(TT("userCanSetNumChannels"), kTTBoolNo);
	wrapAsMaxAudioGraph(TT("audio.offset"), "jcom.offset≈", NULL, options);
	return wrapAsMaxAudioGraph(TT("audio.offset"), "offset≈", NULL, options);
	
}

