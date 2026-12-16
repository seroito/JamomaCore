/* 
 * Jamoma Asynchronous Object Graph Layer
 * Creates a wrapper for TTObjects that can be used to build a control graph for asynchronous message passing.
 * Copyright © 2010, Timothy Place
 * 
 * License: This code is licensed under the terms of the "New BSD License"
 * http://creativecommons.org/licenses/BSD/
 */

#ifndef __TTGRAPH_INLET_H__
#define __TTGRAPH_INLET_H__

#include "TTGraph.h"
//#include "TTGraphObject.h"
#include "TTGraphSource.h"
#include "TTGraphDescription.h"

/******************************************************************************************/

/**	This object represents a single 'inlet' to a TTGraphObject.
	TTGraphObject maintains a vector of these inlets.
*/
class TTGRAPH_EXPORT TTGraphInlet {

protected:

	TTGraphSourceList		mSourceObjects;		///< A list of object pointers from which we pull our source samples using the ::getAudioOutput() method.
	
public:

	/** Object constructor.
	 */
	TTGraphInlet()
	{
		;
	}

	/** Object destructor.
	 */
	~TTGraphInlet()
	{
		;
	}
	
		
	TTGraphInlet(const TTGraphInlet& original)
	{
		mSourceObjects	= original.mSourceObjects;
		ownSources();
	}
	
	// The copy assignment constructor doesn't appear to be involved, at least with resizes, on the Mac...
	TTGraphInlet& operator=(const TTGraphInlet& source)
	{
		mSourceObjects	= source.mSourceObjects;
		ownSources();
		return *this;
	}
	
	
	/** Jamoma057: copied sources still named the inlet they were copied from, which is freed when the inlets move. */
	void ownSources()
	{
		for (TTGraphSourceIter source = mSourceObjects.begin(); source != mSourceObjects.end(); source++)
			source->setOwner(this);
	}
	
	
	// Graph Methods
	
	// reset
	void reset()
	{
		mSourceObjects.clear();
	}
		
	
	TTErr connect(TTGraphObjectPtr anObject, TTUInt16 fromOutletNumber)
	{
		// make sure the connection doesn't already exist
		for (TTGraphSourceIter source = mSourceObjects.begin(); source != mSourceObjects.end(); source++) {
			if (source->match(anObject, fromOutletNumber))
				return kTTErrNone;
		}
		
		// create the connection
		mSourceObjects.emplace_back();
		mSourceObjects.back().setOwner(this);
		mSourceObjects.back().connect(anObject, fromOutletNumber);
		return kTTErrNone;
	}
	
	
	TTErr drop(TTGraphObjectPtr anObject, TTUInt16 fromOutletNumber)
	{
		for (TTGraphSourceIter source = mSourceObjects.begin(); source != mSourceObjects.end(); source++) {
			if (source->match(anObject, fromOutletNumber)) {
				drop(*source);
				break;
			}
		}
		return kTTErrNone;
	}
	
	
	void drop(TTGraphSource& aSource)
	{
		// Jamoma057: exactly this one, not the first that looks the same
		for (TTGraphSourceIter source = mSourceObjects.begin(); source != mSourceObjects.end(); source++) {
			if (&*source == &aSource) {
				mSourceObjects.erase(source);
				break;
			}
		}
	}
		
	
	void prepareDescriptions()
	{
		for (TTGraphSourceIter source = mSourceObjects.begin(); source != mSourceObjects.end(); source++)
			source->prepareDescription();
	}
	
	void getDescriptions(TTGraphDescriptionVector& descs);
	
};

typedef TTGraphInlet*					TTGraphInletPtr;
typedef std::vector<TTGraphInlet>		TTGraphInletVector;
typedef TTGraphInletVector::iterator	TTGraphInletIter;


#endif // __TTGRAPH_INLET_H__
