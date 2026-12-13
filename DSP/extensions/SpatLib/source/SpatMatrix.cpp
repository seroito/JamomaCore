/** @file
 *
 * @ingroup dspSpatLib
 *
 * @brief Super simple matrix-based spatialization object for Jamoma DSP.
 *
 * @details This unit simply provide a matrix where you directly manipulate
 * the coefficients.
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


TT_AUDIO_CONSTRUCTOR,
	mMatrixObject(NULL),
	mDummyTest2(0.0)	// Jamoma057: was not initialized
{
	// Instantiate an audio matrix
	TTObjectInstantiate(TT("audiomatrix"), &mMatrixObject, kTTValNONE);
	// Jamoma057: no class "audiomatrix" exists in Jamoma 0.5.7 (this function was work in progress), so
	// mMatrixObject stays NULL; processAudio outputs silence instead of crashing.
	if (!mMatrixObject)
		TTLogError("%s: class audiomatrix not found, output is silent\n", thisTTClassName);
	
	addAttribute(DummyTest, kTypeFloat64);
	addAttribute(DummyTest2, kTypeFloat64);
	setAttributeValue(TT("dummyTest"), 2.22);
	setProcessMethod(processAudio);
}


SpatMatrix::~SpatMatrix()
{
	TTObjectRelease(&mMatrixObject);
}


TTErr SpatMatrix::processAudio(TTAudioSignalArrayPtr inputs, TTAudioSignalArrayPtr outputs)
{
	if (!mMatrixObject) {			// Jamoma057: see the constructor
		outputs->clearAll();
		return kTTErrGeneric;
	}
	return mMatrixObject->process(inputs, outputs);
}

