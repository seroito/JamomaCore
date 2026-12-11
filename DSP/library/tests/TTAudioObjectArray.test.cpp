/** @file
 *
 * @ingroup dspLibrary
 *
 * @brief Unit tests for the #TTAudioObjectArray class
 *
 * @details
 *
 * @authors Tim Place, Trond Lossius
 *
 * @copyright Copyright © 2008 by Timothy Place @n
 * This code is licensed under the terms of the "New BSD License" @n
 * http://creativecommons.org/licenses/BSD/
 */

#include "TTAudioObjectArray.h"


TTErr TTAudioObjectArray::test(TTValue& returnedTestInfo)
{
	int					errorCount = 0;
	int					testAssertionCount = 0;

	// setSize made the vector sizeof(TTPtr) (8) long instead of mSize: setClass and processAudio then
	// indexed past its end for more than 8 channels (the test runner's "array" has 255) and fewer than 8
	// channels got 8 instances (Jamoma057, 2026-12-11).
	TTUInt16 sizes[] = {3, 12, 5};
	for (int s = 0; s < 3; s++) {
		setAttributeValue("size", sizes[s]);
		TTBoolean allThere = mInstances.size() == mSize;
		for (TTAudioObjectIter obj = mInstances.begin(); obj != mInstances.end(); ++obj)
			allThere = allThere && *obj != NULL;
		TTTestLog("size %i: %i instances", sizes[s], (int)mInstances.size());
		TTTestAssertion("one instance per channel after setting the size",
						mSize == sizes[s] && allThere,
						testAssertionCount,
						errorCount);
	}

	// Wrap up the test results to pass back to whoever called this test
	return TTTestFinish(testAssertionCount, errorCount, returnedTestInfo);
}

