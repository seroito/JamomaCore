// Jamoma057: runs the unit tests built into the Jamoma libraries (the old builds ran them from Ruby).
//   jamoma057_unit_tests foundation|audiograph [--create|--messages] CLASS...
//   jamoma057_unit_tests audiograph --extremes [CLASS...]   (port-tools/extreme_tests.cpp; not on Windows)
//   jamoma057_unit_tests --soundfile DIR   (SoundfileLib round trip, see soundfileRoundTrip)
//   jamoma057_unit_tests foundation|audiograph --ported   (port-tools/foundation_tests.cpp: tests ported from
//       Jamoma 1.0; with audiograph also port-tools/dsp_tests.cpp)
// Each CLASS is instantiated and sent the message "test"; with --create only instantiated (for classes the
// Max externals create by name: a missing one crashed Max at launch before the wrappers checked for it);
// with --messages also lists the message and attribute names (with type and first value), which the Max wrappers register as A_GIMME
// methods (port-tools/check_methods.py compares them with the methods Max calls itself). The assertions go to stderr (TTLogMessage),
// the class summary to stdout; port-tools/check_tests.cmake compares the failures with a known list.
#include "TTFoundationAPI.h"
#ifdef JAMOMA057_WITH_AUDIOGRAPH	// set by cmake/tests; port-tools/probe_linux.sh builds Foundation only
#include "TTAudioGraph.h"
#endif
#include <cstdio>
#include <cstring>
#include <cmath>
#include <string>
#include <vector>

int portedFoundationTests();	// port-tools/foundation_tests.cpp
#ifdef JAMOMA057_WITH_AUDIOGRAPH
int portedDspTests();			// port-tools/dsp_tests.cpp
#ifndef _WIN32
int extremeTests(int argc, char** argv);	// port-tools/extreme_tests.cpp
#endif
#endif

#ifdef JAMOMA057_WITH_AUDIOGRAPH
// --soundfile DIR: SoundfileLib round trip. soundfile.recorder writes a 2-channel 24-bit WAV (a ramp on channel
// 0, its negative on channel 1) to DIR under a UTF-8 name (u-umlaut and the approx sign: tests the path
// conversion on Windows), soundfile.player reads it back; the samples must match to 24-bit precision.
static int soundfileRoundTrip(const char* dir)
{
	const TTUInt16	vs = 64, vectors = 20, channels = 2;
	const double	total = vs * vectors;
	std::string		path = std::string(dir) + "/jamoma057-r\xC3\xBC" "ckweg-\xE2\x89\x88.wav";
	TTAudioSignalPtr in = NULL, out = NULL, playOut = NULL, playhead = NULL;
	TTAudioObjectPtr recorder = NULL, player = NULL;
	int failures = 0;
	// every object is released on every way out (AddressSanitizer's leak check runs this test)
	auto done = [&](int result) {
		for (TTAudioSignalPtr* s : {&in, &out, &playOut, &playhead})
			if (*s)
				TTObjectRelease((TTObjectPtr*)s);
		if (recorder)
			TTObjectRelease((TTObjectPtr*)&recorder);
		if (player)
			TTObjectRelease((TTObjectPtr*)&player);
		return result;
	};

	TTObjectInstantiate(kTTSym_audiosignal, (TTObjectPtr*)&in, channels);
	TTObjectInstantiate(kTTSym_audiosignal, (TTObjectPtr*)&out, channels);
	TTObjectInstantiate(kTTSym_audiosignal, (TTObjectPtr*)&playOut, channels);
	TTObjectInstantiate(kTTSym_audiosignal, (TTObjectPtr*)&playhead, 1);
	for (TTAudioSignalPtr s : {in, out, playOut, playhead}) {
		s->setAttributeValue(kTTSym_vectorSize, vs);
		s->sendMessage(TT("alloc"));
	}
	if (TTObjectInstantiate(TT("soundfile.recorder"), (TTObjectPtr*)&recorder, channels) || !recorder) {
		printf("=== soundfile.recorder: cannot instantiate\n");
		return done(1);
	}
	recorder->setAttributeValue(kTTSym_sampleRate, 44100);
	recorder->setAttributeValue(TT("format"), TT("WAV-24bit"));
	recorder->setAttributeValue(TT("filePath"), TT(path.c_str()));
	recorder->setAttributeValue(TT("record"), kTTBoolYes);
	for (TTUInt16 v = 0; v < vectors; v++) {
		for (TTUInt16 n = 0; n < vs; n++) {
			in->mSampleVectors[0][n] = (v * vs + n) / total;
			in->mSampleVectors[1][n] = -(v * vs + n) / total;
		}
		recorder->process(*in, *out);
	}
	recorder->setAttributeValue(TT("record"), kTTBoolNo);		// closes the file
	TTObjectRelease((TTObjectPtr*)&recorder);

	if (TTObjectInstantiate(TT("soundfile.player"), (TTObjectPtr*)&player, channels) || !player) {
		printf("=== soundfile.player: cannot instantiate\n");
		return done(1);
	}
	if (player->setAttributeValue(TT("filePath"), TT(path.c_str()))) {
		printf("=== soundfile.player: cannot open %s\n", path.c_str());
		return done(1);
	}
	player->setAttributeValue(TT("play"), kTTBoolYes);
	double worst = 0;
	for (TTUInt16 v = 0; v < vectors; v++) {
		player->process(*in, *in, *playOut, *playhead);
		for (TTUInt16 n = 0; n < vs; n++) {
			double expect = (v * vs + n) / total;
			double e0 = fabs(playOut->mSampleVectors[0][n] - expect), e1 = fabs(playOut->mSampleVectors[1][n] + expect);
			worst = e0 > worst ? e0 : worst;
			worst = e1 > worst ? e1 : worst;
		}
	}
	if (worst > 1.0 / (1 << 22))	// 24-bit quantisation: < 2^-23
		failures++;
	printf("=== soundfile round trip (%d channels, %d frames, worst error %g): %s\n", channels, (int)total, worst,
		failures ? "FAILED" : "passed");
	remove(path.c_str());		// (on Windows the UTF-8 name is not found by remove(); the file stays in DIR)
	return done(failures);
}
#endif

