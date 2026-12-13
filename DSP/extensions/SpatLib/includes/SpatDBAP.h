/** @file
 *
 * @ingroup dspSpatLib
 *
 * @brief Distance-based amplitude panning.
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


#ifndef __SPATDBAP_H__
#define __SPATDBAP_H__

#include "SpatRenderer.h"


/**	Distance-based amplitude panning (DBAP): the nearer a loudspeaker is to the source, the louder it plays the source. The
	power of all loudspeakers together stays the same. */
class SpatDBAP : public SpatRenderer {
	TTCLASS_SETUP(SpatDBAP)

protected:
	TTFloat64	mRolloff;			///< dB that the level drops when the distance doubles
	TTValue		mSourceWidths;		///< one for each source: 0 = a point, larger = spread over more loudspeakers

	TTErr setRolloff(const TTValue& value);
	TTErr getSourceWidths(TTValue& value);
	TTErr setSourceWidths(const TTValue& value);

	virtual void calculateGains(Gains& gains);

	/**	Unit Tests	*/
	virtual TTErr test(TTValue& returnedTestInfo);
};


#endif // __SPATDBAP_H__
