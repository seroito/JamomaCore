/** @file
 *
 * @ingroup dspSpatLib
 *
 * @brief Every source goes to every loudspeaker with a gain set by hand.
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


#ifndef __SPATMATRIX_H__
#define __SPATMATRIX_H__

#include "SpatRenderer.h"
#include <map>
#include <utility>


/**	Every source goes to every loudspeaker with a gain set by hand. All gains start at 0. Positions are not used. */
class SpatMatrix : public SpatRenderer {
	TTCLASS_SETUP(SpatMatrix)

protected:
	std::map<std::pair<TTUInt16, TTUInt16>, TTFloat64>	mGains;		///< {source, loudspeaker}: amplitude
	TTFloat64			mDummyTest;
	TTFloat64			mDummyTest2;

	/**	Set gains as amplitudes: source, loudspeaker (both from 0), gain; any number of such groups. */
	TTErr setLinearGain(const TTValue& value, TTValue&);

	/**	Set all gains to 0. */
	TTErr clear();

	virtual void calculateGains(Gains& gains);

	/**	Unit Tests	*/
	virtual TTErr test(TTValue& returnedTestInfo);
};


#endif // __SPATMATRIX_H__
