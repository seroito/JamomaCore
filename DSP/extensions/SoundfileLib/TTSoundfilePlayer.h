/* 
 * Jamoma DSP Soundfile Player
 * Copyright © 2010, Tim Place
 * 
 * License: This code is licensed under the terms of the "New BSD License"
 * http://creativecommons.org/licenses/BSD/
 */

#ifndef __TT_SOUNDFILEPLAYER_H__
#define __TT_SOUNDFILEPLAYER_H__

#include "TTDSP.h"

#ifdef uint
#undef uint
#endif
// Jamoma057: the header of the libsndfile the build links (vcpkg's DLL on Windows, the system's on Linux), not
// the 2009 copy in libsndfile/ (it must match the library's ABI). On Windows with the wchar_t open function.
#ifdef TT_PLATFORM_WIN
#include <windows.h>
#define ENABLE_SNDFILE_WINDOWS_PROTOTYPES 1
#endif
#include <sndfile.h>

/** Jamoma057: open a sound file by a UTF-8 path (Max's symbols are UTF-8). On Windows sf_open() reads the path
	in the ANSI code page, so names with characters outside it failed; convert to UTF-16 for sf_wchar_open(). */
static inline SNDFILE* jamoma057_sf_open(const char* utf8Path, int mode, SF_INFO* info)
{
#ifdef TT_PLATFORM_WIN
	int n = MultiByteToWideChar(CP_UTF8, 0, utf8Path, -1, NULL, 0);
	if (n > 0) {
		wchar_t* wide = new wchar_t[n];
		SNDFILE* f = NULL;
		if (MultiByteToWideChar(CP_UTF8, 0, utf8Path, -1, wide, n) > 0)
			f = sf_wchar_open(wide, mode, info);
		delete[] wide;
		if (f)
			return f;
	}
#endif
	return sf_open(utf8Path, mode, info);
}


/**	The simplest of lowpass filters: a single-pole, no-zero algorithm. */
class TTSoundfilePlayer : public TTAudioObject {
	TTCLASS_SETUP(TTSoundfilePlayer)

protected:

	TTSymbol			mFilePath;			///< full POSIX path to the file, including file name
	TTSymbol			mTitle, mAnnotation, mArtist, mDate;
	SNDFILE*			mSoundFile;			///< libsndfile handle for the actual file we open
	SF_INFO				mSoundFileInfo;		///< libsndfile metadata for the file we open
	sf_count_t			mSeekInFrames;
	TTBoolean			mPlay;				///< is actively playing back the file?
	TTBoolean			mLoop;				///< Loop flag
	TTFloat64			mSeek;			    ///< Cue time start
	TTFloat64			mDuration;			///< Length of the loaded soundfile - readonly
	TTBoolean			mContinue;			///< Pause/Resume flag
	TTUInt16			mNumChannels;		///< read-only: number of channels in the open file
	TTUInt16			mNumBufferFrames;	///< number of frames in the buffer to be read from the file at a time
	TTSampleVector		mBuffer;			///< buffer of mNumBufferFrames * mNumChannels;
	
	

	/**	Setter for the mode attribute.
	 	This also sets the audio processing method.  */
	TTErr setFilePath(const TTValue& value);
	TTErr setPlay(const TTValue& value);
	TTErr setSeek(const TTValue& value);
	TTErr pause();
	TTErr resume();
	
	// Block-based Audio Processing Methods
	TTErr processAudio(TTAudioSignalArrayPtr inputs, TTAudioSignalArrayPtr outputs);
};


#endif // __TT_SOUNDFILEPLAYER_H__
