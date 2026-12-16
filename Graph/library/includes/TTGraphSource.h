/* 
 * Jamoma Asynchronous Object Graph Layer
 * Creates a wrapper for TTObjects that can be used to build a control graph for asynchronous message passing.
 * Copyright © 2010, Timothy Place
 * 
 * License: This code is licensed under the terms of the "New BSD License"
 * http://creativecommons.org/licenses/BSD/
 */

#ifndef __TTGRAPH_SOURCE_H__
#define __TTGRAPH_SOURCE_H__

#include <list>
#include "TTGraph.h"
//#include "TTGraphObject.h"

class TTGraphInlet;
typedef TTGraphInlet*					TTGraphInletPtr;
class TTGraphDescription;

/******************************************************************************************/

// NOTE: we don't need to keep a buffer of our own, be we just mirror the buffer of mSourceObject

class TTGRAPH_EXPORT TTGraphSource {
	friend void TTGraphSourceObserverCallback(TTGraphSource* self, TTValue& arg);
	
protected:

	TTGraphObjectPtr	mSourceObject;		///< the object from which we pull samples
	TTUInt16			mOutletNumber;		///< zero-based
	TTObjectPtr			mCallbackHandler;
	TTGraphInletPtr		mOwner;				///< the owning inlet
	
public:

	TTGraphSource();	
	~TTGraphSource();			

	/** Internal method shared/called by constructors. */
	void create();
	
	TTBoolean match(TTGraphObjectPtr anObject, TTUInt16 anOutletNumber)
	{
		if (anObject == mSourceObject && anOutletNumber == mOutletNumber)
			return YES;
		else
			return NO;
	}
	
	void setOwner(TTGraphInletPtr theOwningInlet)
	{
		mOwner = theOwningInlet;
	}
	
	// Copying Functions -- critical when inlets are copied 
	
	TTGraphSource(const TTGraphSource& original) :
		mSourceObject(NULL),
		mOutletNumber(0),
		mCallbackHandler(NULL),
		mOwner(NULL)
	{
		create();
		mOwner = original.mOwner;
		
		// NOTE: See notes below in TTGraphInlet copy constructor...
		// NOTE: When vector of sources is resized, it is possible for an object to be created and immediately copied -- prior to a 'connect' method call
		// NOTE: Are we ever called after connecting?  If so, then we need to set up the connection...
		
		if (original.mSourceObject)
			connect(original.mSourceObject, original.mOutletNumber);
	}
	
	// This one is called, for example, on the Mac when dropping a source and the vector has to be re-arranged.	
	TTGraphSource& operator=(const TTGraphSource& original)
	{
		// Jamoma057: the callback is registered at the source object with the address of this object. The old one stayed registered
		// (or was shared with the original), so deleting that source later removed another cord or used freed memory.
		// One callback for the whole life of this object, as in the newest Jamoma, which still leaves it at the old source.
		if (this != &original) {
			disconnect();
			mOwner = original.mOwner;
			if (original.mSourceObject && ((TTObjectPtr)original.mSourceObject)->valid)
				connect(original.mSourceObject, original.mOutletNumber);
		}
		return *this;
	}
	
	/** Compare two sources for equality. */
	inline friend bool operator == (const TTGraphSource& source1, const TTGraphSource& source2)
	{
		if (source1.mSourceObject == source2.mSourceObject && source1.mOutletNumber == source2.mOutletNumber)
			return true;
		else
			return false;
	}
	
	
	// Info Methods
	
	void prepareDescription();
	void getDescription(TTGraphDescription& desc);
	
	// Graph Methods
	
	void connect(TTGraphObjectPtr anObject, TTUInt16 fromOutletNumber);

	/** Jamoma057: end the link and its registration at the source object. */
	void disconnect();
			
};

typedef TTGraphSource*					TTGraphSourcePtr;
typedef std::list<TTGraphSource>		TTGraphSourceList;
typedef TTGraphSourceList::iterator	TTGraphSourceIter;


#endif // __TTGRAPH_SOURCE_H__
