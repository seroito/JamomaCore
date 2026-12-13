// Jamoma057: unit tests for DSP classes, written for problems found in the user's Max tests (lessons into
// checks). Kept in port-tools, not in the libraries. Run by unit_tests.cpp ("audiograph --ported"), ctest group
// "ported", with the Foundation tests of foundation_tests.cpp.
#include "TTDSP.h"
#include "TTSampleMatrix.h"
#include <cmath>
#include <cstdio>
#include <cstring>
#include <string>
#include <vector>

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

// Test 10 (user, 2026-12-13): "stop" did nothing in jcom.ramp~; it must hold the value reached, and a new ramp
// must start from there.
void rampStopTests(int& errors, int& count)
{
	TTTestLog("TTRamp stop (jcom.ramp~)");
	TTAudioObjectPtr ramp = NULL;
	TTObjectInstantiate(TT("ramp"), (TTObjectPtr*)&ramp, TTValue(1));
	const TTUInt16 vs = 64;
	TTAudioSignalPtr out = newSignal(1, vs);
	ramp->setAttributeValue(TT("sampleRate"), 44100);
	const char* modes[] = {"vector", "sample"};
	for (const char* mode : modes) {
		ramp->setAttributeValue(TT("mode"), TT(mode));
		ramp->setAttributeValue(TT("startValue"), 0.0);
		ramp->setAttributeValue(TT("destinationValue"), 1.0);
		ramp->setAttributeValue(TT("rampTime"), 100.0);
		for (int v = 0; v < 20; v++)
			ramp->process(*out);
		double reached = out->mSampleVectors[0][vs - 1];
		TTErr err = ramp->sendMessage(TT("stop"));
		for (int v = 0; v < 20; v++)
			ramp->process(*out);
		std::string what = std::string(mode) + " mode: stop holds the value reached";
		TTTestAssertion(what.c_str(), !err && reached > 0.25 && reached < 0.35
						&& out->mSampleVectors[0][0] == reached && out->mSampleVectors[0][vs - 1] == reached, count, errors);
		ramp->setAttributeValue(TT("destinationValue"), -0.5);
		ramp->setAttributeValue(TT("rampTime"), 100.0);
		ramp->process(*out);
		double next = out->mSampleVectors[0][vs - 1];
		what = std::string(mode) + " mode: the next ramp starts at the held value";
		TTTestAssertion(what.c_str(), next < reached && next > reached - 0.05, count, errors);
		TTValue samples(4410), none;
		ramp->setAttributeValue(TT("startValue"), 0.0);
		ramp->setAttributeValue(TT("destinationValue"), 1.0);
		err = ramp->sendMessage(TT("rampTimeInSamples"), samples, none);
		for (int v = 0; v < 20; v++)
			ramp->process(*out);
		next = out->mSampleVectors[0][vs - 1];
		what = std::string(mode) + " mode: rampTimeInSamples sets the ramp time";
		TTTestAssertion(what.c_str(), !err && next > 0.25 && next < 0.35, count, errors);
	}
	TTObjectRelease((TTObjectPtr*)&out);
	TTObjectRelease((TTObjectPtr*)&ramp);
}

// Same fault in jcom.zerox~: "clear" never arrived, and the default analysis size was set under a wrong name.
void zerocrossTests(int& errors, int& count)
{
	TTTestLog("TTZerocross (jcom.zerox~)");
	TTAudioObjectPtr zerox = NULL;
	if (TTObjectInstantiate(TT("zerocross"), (TTObjectPtr*)&zerox, TTValue(1)) || !zerox) {
		TTTestAssertion("zerocross class exists", false, count, errors);
		return;
	}
	TTValue size;
	zerox->getAttributeValue(TT("size"), size);
	TTTestAssertion("the default size is 2000", TTInt32(size) == 2000, count, errors);
	TTTestAssertion("clear is understood", zerox->sendMessage(TT("clear")) == kTTErrNone, count, errors);
	TTObjectRelease((TTObjectPtr*)&zerox);
}

