/** @file
 *
 * @ingroup dspWindowFunctionLib
 *
 * @brief Generalized Window Function Wrapper for Jamoma DSP
 *
 * @details
 *
 * @authors Tim Place, Nathan Wolek, Trond Lossius,
 *
 * @copyright Copyright © 2010 by Timothy Place @n
 * This code is licensed under the terms of the "New BSD License" @n
 * http://creativecommons.org/licenses/BSD/
 */

#include "TTWindowFunction.h"

#define thisTTClass			WindowFunction
#define thisTTClassName		"WindowFunction"
#define thisTTClassTags		"audio, processor"


TT_AUDIO_CONSTRUCTOR,
	mFunctionObject(NULL),
	mNumPoints(8192),
	mPadding(0)
{
	addAttributeWithSetter(Function,	kTypeSymbol);
	addAttributeWithSetter(NumPoints,	kTypeUInt32);
	addAttributeWithSetter(Mode,		kTypeSymbol);
	addAttributeWithSetter(Padding,		kTypeUInt32);
	
	addMessageWithArguments(getFunctions);
	addMessageWithArguments(setParameter);
	
	setAttributeValue(TT("function"), TT("rectangular"));
	setAttributeValue(TT("mode"), TT("lookup"));
}


WindowFunction::~WindowFunction()
{
	delete mFunctionObject;
}


TTErr WindowFunction::setFunction(const TTValue& function)
{
	TTErr err;
	
	ProcessPause pause(*this);		// Jamoma057: the old function object is freed
	mFunction = function;
	err = TTObjectInstantiate(mFunction, &mFunctionObject, maxNumChannels);
	if (!err)
		err = fill();
	return err;
}


TTErr WindowFunction::setParameter(const TTValue& aParameterValueForTheFunction, TTValue&)
{
	TTErr err;
	
	if (aParameterValueForTheFunction.getSize() < 2)
		err = kTTErrWrongNumValues;
	else {
		TTSymbol	parameterName = aParameterValueForTheFunction;
		TTValue		v;
		
		v.copyFrom(aParameterValueForTheFunction, 1);
		err = mFunctionObject->setAttributeValue(parameterName, v);
		if (!err)
			fill();
	}

	return err;
}


TTErr WindowFunction::fill()
{
	mLookupTable.assign(mNumPoints, 0.0);
	if (mFunctionObject) {
		// Jamoma057: with 64 bits; a padding longer than the table became a large number of points past its end
		TTInt64 room = TTInt64(mNumPoints) - TTInt64(mPadding)*2;
		TTInt32 numPoints = TTInt32(room > 0 ? room : 0);
		for (TTInt32 i=0; i<numPoints; i++)
			mFunctionObject->calculate(numPoints > 1 ? i/TTFloat64(numPoints-1) : 0.0, mLookupTable[i+mPadding]);
	}
	else
		mLookupTable.assign(mNumPoints, 0.0);

	return kTTErrNone;
}


TTErr WindowFunction::setNumPoints(const TTValue& numPoints)
{
	// Jamoma057: 1 to 2^27 points (1 GB); the table cannot be empty
	ProcessPause pause(*this);
	return doSetNumPoints(TTUInt32(TTClip<TTFloat64>(TTFloat64(numPoints), 1.0, 134217728.0)));
}


TTErr WindowFunction::doSetNumPoints(const TTUInt32 numPoints)
{
	mNumPoints = numPoints;
	mLookupTable.resize(mNumPoints);
	return fill();
}


TTErr WindowFunction::setPadding(const TTValue& padding)
{
	ProcessPause pause(*this);		// Jamoma057
	mPadding = TTUInt32(TTClip<TTFloat64>(TTFloat64(padding), 0.0, 134217728.0));	// Jamoma057: a negative one became 4 billion
	return fill();
}


TTErr WindowFunction::setMode(const TTValue& mode)
{
	mMode = mode;
	if (mMode == TT("apply")) {
		setProcessMethod(processApply);
		setCalculateMethod(lookupValue);
	}
	else if (mMode == TT("generate")) {
		setProcessMethod(processGenerate);
		setCalculateMethod(calculateValue);
	}
	else {
		setProcessMethod(processLookup);
		setCalculateMethod(lookupValue);
	}
	return kTTErrNone;
}


TTErr WindowFunction::getFunctions(const TTValue&, TTValue& listOfWindowTypesToReturn)
{
	return TTGetRegisteredClassNamesForTags(listOfWindowTypesToReturn, TT("window"));
}


#if 0
#pragma mark -
#pragma mark Process Routines
#endif


inline TTErr WindowFunction::calculateValue(const TTFloat64& x, TTFloat64& y, TTPtrSizedInt data)
{
	return mFunctionObject->calculate(x, y);
}


inline TTErr WindowFunction::lookupValue(const TTFloat64& x, TTFloat64& y, TTPtrSizedInt data)
{
	TTUInt32 i = x > 0.0 ? TTUInt32(TTClip(x, 0.0, 1.0) * mNumPoints) : 0;
	y = mLookupTable[i < mNumPoints ? i : mNumPoints - 1];		// Jamoma057: an input of 1 read past the table
	return kTTErrNone;
}


TTErr WindowFunction::processGenerate(TTAudioSignalArrayPtr inputs, TTAudioSignalArrayPtr outputs)
{
	return mFunctionObject->process(inputs, outputs);
}


TTErr WindowFunction::processLookup(TTAudioSignalArrayPtr inputs, TTAudioSignalArrayPtr outputs)
{
	TT_WRAP_CALCULATE_METHOD(lookupValue)
}


TTErr WindowFunction::processApply(TTAudioSignalArrayPtr inputs, TTAudioSignalArrayPtr outputs)
{
	TTAudioSignal&		in = inputs->getSignal(0);
	TTAudioSignal&		out = outputs->getSignal(0);
	TTUInt16			vs = in.getVectorSizeAsInt();
	TTSampleValuePtr	inSample;
	TTSampleValuePtr	outSample;
	TTUInt16			numChannels = TTAudioSignal::getMinChannelCount(in, out);
	TTUInt16			channel;
	
	// In 'apply' mode we automatically update the lookup table size to the vector size
	// This is slow, but hopefully only happens once (if ever)
	if (vs != mNumPoints)
		doSetNumPoints(vs);
	
	for (channel=0; channel<numChannels; channel++) {
		inSample = in.mSampleVectors[channel];
		outSample = out.mSampleVectors[channel];
		
		for (TTUInt32 i=0; i<vs; i++)
			*outSample++ = (*inSample++) * mLookupTable[i];
	}
	return kTTErrNone;
}

