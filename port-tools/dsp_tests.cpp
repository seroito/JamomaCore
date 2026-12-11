// Jamoma057: unit tests for DSP classes, written for problems found in the user's Max tests (lessons into
// checks). Kept in port-tools, not in the libraries. Run by unit_tests.cpp ("audiograph --ported"), ctest group
// "ported", with the Foundation tests of foundation_tests.cpp.
#include "TTDSP.h"
#include <cmath>
#include <cstdio>
#include <cstring>
#include <string>

namespace {

TTAudioSignalPtr newSignal(TTUInt16 channels, TTUInt16 vs)
{
	TTAudioSignalPtr s = NULL;
	TTObjectInstantiate(kTTSym_audiosignal, (TTObjectPtr*)&s, channels);
	s->setAttributeValue(TT("numChannels"), channels);
	s->setAttributeValue(TT("vectorSize"), vs);
	s->sendMessage(TT("alloc"));
	return s;
}

// Test 7 (user, 2026-12-11): jcom.ramp~ did not ramp. TTRamp's "vector" mode (the default) wrote only the
// first sample of each vector; the other samples kept 0.
void rampTests(int& errors, int& count)
{
	TTTestLog("TTRamp (jcom.ramp~)");
	TTAudioObjectPtr ramp = NULL;
	if (TTObjectInstantiate(TT("ramp"), (TTObjectPtr*)&ramp, TTValue(1)) || !ramp) {
		TTTestAssertion("ramp class exists", false, count, errors);
		return;
	}
	const TTUInt16 vs = 64;
	TTAudioSignalPtr out = newSignal(1, vs);
	ramp->setAttributeValue(TT("sampleRate"), 44100);
	const char* modes[] = {"vector", "sample"};
	for (const char* mode : modes) {
		ramp->setAttributeValue(TT("mode"), TT(mode));
		ramp->setAttributeValue(TT("startValue"), 0.0);
		ramp->setAttributeValue(TT("destinationValue"), 1.0);
		ramp->setAttributeValue(TT("rampTime"), 100.0);	// 4410 samples, about 69 vectors
		bool whole = true, rising = true;
		double last = -1.0;
		for (int v = 0; v < 20; v++) {
			ramp->process(*out);
			TTSampleValue* s = out->mSampleVectors[0];
			if (!strcmp(mode, "vector")) {
				for (int i = 1; i < vs; i++)
					whole = whole && s[i] == s[0];
			}
			rising = rising && s[vs - 1] > last;
			last = s[vs - 1];
		}
		TTTestLog("%s mode: last sample after 20 vectors %.4f", mode, last);
		std::string what = std::string(mode) + " mode: every sample of a vector carries the ramp";
		TTTestAssertion(what.c_str(), whole && rising && last > 0.25 && last < 0.35, count, errors);
		for (int v = 0; v < 60; v++)
			ramp->process(*out);
		what = std::string(mode) + " mode: the ramp ends at its destination";
		TTTestAssertion(what.c_str(), out->mSampleVectors[0][0] == 1.0 && out->mSampleVectors[0][vs - 1] == 1.0,
						count, errors);
	}
	TTObjectRelease((TTObjectPtr*)&out);
	TTObjectRelease((TTObjectPtr*)&ramp);
}

int finish(const char* name, void (*tests)(int&, int&))
{
	int errors = 0, count = 0;
	TTValue info;
	tests(errors, count);
	TTTestFinish(count, errors, info);
	printf("=== ported.%s: %s\n", name, errors ? "FAILED" : "passed");
	return errors ? 1 : 0;
}

}	// namespace

int portedDspTests()
{
	return finish("ramp", rampTests);
}
