/* 
 * TTBlue Limiter Object
 * Copyright © 2008, Timothy Place
 * 
 * License: This code is licensed under the terms of the "New BSD License"
 * http://creativecommons.org/licenses/BSD/
 */

#include "TTLimiter.h"

#define thisTTClass			TTLimiter
#define thisTTClassName		"limiter"
#define thisTTClassTags		"audio, processor, dynamics, limiter"


TT_AUDIO_CONSTRUCTOR
, recover(0.0), lookaheadBufferIndex(0), lookaheadBuffer(NULL), gain(NULL), last(0.0)
, dcBlocker(NULL), preamp(NULL), maxBufferSize(512), attrMode(TT("exponential"))
{
	TTUInt16	initialMaxNumChannels = arguments;
	
	// register our attributes
	registerAttribute(TT("preamp"),		kTypeFloat64,	NULL,			(TTGetterMethod)&TTLimiter::getPreamp,		(TTSetterMethod)&TTLimiter::setPreamp);
	registerAttribute(TT("postamp"),	kTypeFloat64,	&attrPostamp,	(TTGetterMethod)&TTLimiter::getPostamp,		(TTSetterMethod)&TTLimiter::setPostamp);
	registerAttribute(TT("threshold"),	kTypeFloat64,	&attrThreshold,	(TTGetterMethod)&TTLimiter::getThreshold,	(TTSetterMethod)&TTLimiter::setThreshold);
	registerAttribute(TT("lookahead"),	kTypeUInt32,	&attrLookahead, (TTSetterMethod)&TTLimiter::setLookahead);
	registerAttribute(TT("release"),	kTypeFloat64,	&attrRelease,	(TTSetterMethod)&TTLimiter::setRelease);
	registerAttribute(TT("mode"),		kTypeSymbol,	&attrMode,		(TTSetterMethod)&TTLimiter::setMode);
	registerAttribute(TT("dcBlocker"),	kTypeBoolean,	&attrDCBlocker,	(TTSetterMethod)&TTLimiter::setDCBlocker);

	// register for notifications from the parent class so we can allocate memory as required
	addUpdates(MaxNumChannels);
	// register for notifications from the parent class so we can update the release/recover values
	addUpdates(SampleRate);

	// clear the history
	addMessage(clear);

	TTObjectInstantiate(kTTSym_dcblock, &dcBlocker, initialMaxNumChannels);
	TTObjectInstantiate(kTTSym_gain, &preamp, initialMaxNumChannels);

	// Set Defaults...
	setAttributeValue(kTTSym_maxNumChannels,	initialMaxNumChannels);
	setAttributeValue(TT("threshold"),		0.0);
	setAttributeValue(TT("preamp"),			0.0);
	setAttributeValue(TT("postamp"),		0.0);
	setAttributeValue(TT("lookahead"),		100);
	setAttributeValue(TT("mode"),			TT("exponential"));
	setAttributeValue(TT("release"),		1000.0);
	setAttributeValue(TT("dcBlocker"),		kTTBoolYes);
	setAttributeValue(TT("bypass"),			kTTBoolNo);

	clear();
	setProcessMethod(processAudio);
}


TTLimiter::~TTLimiter()
{
	short i;
	
	for (i=0; i<maxNumChannels; i++)
		delete [] lookaheadBuffer[i];
	delete [] lookaheadBuffer;
	delete [] gain;
	TTObjectRelease(&dcBlocker);
	TTObjectRelease(&preamp);
}


// TODO: These message receiver args should be reversed -- this is a change that should be applied throughout TTBlue
TTErr TTLimiter::updateMaxNumChannels(const TTValue& oldMaxNumChannels, TTValue&)
{
	TTUInt16	channel;
	TTUInt16	numChannels = oldMaxNumChannels;

	if (lookaheadBuffer) {
		for (channel=0; channel<numChannels; channel++)
			delete [] lookaheadBuffer[channel];
		delete [] lookaheadBuffer;
	}
	delete[] gain;

	gain = new TTSampleValue[maxBufferSize];
	lookaheadBuffer = new TTSampleValuePtr[maxNumChannels];
	for (channel=0; channel<maxNumChannels; channel++)
		lookaheadBuffer[channel] = new TTSampleValue[maxBufferSize];

	clear();
	
	dcBlocker->setAttributeValue(kTTSym_maxNumChannels, maxNumChannels);
	preamp->setAttributeValue(kTTSym_maxNumChannels, maxNumChannels);
	
	return kTTErrNone;
}


TTErr TTLimiter::updateSampleRate(const TTValue& oldSampleRate, TTValue&)
{
	setRecover();
	return kTTErrNone;
}


TTErr TTLimiter::setPreamp(const TTValue& newValue)
{
	return preamp->setAttributeValue(TT("gain"), const_cast<TTValue&>(newValue));
}

TTErr TTLimiter::getPreamp(TTValue& value)
{
	return preamp->getAttributeValue(TT("gain"), value);
}


TTErr TTLimiter::setPostamp(const TTValue& newValue)
{
	attrPostamp = TTDecibelsToLinearGain(newValue);
	return kTTErrNone;
}

TTErr TTLimiter::getPostamp(TTValue& value)
{
	value = TTLinearGainToDecibels(attrPostamp);
	return kTTErrNone;
}


TTErr TTLimiter::setThreshold(const TTValue& newValue)
{
	attrThreshold = TTDecibelsToLinearGain(newValue);
	return kTTErrNone;
}

