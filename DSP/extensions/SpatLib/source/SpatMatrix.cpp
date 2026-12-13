/** @file
 *
 * @ingroup dspSpatLib
 *
 * @brief Every source goes to every loudspeaker with a gain set by hand.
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


#include "SpatMatrix.h"

#define thisTTClass			SpatMatrix
#define thisTTClassName		"spat.matrix"
#define thisTTClassTags		"audio, spatialization, bypass, processing"

TTObjectPtr SpatMatrix::instantiate(TTSymbol& name, TTValue& arguments) {return new SpatMatrix(arguments);}

extern "C" void SpatMatrix::registerClass() {TTClassRegister(thisTTClassName, thisTTClassTags, SpatMatrix::instantiate);}


SpatMatrix::SpatMatrix(TTValue& arguments) : SpatRenderer(arguments),
	mDummyTest2(0.0)	// Jamoma057: was not initialized
{
	addAttribute(DummyTest, kTypeFloat64);
	addAttribute(DummyTest2, kTypeFloat64);
	setAttributeValue(TT("dummyTest"), 2.22);
	addMessageWithArguments(setLinearGain);
	addMessage(clear);
	updateGains();
}


SpatMatrix::~SpatMatrix()
{
	;
}


TTErr SpatMatrix::setLinearGain(const TTValue& value, TTValue&)
{
	const TTUInt32 size = value.getSize();

	if (!size || size % 3)
		return kTTErrWrongNumValues;
	for (TTUInt32 i = 0; i < size; i += 3) {
		TTUInt16	source, loudspeaker;
		TTFloat64	gain;

		value.get(i, source);
		value.get(i + 1, loudspeaker);
		value.get(i + 2, gain);
		mGains[std::make_pair(source, loudspeaker)] = gain;
	}
	updateGains();
	return kTTErrNone;
}


TTErr SpatMatrix::clear()
{
	mGains.clear();
	updateGains();
	return kTTErrNone;
}


void SpatMatrix::calculateGains(Gains& gains)
{
	for (const auto& gain : mGains) {				// one beyond the counts is kept for when they grow
		if (gain.first.first < gains.sources && gain.first.second < gains.destinations)
			gains.values[size_t(gain.first.first) * gains.destinations + gain.first.second] = gain.second;
	}
}
