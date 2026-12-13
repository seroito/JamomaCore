/** @file
 *
 * @ingroup dspSpatLib
 *
 * @brief Base of the spatialisation methods that mix every source into every loudspeaker with a gain.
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


#ifndef __SPATRENDERER_H__
#define __SPATRENDERER_H__

#include "TTDSP.h"
#include <atomic>
#include <vector>


/**	Keeps the counts and positions and does the mixing; a subclass only calculates the gains.
	The gains are calculated where the message arrives. The audio thread takes them over without ever waiting, and glides
	from the old to the new gains over one signal vector. */
class SpatRenderer : public TTAudioObject {
protected:
	struct Gains {
		TTUInt16				sources = 0;
		TTUInt16				destinations = 0;
		std::vector<TTFloat64>	values;				///< sources * destinations, source by source
		TTFloat64 get(TTUInt16 source, TTUInt16 destination) const
		{
			return (source < sources && destination < destinations) ? values[size_t(source) * destinations + destination] : 0.0;
		}
	};
	struct Position {
		TTFloat64	x, y, z;
	};

	TTUInt16			mSourceCount;
	TTUInt16			mDestinationCount;
	TTValue				mSourcePositions;			///< x, y, z for each source
	TTValue				mDestinationPositions;		///< x, y, z for each loudspeaker

	SpatRenderer(TTValue& arguments);
	virtual ~SpatRenderer();

	TTErr setSourceCount(const TTValue& value);
	TTErr setDestinationCount(const TTValue& value);
	TTErr getSourcePositions(TTValue& value);
	TTErr setSourcePositions(const TTValue& value);
	TTErr getDestinationPositions(TTValue& value);
	TTErr setDestinationPositions(const TTValue& value);

	/**	The positions, one for each source or loudspeaker; one that is not in the list is at 0, 0, 0. */
	static std::vector<Position> positions(const TTValue& list, TTUInt16 count);

	/**	Fill in the gains. They have the right size and are all 0. */
	virtual void calculateGains(Gains& gains) = 0;

	/**	Calculate the gains again and hand them to the audio thread. Call it at the end of a subclass's constructor and
		whenever something has changed. */
	void updateGains();

	TTErr processAudio(TTAudioSignalArrayPtr inputs, TTAudioSignalArrayPtr outputs);

private:
	Gains				mNow;						///< audio thread only
	Gains				mBefore;					///< audio thread only
	Gains				mNext;						///< guarded by mBusy
	bool				mHasNext;					///< guarded by mBusy
	std::atomic<bool>	mBusy;
};


#endif // __SPATRENDERER_H__
