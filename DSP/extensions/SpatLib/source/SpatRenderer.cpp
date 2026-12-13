/** @file
 *
 * @ingroup dspSpatLib
 *
 * @brief Base of the spatialisation methods that mix every source into every loudspeaker with a gain.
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


#include "SpatRenderer.h"
#include <thread>

#define thisTTClass			SpatRenderer


SpatRenderer::SpatRenderer(TTValue& arguments) : TTAudioObject(arguments),
	mSourceCount(0),
	mDestinationCount(0),
	mHasNext(false),
	mBusy(false)
{
	addAttributeWithSetter(SourceCount,						kTypeUInt16);
	addAttributeWithSetter(DestinationCount,				kTypeUInt16);
	addAttributeWithGetterAndSetter(SourcePositions,		kTypeFloat64);
	addAttributeWithGetterAndSetter(DestinationPositions,	kTypeFloat64);
	setProcessMethod(processAudio);
}


SpatRenderer::~SpatRenderer()
{
	;
}


TTErr SpatRenderer::setSourceCount(const TTValue& value)
{
	mSourceCount = value;
	updateGains();
	return kTTErrNone;
}


TTErr SpatRenderer::setDestinationCount(const TTValue& value)
{
	mDestinationCount = value;
	updateGains();
	return kTTErrNone;
}


TTErr SpatRenderer::getSourcePositions(TTValue& value)
{
	value = mSourcePositions;
	return kTTErrNone;
}


TTErr SpatRenderer::setSourcePositions(const TTValue& value)
{
	mSourcePositions = value;
	updateGains();
	return kTTErrNone;
}


TTErr SpatRenderer::getDestinationPositions(TTValue& value)
{
	value = mDestinationPositions;
	return kTTErrNone;
}


TTErr SpatRenderer::setDestinationPositions(const TTValue& value)
{
	mDestinationPositions = value;
	updateGains();
	return kTTErrNone;
}


std::vector<SpatRenderer::Position> SpatRenderer::positions(const TTValue& list, TTUInt16 count)
{
	std::vector<Position>	result(count);			// all 0
	const TTUInt32			size = list.getSize();

	for (TTUInt32 i = 0; i < count; i++) {
		if (i*3 < size)
			list.get(i*3, result[i].x);
		if (i*3 + 1 < size)
			list.get(i*3 + 1, result[i].y);
		if (i*3 + 2 < size)
			list.get(i*3 + 2, result[i].z);
	}
	return result;
}


void SpatRenderer::updateGains()
{
	Gains gains;

	gains.sources = mSourceCount;
	gains.destinations = mDestinationCount;
	gains.values.assign(size_t(mSourceCount) * mDestinationCount, 0.0);
	if (!gains.values.empty())
		calculateGains(gains);

	while (mBusy.exchange(true))					// the audio thread holds it only for an exchange of pointers
		std::this_thread::yield();
	std::swap(mNext, gains);
	mHasNext = true;
	mBusy.store(false);
}													// the memory of the replaced gains is freed here, not in the audio thread


TTErr SpatRenderer::processAudio(TTAudioSignalArrayPtr inputs, TTAudioSignalArrayPtr outputs)
{
	TTAudioSignal&	in = inputs->getSignal(0);
	TTAudioSignal&	out = outputs->getSignal(0);
	TTUInt16		vs = in.getVectorSizeAsInt();
	bool			glide = false;

	if (!mBusy.exchange(true)) {					// otherwise new gains are just arriving: take them in the next vector
		if (mHasNext) {
			std::swap(mBefore, mNow);
			std::swap(mNow, mNext);
			mHasNext = false;
			glide = !mBefore.values.empty();		// the first gains have nothing to glide from
		}
		mBusy.store(false);
	}

	if (out.getNumChannelsAsInt() != mNow.destinations) {
		TTValue v = mNow.destinations;

		out.setMaxNumChannels(v);
		out.setNumChannels(v);
	}
	out.clear();

	const TTUInt16 sources = std::min<TTUInt16>(in.getNumChannelsAsInt(), mNow.sources);	// further channels have no gains
	const TTUInt16 destinations = std::min<TTUInt16>(out.getNumChannelsAsInt(), mNow.destinations);

	for (TTUInt16 destination = 0; destination < destinations; destination++) {
		TTSampleValuePtr outSample = out.mSampleVectors[destination];

		for (TTUInt16 source = 0; source < sources; source++) {
			TTSampleValuePtr	inSample = in.mSampleVectors[source];
			const TTFloat64		gain = mNow.get(source, destination);
			const TTFloat64		before = glide ? mBefore.get(source, destination) : gain;

			if (gain == before) {
				if (gain != 0.0) {
					for (TTUInt16 i = 0; i < vs; i++)
						outSample[i] += inSample[i] * gain;
				}
			}
			else {
				const TTFloat64 step = (gain - before) / vs;

				for (TTUInt16 i = 0; i < vs; i++)
					outSample[i] += inSample[i] * (before + step * (i + 1));
			}
		}
	}
	return kTTErrNone;
}
