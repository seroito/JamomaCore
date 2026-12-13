/** @file
 *
 * @ingroup dspSpatLib
 *
 * @brief Each source plays from the nearest loudspeaker.
 *
 * @details Jamoma057 (2026-12): new or finished here. The calculations follow Jamoma's own later code (JamomaCore 2015,
 * TTSpatDBAPRenderer and TTSpatSnapRenderer) and jcom.dbap.
 *
 * @authors Trond Lossius, Nils Peters, Timothy Place
 *
 * @copyright Copyright © 2011 by Trond Lossius, Nils Peters, and Timothy Place @n
 * This code is licensed under the terms of the "New BSD License" @n
 * http://creativecommons.org/licenses/BSD/
 */


#include "SpatSnap.h"

#define thisTTClass			SpatSnap
#define thisTTClassName		"spat.snap"
#define thisTTClassTags		"audio, spatialization, processing"

TTObjectPtr SpatSnap::instantiate(TTSymbol& name, TTValue& arguments) {return new SpatSnap(arguments);}

extern "C" void SpatSnap::registerClass() {TTClassRegister(thisTTClassName, thisTTClassTags, SpatSnap::instantiate);}


SpatSnap::SpatSnap(TTValue& arguments) : SpatRenderer(arguments)
{
	updateGains();
}


SpatSnap::~SpatSnap()
{
	;
}


void SpatSnap::calculateGains(Gains& gains)
{
	const std::vector<Position>	sources = positions(mSourcePositions, gains.sources);
	const std::vector<Position>	loudspeakers = positions(mDestinationPositions, gains.destinations);

	for (size_t s = 0; s < sources.size(); s++) {
		size_t		nearest = 0;
		TTFloat64	smallest = 0.0;					// squared

		for (size_t d = 0; d < loudspeakers.size(); d++) {
			const TTFloat64 x = sources[s].x - loudspeakers[d].x;
			const TTFloat64 y = sources[s].y - loudspeakers[d].y;
			const TTFloat64 z = sources[s].z - loudspeakers[d].z;
			const TTFloat64 distance = x*x + y*y + z*z;

			if (d == 0 || distance < smallest) {
				smallest = distance;
				nearest = d;
			}
		}
		gains.values[s * loudspeakers.size() + nearest] = 1.0;
	}
}