TTErr TTLimiter::getThreshold(TTValue& value)
{
	value = TTLinearGainToDecibels(attrThreshold);
	return kTTErrNone;
}


TTErr TTLimiter::setLookahead(TTValue& newValue)
{
	attrLookahead = TTClip(TTUInt32(newValue), TTUInt32(1), maxBufferSize-1);
    lookaheadInv = 1.0 / TTFloat64(attrLookahead);
	return kTTErrNone;
}


TTErr TTLimiter::setRelease(TTValue& newValue)
{
	attrRelease = newValue;
	setRecover();
	return kTTErrNone;
}


TTErr TTLimiter::setMode(TTValue& newValue)
{
	attrMode = newValue;
	if (attrMode == TT("linear"))
		isLinear = true;
	else
		isLinear = false;
	setRecover();
	return kTTErrNone;
}


TTErr TTLimiter::setDCBlocker(TTValue& newValue)
{
	attrDCBlocker = newValue;
	return dcBlocker->setAttributeValue(TT("bypass"), !attrDCBlocker);
}


TTErr TTLimiter::clear()
{
	TTUInt32	i;
	TTUInt32	channel;
	
	for (i=0; i<maxBufferSize; i++) {
		for (channel=0; channel < maxNumChannels; channel++)
    		lookaheadBuffer[channel][i] = 0.0;
    	gain[i] = 1.0;		// gain is shared across channels
    }

	lookaheadBufferIndex = 0;	// was bp
	last = 1.0;
	setRecover();

	dcBlocker->sendMessage(TT("clear"));
	return kTTErrNone;
}


// set variables related to the time it takes for the limiter to recover from a peak in the audio
// it is based on the release time attr, which is specified in seconds
void TTLimiter::setRecover()
{
	if (!(attrRelease > 0.0)) {		// Jamoma057: no release time: back to full level at once (was a division by zero)
		recover = 1.0;
		return;
	}
	recover = 1000.0 / (attrRelease * sr);		
	if (attrMode == TT("linear"))
		recover = recover * 0.5;
	else 
		recover = recover * 0.707;
}


// Jamoma057 (2026-12-13): two faults of the 2008 code fixed. The playback position wrapped at the look-ahead instead of
// at the end of the buffer, so it was always the sample just written: no look-ahead, the level went down only at the
// peak itself. And the gain recovered to the threshold instead of to 1, so a threshold of -6 dB made everything 6 dB
// quieter. Now the buffer is a ring of maxBufferSize samples, as in tap.limi~, and the output is attrLookahead late.
TTErr TTLimiter::processAudio(TTAudioSignalArrayPtr inputs, TTAudioSignalArrayPtr outputs)
{
	TTAudioSignal&	in = inputs->getSignal(0);
	TTAudioSignal&	out = outputs->getSignal(0);
	TTUInt16		vs = in.getVectorSizeAsInt();
	TTUInt16		i;
	TTUInt32		j;
	TTSampleValue	tempSample;
	TTSampleValue	hotSample;
	TTFloat64		curgain,
					newgain,
					inc,
					acc;
	TTUInt32		lookaheadBufferPlayback,
					ind;
	TTUInt16		numchannels = TTAudioSignal::getMinChannelCount(in, out);
	TTUInt16		channel;

	// Pre-Process the input
	dcBlocker->process(in, out);	// filter out DC-Offsets (unless it is bypassed)
	preamp->process(out, in);		// copy output back to input for the rest of this process

	for (i=0; i<vs; i++) {
		hotSample = 0.0;
	
		// Analysis Stage ...
		for (channel=0; channel<numchannels; channel++) {
			tempSample = in.mSampleVectors[channel][i];
			lookaheadBuffer[channel][lookaheadBufferIndex] = tempSample * attrPostamp;
			tempSample = fabs(tempSample);
			if (tempSample > hotSample)
				hotSample = tempSample;
		}
		
		// The gain of this sample recovers from the last one, up to 1 (unchanged)
		if (isLinear || last <= 0.01)
			tempSample = last + recover;
		else
			tempSample = last + recover * last;
		if (tempSample > 1.0)
			tempSample = 1.0;
		gain[lookaheadBufferIndex] = tempSample;
		
		// Process Stage ...
		// A peak: this sample gets the gain that holds it at the threshold, and the waiting samples before it go down
		// to that gain smoothly. The loop stops at the first one that is already quiet enough.
		if (hotSample * tempSample > attrThreshold) {
			curgain = attrThreshold / hotSample;
			inc = 1.0 - curgain;
			acc = 0.0;
			for (j=0; j<=attrLookahead; j++) {
				ind = (lookaheadBufferIndex + maxBufferSize - j) % maxBufferSize;
				newgain = curgain + inc * (isLinear ? acc : acc * acc);
				if (!(newgain < gain[ind]))
					break;
				gain[ind] = newgain;
				acc += lookaheadInv;
			}
		}
		last = gain[lookaheadBufferIndex];
		
		// Actual application of the gain
		lookaheadBufferPlayback = (lookaheadBufferIndex + maxBufferSize - attrLookahead) % maxBufferSize;
		for (channel=0; channel<numchannels; channel++)
			out.mSampleVectors[channel][i] = lookaheadBuffer[channel][lookaheadBufferPlayback] * gain[lookaheadBufferPlayback];
		
		lookaheadBufferIndex = (lookaheadBufferIndex + 1) % maxBufferSize;
	}
	return kTTErrNone;
}

