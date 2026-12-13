/** @file
 *
 * @ingroup dspSpatLib
 *
 * @brief Host a SpatLib object
 *
 * @details
 *
 * @authors Trond Lossius, Nils Peters, Timothy Place
 *
 * @copyright Copyright © 2011 by Trond Lossius, Nils Peters, and Timothy Place @n
 * This code is licensed under the terms of the "New BSD License" @n
 * http://creativecommons.org/licenses/BSD/
 */


#ifndef __TT_SPAT_H__
#define __TT_SPAT_H__

#include "TTDSP.h"
#include <atomic>
#include <map>
#include <utility>

/** Generalized SpatLib rendering unit wrapper.
 */
class TTSpat : TTAudioObject {
	TTCLASS_SETUP(TTSpat)

protected:

	TTAudioObjectPtr	mSpatFunctionObject;
	TTSymbol			mSpatFunction;	
	TTUInt16			mSourceCount;			///< The number of sources
	TTUInt16			mDestinationCount;		///< The number of destinations
	TTValue				mSourcePositions;		///< Position of the sources
	TTValue				mDestinationPositions;	///< Position of the destinations
	std::map<std::pair<TTUInt16, TTUInt16>, TTFloat64>	mGains;	///< Jamoma057: {source, destination}: amplitude, for spat.matrix
	std::atomic<bool>	mBusy;					///< Jamoma057: the method is processing or being exchanged

	/**	Jamoma057: keep one gain and hand it to spat.matrix if it is the current method. */
	TTErr keepGain(const TTValue& aGain, TTFloat64 (*toLinear)(TTFloat64));
		
	/**	Set what spatialisation function to use.
	 @param aSpatFunction			The SpatLib renderer to use.
	 @return						#TTErr error code if the method fails to execute, else #kTTErrNone.
	 */
	TTErr setSpatFunction(const TTValue& aSpatFunction);
	
	
	/**	Get source positions.
	 @param	aPosition				Array of source positions.
	 @return						#TTErr error code if the method fails to execute, else #kTTErrNone.
	 */
	TTErr getSourcePositions(TTValue& aPosition);
	
	
	/**	Set source positions. 
	 @param aPosition				Array of source positions.
	 @return						#TTErr error code if the method fails to execute, else #kTTErrNone.
	 */
	TTErr setSourcePositions(const TTValue& aPosition);
	
	
	/**	Get destination positions.
	 @param aPosition				Array of destination positions.
	 @return						#TTErr error code if the method fails to execute, else #kTTErrNone.
	 */
	TTErr getDestinationPositions(TTValue& aPosition);
	
	
	/**	Set destination positions.
	 @param aPosition				Array of destination positions.
	 @return						#TTErr error code if the method fails to execute, else #kTTErrNone.
	 */
	TTErr setDestinationPositions(const TTValue& aPosition);
	
	
	/**	Set the number of sources.
	 @param mode					The number of sources to spatialise.
	 @return						#TTErr error code if the method fails to execute, else #kTTErrNone.
	 */
	TTErr setSourceCount(const TTValue& mode);
	
	
	/**	Set number of destinations
	 @param mode					The number of destinations that sound will be rendered to.
	 @return						#TTErr error code if the method fails to execute, else #kTTErrNone.
	 */
	TTErr setDestinationCount(const TTValue& mode);
		

	/**	Return a list of all the available spatialisation methods.
	 @param
	 @param listOfSpatFunctionsToReturn An array of available spatialisation rendering units.
	 @return						#TTErr error code if the method fails to execute, else #kTTErrNone.
	 */
	TTErr getSpatFunctions(const TTValue&, TTValue& listOfSpatFunctionsToReturn);
	
	
	/**	Return a list of all the available parameters that are specific to the current spatialisation method.
	 @param
	 @param listOfParameterNamesToReturn An array of available spatialisation rendering units.
	 @return						#TTErr error code if the method fails to execute, else #kTTErrNone.
	 */
	TTErr getFunctionParameters(const TTValue&, TTValue& listOfParameterNamesToReturn);
	
	
	/** Get the current value of a parameter (attribute) used by the current spatialisation method.
	 @param aParameterNameIn		The name of the parameter that we want to query the value of.
	 @param
	 @return						#TTErr error code if the method fails to execute, else #kTTErrNone.
	 */
	TTErr getFunctionParameter(const TTValue& aParameterNameIn, TTValue& aValueOut);
	
	
	/** Set the value of a parameter (attribute) used by the current spatialisation method.
	 @param aParameterNameIn		The name of the parameter that we want to set and the value thatvwe want to set it to.
	 @param
	 @return						#TTErr error code if the method fails to execute, else #kTTErrNone.
	 */
	TTErr setFunctionParameter(const TTValue& aParameterNameAndValue, TTValue&);
	
	
	/**	Jamoma057: set one gain of spat.matrix in decibels, as an amplitude or as a MIDI value, with the names and the
	 counting of jcom.matrixmixer≈. The gains are kept when another method is chosen.
	 @param aGain					Source and destination (both from 0), gain.
	 @return						#TTErr error code if the method fails to execute, else #kTTErrNone.
	 */
	TTErr setGain(const TTValue& aGain, TTValue&);
	TTErr setLinearGain(const TTValue& aGain, TTValue&);
	TTErr setMidiGain(const TTValue& aGain, TTValue&);


	/**	Jamoma057: set all gains of spat.matrix to 0. */
	TTErr clear();


	/**	@brief A standard audio processing method as used by Jamoma DSP objects.
	 @details This mthod performs the actual spatialisation rendering.
	 @param inputs					A multichannel vector of audio signals for all sources that are to be spatially rendered.
	 @param outputs					A multichannel vector of audio signals for each of the destinations that we are rendering to.
	 @return						#TTErr error code if the method fails to execute, else #kTTErrNone.
	 */
	TTErr process(TTAudioSignalArrayPtr inputs, TTAudioSignalArrayPtr outputs);

};


#endif // __TT_SPAT_H__