// jcom.ramp~ makes 2 channels by default. TTRamp advanced its one ramp once per channel, so with 2 channels a
// ramp took half its time and the channels differed (0.5.7 code; found reading the code after test 8).
void rampChannelTests(int& errors, int& count)
{
	TTTestLog("TTRamp with 2 channels (jcom.ramp~ default)");
	TTAudioObjectPtr ramp = NULL;
	if (TTObjectInstantiate(TT("ramp"), (TTObjectPtr*)&ramp, TTValue(2)) || !ramp) {
		TTTestAssertion("ramp class exists", false, count, errors);
		return;
	}
	const TTUInt16 vs = 64;
	TTAudioSignalPtr out = newSignal(2, vs);
	ramp->setAttributeValue(TT("sampleRate"), 44100);
	const char* modes[] = {"vector", "sample"};
	for (const char* mode : modes) {
		ramp->setAttributeValue(TT("mode"), TT(mode));
		ramp->setAttributeValue(TT("startValue"), 0.0);
		ramp->setAttributeValue(TT("destinationValue"), 1.0);
		ramp->setAttributeValue(TT("rampTime"), 100.0);	// 4410 samples
		for (int v = 0; v < 20; v++)
			ramp->process(*out);
		TTSampleValue a = out->mSampleVectors[0][vs - 1], b = out->mSampleVectors[1][vs - 1];
		TTTestLog("%s mode: after 20 vectors channel 1 %.4f, channel 2 %.4f", mode, a, b);
		std::string what = std::string(mode) + " mode: 2 channels ramp at the set speed and carry the same value";
		TTTestAssertion(what.c_str(), a > 0.25 && a < 0.35 && a == b, count, errors);
	}
	TTObjectRelease((TTObjectPtr*)&out);
	TTObjectRelease((TTObjectPtr*)&ramp);
}

// Test 7 (user, 2026-12-11): the jcom.array≈ help stayed silent and its number boxes changed nothing. The graph
// grows the array while processing (adaptMaxNumChannels -> maxNumChannels -> size), and setSize replaced every
// instance with a new one at its defaults (gain: linearGain 0), losing what "set" had given them.
void arrayTests(int& errors, int& count)
{
	TTTestLog("TTAudioObjectArray (jcom.array≈)");
	TTAudioObjectPtr array = NULL;
	if (TTObjectInstantiate(TT("array"), (TTObjectPtr*)&array, TTValue(1)) || !array) {
		TTTestAssertion("array class exists", false, count, errors);
		return;
	}
	const TTUInt16 vs = 64;
	TTValue none;
	TTValue all(TT("linearGain"));
	all.append(0.8);
	array->sendMessage(TT("set"), all, none);				// all instances
	TTValue one(0);
	one.append(TT("linearGain"));
	one.append(0.3);
	array->sendMessage(TT("set"), one, none);				// instance 0 only
	array->setAttributeValue(kTTSym_maxNumChannels, 3);		// as the graph does while processing

	TTAudioSignalPtr in = newSignal(3, vs);
	TTAudioSignalPtr out = newSignal(3, vs);
	for (int c = 0; c < 3; c++)
		for (int i = 0; i < vs; i++)
			in->mSampleVectors[c][i] = 1.0;
	array->process(*in, *out);
	TTSampleValue a = out->mSampleVectors[0][vs - 1], b = out->mSampleVectors[1][vs - 1], c = out->mSampleVectors[2][vs - 1];
	TTTestLog("after growing to 3: channel 0 %.3f, 1 %.3f, 2 %.3f", a, b, c);
	TTTestAssertion("an instance keeps its own setting when the array grows", std::fabs(a - 0.3) < 1e-9, count, errors);
	TTTestAssertion("new instances get the setting given to all", std::fabs(b - 0.8) < 1e-9 && std::fabs(c - 0.8) < 1e-9,
					count, errors);

	array->setAttributeValue(kTTSym_maxNumChannels, 1);
	array->setAttributeValue(kTTSym_maxNumChannels, 2);
	TTAudioSignalPtr in2 = newSignal(2, vs);
	TTAudioSignalPtr out2 = newSignal(2, vs);
	for (int c = 0; c < 2; c++)
		for (int i = 0; i < vs; i++)
			in2->mSampleVectors[c][i] = 1.0;
	array->process(*in2, *out2);
	TTTestAssertion("shrinking and growing again keeps instance 0, the regrown one gets the setting for all",
					std::fabs(out2->mSampleVectors[0][0] - 0.3) < 1e-9 && std::fabs(out2->mSampleVectors[1][0] - 0.8) < 1e-9,
					count, errors);
	// processAudio walked every channel of the signal, also past the last instance (read past the vector, a
	// crash found by this test): channels without an instance now pass nothing (0)
	for (int i = 0; i < vs; i++)
		out->mSampleVectors[2][i] = 0.5;
	array->process(*in, *out);
	TTTestAssertion("a signal with more channels than instances: the extra channel is silent, no crash",
					std::fabs(out->mSampleVectors[0][0] - 0.3) < 1e-9 && out->mSampleVectors[2][0] == 0.0, count, errors);
	TTObjectRelease((TTObjectPtr*)&in2);
	TTObjectRelease((TTObjectPtr*)&out2);
	TTObjectRelease((TTObjectPtr*)&in);
	TTObjectRelease((TTObjectPtr*)&out);
	TTObjectRelease((TTObjectPtr*)&array);
}

