/** @file
 *
 * @ingroup dspLibrary
 *
 * @brief #TTAudioObjectArray is a wrapper for an array of audio objects
 *
 * @details
 *
 * @authors Tim Place, Nils Peters, Trond Lossius
 *
 * @copyright Copyright © 2011 by Timothy Place and Nils Peters @n
 * This code is licensed under the terms of the "New BSD License" @n
 * http://creativecommons.org/licenses/BSD/
 */


#include "TTDSP.h"
#include "TTAudioObjectArray.h"


#define thisTTClass			TTAudioObjectArray
#define thisTTClassName		"array"
#define thisTTClassTags		"audio, array"


TT_AUDIO_CONSTRUCTOR,
	mSize(0),
	mInputChannelSignal(NULL),
	mOutputChannelSignal(NULL)
{
	TTUInt16 initialMaxNumChannels = arguments;

	TTObjectInstantiate(kTTSym_audiosignal, &mInputChannelSignal, 1);
	TTObjectInstantiate(kTTSym_audiosignal, &mOutputChannelSignal, 1);

	addAttributeWithSetter(Size,	kTypeUInt16);
	addAttributeWithSetter(Class,	kTypeSymbol);
	addUpdates(MaxNumChannels);

	addMessageWithArguments(set);

	setAttributeValue(kTTSym_maxNumChannels, initialMaxNumChannels);
	setAttributeValue("class", "gain");
	setProcessMethod(processAudio);
}


TTAudioObjectArray::~TTAudioObjectArray()
{
	for (TTAudioObjectPtr& instance : mInstances)	// Jamoma057: the instances were never freed
		TTObjectRelease(&instance);
	TTObjectRelease(&mInputChannelSignal);
	TTObjectRelease(&mOutputChannelSignal);
}


TTErr TTAudioObjectArray::updateMaxNumChannels(const TTValue& oldMaxNumChannels, TTValue&)
{
	return setAttributeValue("size", maxNumChannels);
}


TTErr TTAudioObjectArray::setSize(const TTValueRef newSize)
{
	// TODO: lock so that audio is not processed when we are resizing!

	// Jamoma057: the existing instances stay; only those past the new size are freed, and new ones get the
	// settings sent to all instances. The graph grows the array while processing (adaptMaxNumChannels), and
	// replacing every instance lost what "set" had given them (user test 7: jcom.array≈ help silent).
	TTUInt16	oldSize = (TTUInt16)mInstances.size();

	ProcessPause	pause(*this);
	mSize = TTUInt16(TTClip<TTFloat64>(TTFloat64(newSize), 0.0, 65535.0));	// Jamoma057: -1 became 65535 instances

	// 1. free the instances past the new size
	for (TTUInt16 i = mSize; i < oldSize; i++)
		TTObjectRelease(&mInstances[i]);

	// 2. resize the vector of pointers; new places are NULL
	mInstances.resize(mSize, (TTAudioObjectPtr)NULL);

	// 3. create the new instances (if the class has been defined) with the settings for all instances
	if (mClass) {
		for (TTUInt16 i = oldSize; i < mSize; i++) {
			TTObjectInstantiate(mClass, &mInstances[i], kTTVal1);
			if (mInstances[i]) {
				for (const TTValue& setting : mAllSettings) {
					TTSymbol	name;
					TTValue		value;
					setting.get(0, name);
					value.copyFrom(setting, 1);
					mInstances[i]->setAttributeValue(name, value);
				}
			}
		}
	}

	return kTTErrNone;
}


TTErr TTAudioObjectArray::setClass(const TTValueRef newClass)
{
	ProcessPause	pause(*this);		// Jamoma057: the old instances are freed
	TTSymbol	theClassName = newClass;
	int			err = 0;

	// TODO: find out if the specified class name is a legitimate class before proceeding

	for (int i=0; i<mSize; i++)
		err |= TTObjectInstantiate(newClass, &mInstances[i], 1);

	if (!err) {
		if (mClass != theClassName)
			mAllSettings.clear();	// Jamoma057: settings of the old class do not apply to the new one
		mClass = theClassName;
	}
	return (TTErr)err;
}


TTErr TTAudioObjectArray::set(TTValue& arguments, TTValue&)
{
	// There may be two or more arguments
	// if the first argument is a number, it specifies which instance in the array to address
	// if the first argument is a symbol, then the attribute will be set for all instances
	// the first or second arg (the first which is a symbol) is the name of the attribute
	// the args past that are the value

	TTInt32		target = -1; // -1 means all voices
	TTSymbol	attrName(kTTSymEmpty);
	TTValue		attrValue;
	int			err = kTTErrNone;

	if (ttDataTypeInfo[arguments.getType(0)]->isNumerical)
		target = arguments;

	if (target >= 0) {
		if (target < mSize){
		if (arguments.getSize() < 3)
			return kTTErrWrongNumValues;
		else
			arguments.get(1, attrName);

		if (!attrName)
			return kTTErrInvalidAttribute;

		attrValue.copyFrom(arguments, 2);

		err = mInstances[target]->setAttributeValue(attrName, attrValue);
		}

	} 
	else {
		if (arguments.getSize() < 2)
			return kTTErrWrongNumValues;
		else
			arguments.get(0, attrName);

		if (!attrName)
			return kTTErrInvalidAttribute;

		attrValue.copyFrom(arguments, 1);

		for (int i=0; i<mSize; i++)
			err |= mInstances[i]->setAttributeValue(attrName, attrValue);

		// Jamoma057: remember it (last value per attribute) for instances made when the array grows
		TTValue setting(attrValue);
		setting.prepend(TTValue(attrName));					// [name, value...]: append() would keep only the first value
		for (std::vector<TTValue>::iterator it = mAllSettings.begin(); it != mAllSettings.end(); ++it) {
			TTSymbol name;
			it->get(0, name);
			if (name == attrName) {
				mAllSettings.erase(it);
				break;
			}
		}
		mAllSettings.push_back(setting);

	}

	arguments.clear();
	return (TTErr)err;
}


TTErr TTAudioObjectArray::processAudio(TTAudioSignalArrayPtr inputs, TTAudioSignalArrayPtr outputs)
{
	TTAudioSignal&	in = inputs->getSignal(0);
	TTAudioSignal&	out = outputs->getSignal(0);
	TTUInt16		channelCount = TTAudioSignal::getMinChannelCount(in, out);
	TTUInt16		vs = in.getVectorSizeAsInt();

	for (TTUInt16 channel=0; channel<channelCount; channel++) {
		// Jamoma057: only channels with an instance; the others are silent (the vector was read past its end)
		if (channel >= mInstances.size() || !mInstances[channel]) {
			memset(out.mSampleVectors[channel], 0, sizeof(TTSampleValue) * vs);
			continue;
		}
		mInputChannelSignal->setVector(0, vs, in.mSampleVectors[channel]);
		mOutputChannelSignal->setVector(0, vs, out.mSampleVectors[channel]);
		mInstances[channel]->process(mInputChannelSignal, mOutputChannelSignal);
	}
	return kTTErrNone;
}



