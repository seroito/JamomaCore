/* 
 * Midi Input Object
 * Copyright © 2011, Timothy Place
 * 
 * License: This code is licensed under the terms of the "New BSD License"
 * http://creativecommons.org/licenses/BSD/
 */

#include "TTGraphObject.h"
#include "TTMidiInput.h"
#ifdef TT_PLATFORM_WIN
#include <algorithm>
#endif

#define thisTTClass			TTMidiInput
#define thisTTClassName		"midi.in"
#define thisTTClassTags		"midi, input"


static const int kMidiBufferSize = 100;	// This is arbitrary, is there a more rational value for this?


TT_OBJECT_CONSTRUCTOR,
	mStream(NULL),
	mPollingThread(NULL),
	mRunning(YES),
	mOwner(NULL)
{
	PmError err = Pm_Initialize();

	if (err) {
		logError("err %ld from Pm_Initialize()", (long)err);	// Jamoma057: PmError is an int
	}
	
	addAttribute(Owner,				kTypePointer);
	addAttributeWithSetter(Device,	kTypeSymbol);
	
	addMessageWithArguments(getAvailableDeviceNames);
	
	setAttributeValue(TT("device"), TT("default"));
}


TTMidiInput::~TTMidiInput()
{
	// TODO: we are supposed to call Pm_Terminate() when we are done using the library
	// but we don't currently have a "shutdown" method for classes when the system is torn down
	mRunning = NO;
	if (mPollingThread)
		mPollingThread->wait();
	delete mPollingThread;
}


TTErr TTMidiInput::getAvailableDeviceNames(const TTValue&, TTValue& returnedDeviceNames)
{
	const PmDeviceInfo*	deviceInfo = NULL;
    int					deviceCount = Pm_CountDevices();
	
	returnedDeviceNames.clear();
	
    if (deviceCount < 0) {
        logError("Pa_CountDevices() returned 0x%x\n", deviceCount);
        return kTTErrGeneric;
    }
	
    for (int i=0; i<deviceCount; i++) {
        deviceInfo = Pm_GetDeviceInfo(i);
		if (deviceInfo && deviceInfo->input)	// Jamoma057: PortMidi 2.x gives NULL for a removed device
			returnedDeviceNames.append(TT(deviceInfo->name));
    }
	return kTTErrNone;
}



void* TTMidiPoll(TTMidiInput* self)
{
	PmEvent	buffer[64];
	int		result;
	
	while (self->mRunning) {
		// Jamoma057: Pm_Poll returns TRUE, FALSE or a negative error (pmBadPtr for a stream that did not open);
		// 0.5.7 took an error for "data waiting" and logged a failed Pm_Read every millisecond.
		if (Pm_Poll(self->mStream) > 0) {
			result = Pm_Read(self->mStream, buffer, 64);
			if (result < 0) {
				// result is an error number
				TTLogError("TTMidiPoll result: %ld\n", (long)result);	// Jamoma057: result is an int
			}
			else {
				// result is the number of midi events
				for (int i=0; i<result; i++) {
					TTDictionaryPtr d = new TTDictionary;
					TTValue			v(d);
					
					// buffer[i].timestamp;
					// buffer[i].message;

					char statusByte = Pm_MessageStatus(buffer[i].message);
					char dataByte1 = Pm_MessageData1(buffer[i].message);
					char dataByte2 = Pm_MessageData2(buffer[i].message);
					
					// TODO: add some cooked Midi event types too (e.g. for notes or control)
					
					d->setSchema(TT("RawMidiEvent"));
					d->append(TT("status"), statusByte);
					d->append(TT("data1"), dataByte1);
					d->append(TT("data2"), dataByte2);
					
					//self->mCallbackObservers->iterateObjectsSendingMessage(kTTSym_audioEngineWillProcess, v);
					if (self->mOwner)
						self->mOwner->push(*d);
					
					// TODO: now need to free the dictionary!
				}
			}
		}

		self->mPollingThread->sleep(1);
	}
	return NULL;
}


TTErr TTMidiInput::setDevice(TTValue& newDeviceName)
{
	TTSymbol			newDevice = newDeviceName;
	const PmDeviceInfo*	deviceInfo;
    int					deviceCount;
	PmError				err = pmNoError;
	
	if (newDevice != mDevice) {
		if (newDevice == TT("default")) {
			mID = Pm_GetDefaultInputDeviceID();
			mDeviceInfo = Pm_GetDeviceInfo(mID);
		}
		else {
			int i;
			
			deviceCount = Pm_CountDevices();
			for (i=0; i<deviceCount; i++) {
				deviceInfo = Pm_GetDeviceInfo(i);
				if (deviceInfo && newDevice == TT(deviceInfo->name)) {	// Jamoma057: NULL for a removed device (2.x)
					mDeviceInfo = deviceInfo;
					mID = i;
					break;
				}
			}
			if (i == deviceCount)
				return kTTErrGeneric;
		}
		
		mDevice = newDevice;		
		mRunning = NO;
		if (mPollingThread)
			mPollingThread->wait();
		delete mPollingThread;
		
		if (mStream) {
			Pm_Close(mStream);
			mStream = NULL;
		}
		
		// Jamoma057: PortMidi 2.x indexes its device table with the id unchecked, so opening pmNoDevice (-1, the
		// "default" when there is no MIDI input) or any other invalid id crashed (CI, no MIDI system); 217 checked it.
		mDeviceInfo = Pm_GetDeviceInfo(mID);
		if (mID < 0 || mID >= Pm_CountDevices() || !mDeviceInfo || !mDeviceInfo->input) {
			logError("no MIDI input %s\n", mDevice.c_str());
			mDeviceInfo = NULL;
			mPollingThread = NULL;
			return kTTErrNone;
		}
		err = Pm_OpenInput(&mStream, mID, NULL, kMidiBufferSize, NULL, NULL);
		if (err) {
			// Jamoma057: say which device (0.5.7: "uh oh") and start no polling thread for a stream that is not open
			// (e.g. "default" on a computer without a MIDI input)
			logError("cannot open MIDI input %s (PortMidi error %ld)\n", mDevice.c_str(), (long)err);
			mPollingThread = NULL;
			mStream = NULL;
			return kTTErrNone;
		}
		
		mRunning = YES;
		mPollingThread = new TTThread(TTThreadCallbackType(TTMidiPoll), this);
	}
	return kTTErrNone;
}

