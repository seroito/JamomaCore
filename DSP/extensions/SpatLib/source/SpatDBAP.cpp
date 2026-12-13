/** @file
 *
 * @ingroup dspSpatLib
 *
 * @brief Distance-based amplitude panning.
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


#include "SpatDBAP.h"
#include <cmath>

#define thisTTClass			SpatDBAP
#define thisTTClassName		"spat.dbap"
#define thisTTClassTags		"audio, spatialization, processing"

TTObjectPtr SpatDBAP::instantiate(TTSymbol& name, TTValue& arguments) {return new SpatDBAP(arguments);}

extern "C" void SpatDBAP::registerClass() {TTClassRegister(thisTTClassName, thisTTClassTags, SpatDBAP::instantiate);}


SpatDBAP::SpatDBAP(TTValue& arguments) : SpatRenderer(arguments),
	mRolloff(6.0)
{
	addAttributeWithSetter(Rolloff,					kTypeFloat64);
	addAttributeWithGetterAndSetter(SourceWidths,	kTypeFloat64);
	updateGains();
}


SpatDBAP::~SpatDBAP()
{
	;
}


TTErr SpatDBAP::setRolloff(const TTValue& value)
{
	TTFloat64 rolloff = value;

	if (!(rolloff > 0.0))							// as in jcom.dbap
		return kTTErrInvalidValue;
	mRolloff = rolloff;
	updateGains();
	return kTTErrNone;
}


TTErr SpatDBAP::getSourceWidths(TTValue& value)
{
	value = mSourceWidths;
	return kTTErrNone;
}


TTErr SpatDBAP::setSourceWidths(const TTValue& value)
{
	mSourceWidths = value;
	updateGains();
	return kTTErrNone;
}


void SpatDBAP::calculateGains(Gains& gains)
{
	const std::vector<Position>	sources = positions(mSourcePositions, gains.sources);
	const std::vector<Position>	loudspeakers = positions(mDestinationPositions, gains.destinations);
	const size_t				count = loudspeakers.size();

	// How far the loudspeakers are spread: the width of a source is relative to it, as "blur" in jcom.dbap.
	Position	mean = {0.0, 0.0, 0.0};
	TTFloat64	spread = 0.0;						// squared

	for (const Position& p : loudspeakers) {
		mean.x += p.x / count;
		mean.y += p.y / count;
		mean.z += p.z / count;
	}
	for (const Position& p : loudspeakers)
		spread += (p.x-mean.x)*(p.x-mean.x) + (p.y-mean.y)*(p.y-mean.y) + (p.z-mean.z)*(p.z-mean.z);
	if (count > 1)
		spread /= count - 1;

	const TTFloat64			exponent = mRolloff / (20.0 * log10(2.0));	// 6 dB: about 1, gain = 1 / distance
	std::vector<TTFloat64>	distance(count);							// squared

	for (size_t s = 0; s < sources.size(); s++) {
		TTFloat64 width = 0.0;

		if (s < mSourceWidths.getSize())
			mSourceWidths.get(s, width);

		// Never 0: a source that is a point exactly on a loudspeaker would divide by zero. jcom.dbap starts with this width.
		width = std::max(fabs(width), 0.000001);

		const TTFloat64	added = std::max(width * width * spread, 1e-24);
		TTFloat64		nearest = 0.0;

		for (size_t d = 0; d < count; d++) {
			const TTFloat64 x = sources[s].x - loudspeakers[d].x;
			const TTFloat64 y = sources[s].y - loudspeakers[d].y;
			const TTFloat64 z = sources[s].z - loudspeakers[d].z;

			distance[d] = x*x + y*y + z*z + added;
			if (d == 0 || distance[d] < nearest)
				nearest = distance[d];
		}

		// Relative to the nearest loudspeaker, so that no rolloff leads to numbers that are too large or too small.
		TTFloat64	power = 0.0;
		TTFloat64*	gain = &gains.values[s * count];

		for (size_t d = 0; d < count; d++) {
			gain[d] = pow(nearest / distance[d], 0.5 * exponent);
			power += gain[d] * gain[d];
		}
		for (size_t d = 0; d < count; d++)
			gain[d] /= sqrt(power);
	}
}