// Found 2026-12-13 while checking the reference pages: the number of picked channels was random until picks was set,
// and picking channel N + 1 of N read past the signal.
void pickTests(int& errors, int& count)
{
	const TTUInt16 vs = 8;
	TTAudioObjectPtr pick = NULL;
	TTObjectInstantiate(TT("audio.pick"), (TTObjectPtr*)&pick, TTValue(1));
	TTValue picks;
	pick->getAttributeValue(TT("picks"), picks);
	TTTestAssertion("a new audio.pick picks one channel", picks.getSize() == 1 && TTInt32(picks) == 1, count, errors);

	TTAudioSignalPtr in = newSignal(2, vs);
	TTAudioSignalPtr out = newSignal(3, vs);
	for (int c = 0; c < 2; c++)
		for (int i = 0; i < vs; i++)
			in->mSampleVectors[c][i] = c + 1;
	TTValue three;
	three.setSize(3);
	three.set(0, 2);
	three.set(1, 1);
	three.set(2, 3);	// the input has no third channel
	pick->setAttributeValue(TT("picks"), three);
	pick->process(*in, *out);
	out->mSampleVectors[2][0] = 0.5;
	pick->process(*in, *out);
	TTTestAssertion("picks 2 1 3 of two channels: second, first, silence",
					out->mSampleVectors[0][0] == 2.0 && out->mSampleVectors[1][0] == 1.0 &&
						out->mSampleVectors[2][0] == 0.0, count, errors);
	TTObjectRelease((TTObjectPtr*)&in);
	TTObjectRelease((TTObjectPtr*)&out);
	TTObjectRelease((TTObjectPtr*)&pick);
}

// Found 2026-12-13 (reference page of jcom.stencil%): code from the time when matrix cells were counted from 1.
void waveformTests(int& errors, int& count)
{
	TTObjectPtr table = NULL;
	TTObjectInstantiate("samplematrix", &table, kTTVal1);
	const int length = 16;
	TTValue lengthValue(length);		// a plain int picks another overload
	table->setAttributeValue(TT("lengthInSamples"), lengthValue);
	struct { const char* name; double first, quarter, last; } waves[] = {
		{"ramp", -1.0, -0.5, 0.875}, {"sawtooth", 0.875, 0.375, -1.0}, {"triangle", 0.0, 1.0, -0.25}};
	for (auto& w : waves) {
		TTValue none, out;
		// as TTWavetable does; the message "fill" reaches TTMatrix::fill, whose name was registered first
		((TTSampleMatrix*)table)->fill(TT("cosine"), none);		// the waveform before
		((TTSampleMatrix*)table)->fill(TT(w.name), none);
		double got[length];
		for (int i = 0; i < length; i++) {
			((TTMatrixPtr)table)->get2d(i, 0, got[i]);
		}
		TTTestLog("%s: first %.3f, quarter %.3f, last %.3f", w.name, got[0], got[length / 4], got[length - 1]);
		TTTestAssertion("the waveform fills the table from the first to the last sample",
						std::fabs(got[0] - w.first) < 1e-6 && std::fabs(got[length / 4] - w.quarter) < 1e-6 &&
							std::fabs(got[length - 1] - w.last) < 1e-6, count, errors);
	}
	TTObjectRelease(&table);
}

