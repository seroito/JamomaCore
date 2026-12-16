/** @file
 *
 * @ingroup dspLibrary
 *
 * @brief Audio delay buffer object.
 * 
 * @authors Timothy Place
 *
 * @copyright Copyright © 2010, Timothy Place @n
 * This code is licensed under the terms of the "New BSD License" @n
 * http://creativecommons.org/licenses/BSD/
 */

#ifndef __TT_DELAYBUFFER_H__
#define __TT_DELAYBUFFER_H__

#include "TTDSP.h"
#include <new>	// Jamoma057: std::bad_alloc


/**	TTDelayBuffer is a container object that holds some audio in a chunk of memory,
	with accessors for using it as a circular delay line.	
*/


// class TTDSP_EXPORT TTDelayBuffer {
// This class is designed to be inlined, so there is nothing to export
class TTDelayBuffer {

public: // NW: Should these be protected?

	TTSampleVector		mBuffer;
	TTSampleValuePtr	mWritePointer;		///< "record" pointer for buffer
	TTSampleValuePtr	mReadPointer;		///< "playback" pointer
	TTSampleValuePtr	mEndPointer;		///< points to last sample in buffer (for speed)	
	
public:
	
	TTDelayBuffer() : 
	mWritePointer(NULL),
	mReadPointer(NULL),
	mEndPointer(NULL)
	{
		;
	}
	
	TTUInt32 size()
	{
		return mBuffer.size();
	}
	
	void resize(TTUInt32 newSize)
	{
		// Jamoma057: one sample more than the longest delay: a delay of N samples needs N+1 places, and all users go round
		// N+1 places (they wrap after tail()). Only N were allocated: one sample past the memory was read and written in
		// every round. At least 4 places, for the cubic interpolation at very short maximum delays. (TapTools' newer
		// delay.h reserves places beyond the longest delay in the same way; the newest Jamoma still has the fault.)
		mBuffer.resize(newSize < 3 ? 4 : size_t(newSize) + 1);
		mReadPointer = mWritePointer = &mBuffer[0];
		mEndPointer = &mBuffer[0] + (mBuffer.size() - 1);
	}
	
	void clear()
	{
		mBuffer.assign(mBuffer.size(), 0.0);
	}
	
	void setDelay(TTUInt32 delayInSamples)
	{
		if (mBuffer.empty())
			return;		// Jamoma057: no memory yet
		if (delayInSamples >= mBuffer.size())
			delayInSamples = mBuffer.size() - 1;	// Jamoma057: a longer delay pointed outside the memory
		mReadPointer = mWritePointer - delayInSamples;
		if (mReadPointer < (&mBuffer[0]))
			mReadPointer = mEndPointer + (mReadPointer - (&mBuffer[0])) + 1;
		else if (mReadPointer > mEndPointer)
			mReadPointer = (&mBuffer[0]) + (mReadPointer - mEndPointer);
	}
	
	TTSampleValuePtr head()
	{
		return &mBuffer[0];
	}
	
	TTSampleValuePtr tail()
	{
		return mEndPointer;
	}
	
	// check pointers (both directions) to ensure they are in-bounds
	TTSampleValuePtr wrapPointer(TTSampleValuePtr ptr)
	{
		if (ptr > tail())
			ptr = head() + (ptr - tail()) - 1;
		else if (ptr < head())
			ptr = tail() + (ptr - head()) + 1;
		return ptr;
	}
	
	// check pointers (only at the end) to ensure they are in-bounds
	TTSampleValuePtr wrapPointerForward(TTSampleValuePtr ptr)
	{
		if (ptr > tail())
			ptr = head() + (ptr - tail()) - 1;
		return ptr;
	}
	
	void wrap()
	{
		mReadPointer = wrapPointer(mReadPointer);
		mWritePointer = wrapPointer(mWritePointer);
	}
	
	void wrapForward()
	{
		mReadPointer = wrapPointerForward(mReadPointer);
		mWritePointer = wrapPointerForward(mWritePointer);
	}
	
};
typedef TTDelayBuffer*					TTDelayBufferPtr;
typedef std::vector<TTDelayBuffer>		TTDelayBufferVector;
typedef TTDelayBufferVector::iterator	TTDelayBufferIter;


#endif // __TT_DELAYBUFFER_H__
