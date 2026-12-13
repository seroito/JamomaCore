/** @file
 *
 * @ingroup dspSpatLib
 *
 * @brief Each source plays from the nearest loudspeaker.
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


#ifndef __SPATSNAP_H__
#define __SPATSNAP_H__

#include "SpatRenderer.h"


/**	Each source plays from the loudspeaker nearest to it, and only from that one. Of two that are equally near it is the
	one with the lower number. */
class SpatSnap : public SpatRenderer {
	TTCLASS_SETUP(SpatSnap)

protected:

	virtual void calculateGains(Gains& gains);

	/**	Unit Tests	*/
	virtual TTErr test(TTValue& returnedTestInfo);
};


#endif // __SPATSNAP_H__
