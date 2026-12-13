/* 
 * TTBlue Ramp Generator
 * Copyright © 2008, Timothy Place
 * 
 * License: This code is licensed under the terms of the "New BSD License"
 * http://creativecommons.org/licenses/BSD/
 */

#include "TTRamp.h"
#include <cstring>

#define thisTTClass TTRamp
#define thisTTClassName		"ramp"
#define thisTTClassTags		"audio, generator"


TT_AUDIO_CONSTRUCTOR
, attrMode(TT("vector")), attrRampTime(0.0), rampSamples(0), attrCurrentValue(0), attrDestinationValue(0), step(0), direction(0)
{
	registerAttribute(TT("rampTime"),			kTypeFloat64,	&attrRampTime,	(TTSetterMethod)&TTRamp::setRampTime);
	registerAttribute(TT("startValue"),			kTypeFloat64,	&attrCurrentValue);
	registerAttribute(TT("destinationValue"),	kTypeFloat64,	&attrDestinationValue);
	registerAttribute(TT("mode"),				kTypeSymbol,	&attrMode,		(TTSetterMethod)&TTRamp::setMode);
	
	// Jamoma057: these were "Stop" and "RampTimeInSamples"; names are case-sensitive and jcom.ramp~ sends "stop", so it
	// never arrived (test 10). Nothing used the capital forms. rampTimeInSamples got no value (registered without).
	addMessage(stop);
	addMessageWithArguments(rampTimeInSamples);

	setAttributeValue(TT("mode"), TT("vector"));
}


TTRamp::~TTRamp()
{
	;
}


TTErr TTRamp::rampTimeInSamples(const TTValue& newValue, TTValue&)
{
	rampSamples = newValue;
	if (rampSamples == 0) {
		step = 0;
		attrCurrentValue = attrDestinationValue;
		direction = 0;
	}
	else {
		attrRampTime = 1000.0 * (rampSamples / TTFloat32(sr));
		setStep();		
	}
	setupProcess();
	return kTTErrNone;
}


TTErr TTRamp::setRampTime(const TTValue& newValue)
{
	attrRampTime = newValue;
	if ((attrRampTime <= 0.0 + kTTAntiDenormalValue) && (attrRampTime >= 0.0 - kTTAntiDenormalValue)) {
		step = 0;
		attrCurrentValue = attrDestinationValue;
		direction = 0;
	}
	else {
		rampSamples = long((attrRampTime * 0.001) * sr);
		setStep();		
	}
	setupProcess();
	return kTTErrNone;
}


TTErr TTRamp::setMode(const TTValue& newValue)
{
	attrMode = newValue;
	setupProcess();
	return kTTErrNone;
}


TTErr TTRamp::stop()
{
	step = 0;
	return kTTErrNone;
}


void TTRamp::setupProcess()
{
	if ((attrMode == TT("sample")) && (direction == kUP))
		setProcessMethod(processSampleAccurateUp);
	else if ((attrMode == TT("sample")) && (direction == kDOWN))
		setProcessMethod(processSampleAccurateDown);
	else if ((attrMode == TT("vector")) && (direction == kUP))
		setProcessMethod(processVectorAccurateUp);
	else
		setProcessMethod(processVectorAccurateDown);
}


void TTRamp::setStep()
{
	step = (attrDestinationValue - attrCurrentValue) / double(rampSamples - 1);
	direction = (step < 0);
}


// Jamoma057: the ramp is computed once per vector, in channel 1, and copied to the other channels. 0.5.7 advanced
// it once per channel, so with jcom.ramp~'s default 2 channels a ramp took half its time and the channels differed.
static void copyToOtherChannels(TTAudioSignal& out)
{
	TTUInt16 vs = out.getVectorSizeAsInt();
	for (TTUInt16 channel = 1; channel < out.getNumChannelsAsInt(); channel++)
		memcpy(out.mSampleVectors[channel], out.mSampleVectors[0], sizeof(TTSampleValue) * vs);
}


TTErr TTRamp::processVectorAccurateDown(TTAudioSignalArrayPtr inputs, TTAudioSignalArrayPtr outputs)
{
	TTAudioSignal&	out = outputs->getSignal(0);
	TTSampleValue	*outSample = out.mSampleVectors[0];

	if (step) {
		attrCurrentValue += (step * out.getVectorSizeAsInt());
		if (attrCurrentValue <= attrDestinationValue) {
			step = 0;
			attrCurrentValue = attrDestinationValue;	// clamp
		}
	}
	for (TTUInt16 i = out.getVectorSizeAsInt(); i > 0; i--)	// Jamoma057: was only the first sample;
		*outSample++ = attrCurrentValue;					// the rest of the vector kept 0 (test 7)
	copyToOtherChannels(out);
	return kTTErrNone;
}


TTErr TTRamp::processVectorAccurateUp(TTAudioSignalArrayPtr inputs, TTAudioSignalArrayPtr outputs)
{
	TTAudioSignal&	out = outputs->getSignal(0);
	TTSampleValue	*outSample = out.mSampleVectors[0];

	if (step) {
		attrCurrentValue += (step * out.getVectorSizeAsInt());
		if (attrCurrentValue >= attrDestinationValue) {
			step = 0;
			attrCurrentValue = attrDestinationValue;	// clamp
		}
	}
	for (TTUInt16 i = out.getVectorSizeAsInt(); i > 0; i--)	// Jamoma057: was only the first sample;
		*outSample++ = attrCurrentValue;					// the rest of the vector kept 0 (test 7)
	copyToOtherChannels(out);
	return kTTErrNone;
}


TTErr TTRamp::processSampleAccurateDown(TTAudioSignalArrayPtr inputs, TTAudioSignalArrayPtr outputs)
{
	TTAudioSignal&	out = outputs->getSignal(0);
	TTSampleValue	*outSample = out.mSampleVectors[0];
	TTUInt16		vs = out.getVectorSizeAsInt();

	while (vs--) {
		if (step) {
			attrCurrentValue += step;
			if (attrCurrentValue <= attrDestinationValue) {
				step = 0;
				attrCurrentValue = attrDestinationValue; // clamp
			}
		}
		*outSample++ = attrCurrentValue;
	}
	copyToOtherChannels(out);
	return kTTErrNone;
}


TTErr TTRamp::processSampleAccurateUp(TTAudioSignalArrayPtr inputs, TTAudioSignalArrayPtr outputs)
{
	TTAudioSignal&	out = outputs->getSignal(0);
	TTSampleValue	*outSample = out.mSampleVectors[0];
	TTUInt16		vs = out.getVectorSizeAsInt();

	while (vs--) {
		if (step) {
			attrCurrentValue += step;
			if (attrCurrentValue >= attrDestinationValue) {
				step = 0;
				attrCurrentValue = attrDestinationValue; // clamp
			}
		}
		*outSample++ = attrCurrentValue;
	}
	copyToOtherChannels(out);
	return kTTErrNone;
}