void stencilTests(int& errors, int& count)
{
	TTMatrixPtr in = NULL, out = NULL;
	TTObjectPtr stencil = NULL;
	TTObjectInstantiate(TT("matrix"), (TTObjectPtr*)&in, kTTValNONE);
	TTObjectInstantiate(TT("matrix"), (TTObjectPtr*)&out, kTTValNONE);
	if (TTObjectInstantiate(TT("matrix.stencil"), &stencil, kTTValNONE) || !stencil) {
		TTTestAssertion("matrix.stencil can be created", false, count, errors);
		return;
	}
	TTValue dimensions;
	dimensions.setSize(2);
	dimensions.set(0, 3);
	dimensions.set(1, 3);
	in->setAttributeValue(TT("type"), TT("float64"));
	in->setAttributeValue(TT("dimensions"), dimensions);
	for (int i = 0; i < 3; i++)
		for (int j = 0; j < 3; j++)
			in->set2d(i, j, double(i * 3 + j + 1));		// 1 2 3 / 4 5 6 / 7 8 9
	struct { const char* edges; double corner, center, last; } cases[] = {{"clip", 2.0, 5.0, 8.0}, {"zero", 1.5, 5.0, 3.5}};
	for (auto& c : cases) {
		stencil->setAttributeValue(TT("edges"), TT(c.edges));
		((TTDataObjectPtr)stencil)->calculate(in, out);
		double corner, center, last;
		out->get2d(0, 0, corner);
		out->get2d(1, 1, center);
		out->get2d(2, 2, last);
		TTTestLog("edges %s: corner %.3f, center %.3f, last %.3f", c.edges, corner, center, last);
		TTTestAssertion("each cell is the average of its four neighbours, also at the edges",
						corner == c.corner && center == c.center && last == c.last, count, errors);
	}
	TTObjectRelease(&stencil);
	TTObjectRelease((TTObjectPtr*)&in);
	TTObjectRelease((TTObjectPtr*)&out);
}

// 2026-12-13: the limiter never looked ahead (its playback position was always the one just written, in Jamoma since
// 2008), so it turned the level down only at the peak itself; and its threshold also scaled everything below it.
std::vector<double> limited(TTAudioObjectPtr limiter, const std::vector<double>& input)
{
	const TTUInt16 vs = 64;
	TTAudioSignalPtr in = newSignal(1, vs), out = newSignal(1, vs);
	std::vector<double> result;
	limiter->sendMessage(TT("clear"));
	for (size_t at = 0; at + vs <= input.size(); at += vs) {
		for (int i = 0; i < vs; i++)
			in->mSampleVectors[0][i] = input[at + i];
		limiter->process(*in, *out);
		for (int i = 0; i < vs; i++)
			result.push_back(out->mSampleVectors[0][i]);
	}
	TTObjectRelease((TTObjectPtr*)&in);
	TTObjectRelease((TTObjectPtr*)&out);
	return result;
}

void foldTests(int& errors, int& count)
{
	TTTestLog("TTFold (fold range of jcom.parameter, jcom.return and jcom.push)");
	TTTestAssertion("range -1 to 1: 1.5 folds to 0.5", std::fabs(TTFold(1.5, -1.0, 1.0) - 0.5) < 1e-12, count, errors);
	TTTestAssertion("range -1 to 1: -1.25 folds to -0.75", std::fabs(TTFold(-1.25, -1.0, 1.0) + 0.75) < 1e-12, count, errors);
	TTTestAssertion("range 0 to 1: 1.25 folds to 0.75", std::fabs(TTFold(1.25, 0.0, 1.0) - 0.75) < 1e-12, count, errors);
	TTTestAssertion("range 10 to 20, whole numbers: 23 folds to 17", TTFold(23L, 10L, 20L) == 17, count, errors);
	TTTestAssertion("a value in the range stays", TTFold(0.3, -1.0, 1.0) == 0.3, count, errors);
}

