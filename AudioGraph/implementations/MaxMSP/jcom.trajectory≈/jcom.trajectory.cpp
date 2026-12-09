/** @file
 *
 * @ingroup audioGraphMax
 *
 * @brief jcom.trajectory≈ - a 2D/3D trajectory generator at signal rate
 *
 * @details 
 *
 * @authors Nils Peters, Tim Place 
 *
 * @copyright Copyright © 2010, Nils Peters, Tim Place @n
 * This code is licensed under the terms of the "New BSD License" @n
 * http://creativecommons.org/licenses/BSD/
 */

#include "maxAudioGraph.h"

static int jamoma057_main(void);
extern "C" C74_EXPORT void ext_main(void* r) { jamoma057_main(); }	// Jamoma057: the Max 9 entry point
static int jamoma057_main(void)
{
	
	MaxAudioGraphWrappedClassOptionsPtr	options = new MaxAudioGraphWrappedClassOptions;
	MaxAudioGraphWrappedClassPtr			c = NULL;
		
	TTAudioGraphInit();
	options->append(TT("generator"), kTTBoolYes);
	wrapAsMaxAudioGraph(TT("trajectory"), "jcom.trajectory≈", &c, options);
	CLASS_ATTR_ENUM(c->maxClass, "mode", 0, "phasor ramp");
	wrapAsMaxAudioGraph(TT("trajectory"), "trajectory≈", &c, options);
	CLASS_ATTR_ENUM(c->maxClass, "mode", 0, "phasor ramp");
	return 0;
}

