/** @file
 *
 * @ingroup audioGraphLibrary
 *
 * @brief AudioGraph Audio Graph Layer for Jamoma DSP
 *
 * @details Creates a wrapper for TTAudioObjects that can be used to build an audio processing graph.
 *
 * @authors Timothy Place, Trond Lossius
 *
 * @copyright Copyright © 2008, Timothy Place @n
 * This code is licensed under the terms of the "New BSD License" @n
 * http://creativecommons.org/licenses/BSD/
 */


// TODO: Why are these header files included here rather than in TTAudioGraph.h?
#include "TTAudioGraph.h"
#include "TTAudioGraphGenerator.h"
#include "TTAudioGraphObject.h"
#include "TTAudioGraphInlet.h"		// required for windows build
#ifndef JAMOMA057_NO_AUDIO_ENGINE	// Jamoma057: input/output need the PortAudio engine (see TTDSP.cpp)
#include "TTAudioGraphInput.h"
#include "TTAudioGraphOutput.h"
#endif

static bool initialized = false;


/***********************************************************/

void TTAudioGraphInit(void)
{
	if (!initialized) {
		initialized = true;
		TTDSPInit();
		TTGraphInit();
		
		TTAudioGraphGenerator::registerClass();
		TTAudioGraphObject::registerClass();
#ifndef JAMOMA057_NO_AUDIO_ENGINE
		TTAudioGraphInput::registerClass();
		TTAudioGraphOutput::registerClass();
#endif
	}
}