void limiterTests(int& errors, int& count)
{
	TTTestLog("TTLimiter (jcom.limiter~, jcom.limiter≈)");
	TTAudioObjectPtr l = NULL;
	if (TTObjectInstantiate(TT("limiter"), (TTObjectPtr*)&l, TTValue(1)) || !l) {
		TTTestAssertion("limiter class exists", false, count, errors);
		return;
	}
	l->setAttributeValue(TT("sampleRate"), 44100);
	l->setAttributeValue(TT("dcBlocker"), 0);
	const int looks[] = {1, 100, 511};
	const double thresholds[] = {0.0, -6.0};
	const char* modes[] = {"exponential", "linear"};
	bool delays = true, unchanged = true, ceiling = true;
	for (int look : looks) {
		l->setAttributeValue(TT("lookahead"), look);
		for (double threshold : thresholds) {
			l->setAttributeValue(TT("threshold"), threshold);
			l->setAttributeValue(TT("release"), 1000.0);
			std::vector<double> quiet(2048), loud(4096);
			for (size_t i = 0; i < quiet.size(); i++)
				quiet[i] = 0.4 * cos(0.05 * i);
			std::vector<double> out = limited(l, quiet);
			for (int i = 0; i < look; i++)
				delays = delays && out[i] == 0.0;
			for (size_t i = look; i < out.size(); i++)
				unchanged = unchanged && fabs(out[i] - quiet[i - look]) < 1e-9;
			l->setAttributeValue(TT("release"), 5.0);
			for (const char* mode : modes) {
				l->setAttributeValue(TT("mode"), TT(mode));
				for (size_t i = 0; i < loud.size(); i++)	// peaks closer together than the look-ahead
					loud[i] = i % 37 ? 3.0 * sin(0.3 * i) : (i % 2 ? 40.0 : -40.0);
				double largest = 0.0;
				for (double v : limited(l, loud))
					largest = fabs(v) > largest ? fabs(v) : largest;
				ceiling = ceiling && largest <= pow(10.0, threshold * 0.05) * (1.0 + 1e-9) && largest > 0.4;
			}
		}
	}
	TTTestAssertion("the sound comes out lookahead samples later", delays, count, errors);
	TTTestAssertion("sound below the threshold is not changed", unchanged, count, errors);
	TTTestAssertion("no sample is above the threshold", ceiling, count, errors);
	l->setAttributeValue(TT("threshold"), 0.0);
	l->setAttributeValue(TT("lookahead"), 100);
	l->setAttributeValue(TT("release"), 10.0);
	l->setAttributeValue(TT("mode"), TT("exponential"));
	std::vector<double> step(3008, 0.4);
	step[500] = 4.0;	// comes out at 600
	std::vector<double> out = limited(l, step);
	TTTestLog("peak: out[499] %.3f, out[580] %.3f, out[599] %.3f, out[600] %.3f", out[499], out[580], out[599], out[600]);
	TTTestAssertion("the level goes down smoothly before a peak", fabs(out[499] - 0.4) < 1e-9 && out[580] < 0.4 &&
		out[599] < out[580] && fabs(out[600] - 1.0) < 1e-9, count, errors);
	TTTestAssertion("the level comes back after the peak", fabs(out.back() - 0.4) < 1e-6, count, errors);
	TTObjectRelease((TTObjectPtr*)&l);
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
	int r = finish("ramp", rampTests);
	r |= finish("ramp channels", rampChannelTests);
	r |= finish("ramp stop", rampStopTests);
	r |= finish("zerocross", zerocrossTests);
	r |= finish("pick", pickTests);
	r |= finish("waveforms", waveformTests);
	r |= finish("stencil", stencilTests);
	r |= finish("limiter", limiterTests);
	r |= finish("fold", foldTests);
	return finish("array", arrayTests) | r;
}