int main(int argc, char** argv) {
	if (argc < 3) {
		printf("usage: %s foundation|audiograph CLASS...\n", argv[0]);
		return 2;
	}
	TTFoundationInit(NULL);
#ifdef JAMOMA057_WITH_AUDIOGRAPH
	if (!strcmp(argv[1], "audiograph"))
		TTAudioGraphInit();	// also DSP and Graph
#endif

#ifdef JAMOMA057_WITH_AUDIOGRAPH
	if (!strcmp(argv[1], "--soundfile")) {
		TTAudioGraphInit();
		return soundfileRoundTrip(argv[2]);
	}
#endif
#if defined(JAMOMA057_WITH_AUDIOGRAPH) && !defined(_WIN32)
	if (!strcmp(argv[2], "--extremes"))
		return extremeTests(argc - 3, argv + 3);
#endif
	if (!strcmp(argv[2], "--ported")) {
		int failed = portedFoundationTests();
#ifdef JAMOMA057_WITH_AUDIOGRAPH
		if (!strcmp(argv[1], "audiograph"))
			failed += portedDspTests();
#endif
		printf("TEST CLASSES FAILED: %d\n=== RUNNER DONE\n", failed);
		return failed ? 1 : 0;
	}
	int failedClasses = 0;
	int first = 2;
	bool listMessages = argc > 2 && !strcmp(argv[2], "--messages");
	bool createOnly = listMessages || (argc > 2 && !strcmp(argv[2], "--create"));
	if (createOnly)
		first = 3;
	// --create all: every class there is, created and deleted; with AddressSanitizer this finds what a class does not free (2026-12-16: filter, trajectory)
	std::vector<std::string> every;
	std::vector<char*> everyArg;
	if (createOnly && argc == first + 1 && !strcmp(argv[first], "all")) {
		TTValue classes;
		TTGetRegisteredClassNames(classes);
		for (TTUInt32 k = 0; k < classes.getSize(); k++) {
			TTSymbol name;
			classes.get(k, name);
			if (name != TT("audio.object") && name != TT("graph.object"))		// need the wrapped class as argument
				every.push_back(name.c_str());
		}
		for (std::string& name : every)
			everyArg.push_back(&name[0]);
		argv = everyArg.data();
		argc = (int)everyArg.size();
		first = 0;
	}
	for (int i = first; i < argc; i++) {
		TTObjectPtr o = NULL;
		// --create: one channel, as the Max wrappers pass numChannels (limiter crashes without it)
		TTErr err = createOnly ? TTObjectInstantiate(TT(argv[i]), &o, TTValue(1))
		                       : TTObjectInstantiate(TT(argv[i]), &o, kTTValNONE);
		if (err || !o) {
			printf("=== %s: cannot instantiate (err %d)\n", argv[i], (int)err);
			failedClasses++;
			continue;
		}
		if (listMessages) {
			TTValue names;
			TTSymbol name;
			o->getMessageNames(names);
			for (TTUInt32 k = 0; k < names.getSize(); k++) {
				names.get(k, name);
				printf("message %s %s\n", argv[i], name.c_str());
			}
			o->getAttributeNames(names);
			for (TTUInt32 k = 0; k < names.getSize(); k++) {
				names.get(k, name);
				TTValue value;
				o->getAttributeValue(name, value);
				value.toString();
				TTString text;
				value.get(0, text);
				TTAttributePtr attribute = NULL;
				o->findAttribute(name, &attribute);
				const char* type = "int";
				if (attribute)
					switch (attribute->type) {
						case kTypeFloat32: case kTypeFloat64: type = "float"; break;
						case kTypeSymbol: case kTypeString: type = "symbol"; break;
						case kTypeBoolean: type = "boolean"; break;
						default: break;
					}
				printf("attribute %s %s (%s) = %s\n", argv[i], name.c_str(), type, text.c_str());
			}
		}
		if (createOnly) {
			printf("=== %s: created\n", argv[i]);
			TTObjectRelease(&o);
			continue;
		}
		TTValue none, info;
		err = o->sendMessage(TT("test"), none, info);
		// test(TTValue& returnedTestInfo) has one argument, so the report of TTTestFinish comes back in the first one
		if (none.getSize() == 1 && none.getType() == kTypePointer)
			delete TTDictionaryPtr(TTPtr(none));
		printf("=== %s: %s\n", argv[i], err ? "FAILED" : "passed");
		if (err)
			failedClasses++;
		TTObjectRelease(&o);
	}
	printf("TEST CLASSES FAILED: %d\n=== RUNNER DONE\n", failedClasses);
	return failedClasses ? 1 : 0;
}
