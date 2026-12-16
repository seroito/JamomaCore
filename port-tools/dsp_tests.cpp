// Jamoma057: unit tests for DSP classes, written for problems found in the user's Max tests (lessons into
// checks). Kept in port-tools, not in the libraries. Run by unit_tests.cpp ("audiograph --ported"), ctest group
// "ported", with the Foundation tests of foundation_tests.cpp.
#include "TTDSP.h"
#include "TTSampleMatrix.h"
#include "TTAudioGraph.h"
#include "TTAudioGraphObject.h"
#include "TTAudioGraphInlet.h"
#include "TTGraphObject.h"
#include "TTGraphInlet.h"
#include <algorithm>
#include <atomic>
#include <cmath>
#include <complex>
#include <cstdio>
#include <cstring>
#include <functional>
#include <string>
#include <thread>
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
		((TTSampleMatrix*)table)->fill(TT("cosine"), none);		// the waveform before, as TTWavetable does
		table->sendMessage(TT("fill"), TT(w.name), none);		// the message reached TTMatrix::fill, whose name was registered first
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

// jcom.spat≈: spat.matrix and spat.dbap were silent (they asked for the class "audiomatrix", the mixer's name until
// 2012), spat.snap is new (from Jamoma 2015). What each source sends to each loudspeaker, source by source:
std::vector<double> spatGains(TTAudioObjectPtr spat, int sources, int loudspeakers)
{
	const TTUInt16 vs = 16;
	std::vector<double> gains;
	for (int s = 0; s < sources; s++) {
		TTAudioSignalPtr in = newSignal(sources, vs), out = newSignal(1, vs);
		in->clear();
		for (int i = 0; i < vs; i++)
			in->mSampleVectors[s][i] = 1.0;
		spat->process(in, out);
		spat->process(in, out);		// the first vector may still glide
		for (int d = 0; d < loudspeakers; d++)
			gains.push_back(d < out->getNumChannelsAsInt() ? out->mSampleVectors[d][vs-1] : -1.0);
		TTObjectRelease((TTObjectPtr*)&in);
		TTObjectRelease((TTObjectPtr*)&out);
	}
	return gains;
}

// The formula of jcom.dbap (dbap_calculate3D, dbap_calculate_variance), written down again.
std::vector<double> dbapGains(const std::vector<double>& source, const std::vector<double>& speakers, double rolloff, double blur)
{
	size_t n = speakers.size() / 3;
	double mean[3] = {0, 0, 0}, d2 = 0, k2inv = 0;
	for (size_t i = 0; i < speakers.size(); i++)
		mean[i % 3] += speakers[i] / n;
	for (size_t i = 0; i < speakers.size(); i++)
		d2 += pow(speakers[i] - mean[i % 3], 2);
	double r2 = pow(blur * sqrt(d2 / (n - 1)), 2), a = log(pow(10., rolloff / 20.)) / log(2.);
	std::vector<double> dia(n);
	for (size_t i = 0; i < n; i++) {
		double sum = r2;
		for (int c = 0; c < 3; c++)
			sum += pow(source[c] - speakers[i*3 + c], 2);
		dia[i] = pow(sum, 0.5 * a);
		k2inv += 1. / (dia[i] * dia[i]);
	}
	for (double& d : dia)
		d = sqrt(1. / k2inv) / d;
	return dia;
}

bool same(const std::vector<double>& a, const std::vector<double>& b, double tolerance = 1e-6)
{
	if (a.size() != b.size())
		return false;
	for (size_t i = 0; i < a.size(); i++)
		if (!(std::fabs(a[i] - b[i]) < tolerance))		// also false for "not a number"
			return false;
	return true;
}

TTValue list(const std::vector<double>& numbers)
{
	TTValue v;
	for (double n : numbers)
		v.append(n);
	return v;
}

TTErr setList(TTAudioObjectPtr object, const char* name, TTValue numbers)
{
	return object->setAttributeValue(TT(name), numbers);
}

TTErr spatParameter(TTAudioObjectPtr spat, const char* name, const std::vector<double>& numbers)
{
	TTValue v, unused;
	v.append(TT(name));
	for (double n : numbers)
		v.append(n);
	return spat->sendMessage(TT("setFunctionParameter"), v, unused);
}

// Slots of signal lists without a signal (found 2026-12-14 with jcom.spat≈, then in the whole code)
void signalListTests(int& errors, int& count)
{
	TTTestLog("Signal lists and inlets (all objects whose name ends with ≈)");
	const TTUInt16 vs = 16;
	TTAudioSignalArrayPtr signals = NULL, others = NULL;
	TTObjectInstantiate(kTTSym_audiosignalarray, (TTObjectPtr*)&signals, TTValue(4));
	TTObjectInstantiate(kTTSym_audiosignalarray, (TTObjectPtr*)&others, TTValue(4));
	TTAudioSignalPtr one = newSignal(2, vs), other = newSignal(3, vs);
	one->mSampleVectors[0][0] = 1.0;
	signals->setSignal(0, one);
	signals->numAudioSignals = 1;		// three slots stay empty
	others->setSignal(0, other);
	others->numAudioSignals = 1;
	signals->clearAll();
	TTTestAssertion("a list that is not full is cleared", one->mSampleVectors[0][0] == 0.0, count, errors);
	signals->matchNumChannels(others);
	signals->setAllMaxNumChannels(5);
	signals->setAllNumChannels(5);
	signals->allocAllWithVectorSize(vs * 2);
	TTTestAssertion("channels and vector size of a list that is not full", signals->getMaxNumChannels() == 5
		&& one->getNumChannelsAsInt() == 5 && one->getVectorSizeAsInt() == vs * 2, count, errors);
	TTObjectRelease((TTObjectPtr*)&signals);
	TTObjectRelease((TTObjectPtr*)&others);
	TTObjectRelease((TTObjectPtr*)&one);
	TTObjectRelease((TTObjectPtr*)&other);

	// two generators -> thru, as in a Max patcher; three inlets, so that a write past the list is certain to be seen
	TTAudioGraphObjectPtr source[2] = {NULL, NULL}, thru = NULL;
	TTValue args;
	args.append(TT("audio.sig"));
	args.append(TTUInt16(3));
	args.append(TTUInt16(1));
	for (int i = 0; i < 2; i++) {
		TTObjectInstantiate(TT("audio.object"), (TTObjectPtr*)&source[i], args);
		source[i]->addAudioFlag(kTTAudioGraphGenerator);
		TTValue value(0.25 + 0.25 * i);
		source[i]->getUnitGenerator()->setAttributeValue(TT("value"), value);
	}
	TTValue thruArgs;
	thruArgs.append(TT("thru"));
	TTObjectInstantiate(TT("audio.object"), (TTObjectPtr*)&thru, thruArgs);
	TTAudioGraphPreprocessData data;
	data.vectorSize = vs;
	TTUInt64 stamp = 0;
	auto play = [&]() -> double {
		TTAudioSignalPtr out = NULL;
		double last = 0.0;
		for (int i = 0; i < 3; i++) {
			thru->preprocess(data);
			thru->process(out, ++stamp);
			last = out->mSampleVectors[0][out->getVectorSizeAsInt() - 1];
		}
		return last;
	};
	TTTestAssertion("without a source: silence", play() == 0.0, count, errors);
	thru->connectAudio(source[0]);
	TTTestAssertion("one generator", std::fabs(play() - 0.25) < 1e-9, count, errors);
	thru->connectAudio(source[1]);
	TTTestAssertion("two generators are added", std::fabs(play() - 0.75) < 1e-9, count, errors);
	thru->dropAudio(source[0], 0, 0);
	TTTestAssertion("the second one alone", std::fabs(play() - 0.5) < 1e-9, count, errors);
	thru->dropAudio(source[1], 0, 0);
	TTObjectRelease((TTObjectPtr*)&source[1]);
	TTTestAssertion("the last cord is removed and its object deleted: silence", play() == 0.0, count, errors);
	thru->connectAudio(source[0]);
	play();
	thru->resetAudio();
	TTTestAssertion("the graph is rebuilt without cords: silence", play() == 0.0, count, errors);
	TTObjectRelease((TTObjectPtr*)&source[0]);

	// objects deleted while their cords exist: the notification must reach the cord it was registered for. It stored the
	// address of a place in a vector that moved with every removed cord: the wrong cord went, or freed memory was used
	auto generator = [](double value, int outlets) {
		TTAudioGraphObjectPtr object = NULL;
		TTValue what, level(value);
		what.append(TT("audio.sig"));
		what.append(TTUInt16(3));
		what.append(TTUInt16(outlets));
		TTObjectInstantiate(TT("audio.object"), (TTObjectPtr*)&object, what);
		object->addAudioFlag(kTTAudioGraphGenerator);
		object->getUnitGenerator()->setAttributeValue(TT("value"), level);
		return object;
	};
	TTAudioGraphObjectPtr a = generator(0.1, 1), b = generator(0.2, 1), c = generator(0.4, 1);
	thru->connectAudio(a);
	thru->connectAudio(b);
	thru->connectAudio(c);
	TTTestAssertion("three generators", std::fabs(play() - 0.7) < 1e-9, count, errors);
	thru->dropAudio(a, 0, 0);
	TTObjectRelease((TTObjectPtr*)&a);
	TTTestAssertion("the first cord is removed, then its object deleted: the others stay", std::fabs(play() - 0.6) < 1e-9, count, errors);
	a = generator(0.1, 2);
	thru->connectAudio(a, 0, 0);
	thru->connectAudio(a, 1, 0);
	thru->connectAudio(b, 0, 0);			// exists already
	TTObjectRelease((TTObjectPtr*)&a);
	TTTestAssertion("an object with two cords to one inlet is deleted", std::fabs(play() - 0.6) < 1e-9, count, errors);
	TTObjectRelease((TTObjectPtr*)&b);
	TTTestAssertion("an object is deleted without removing its cord first", std::fabs(play() - 0.4) < 1e-9, count, errors);
	TTObjectRelease((TTObjectPtr*)&c);
	TTTestAssertion("the last object is deleted: silence", play() == 0.0, count, errors);
	a = generator(0.1, 1);
	b = generator(0.2, 1);
	thru->connectAudio(a, 0, 0);
	thru->connectAudio(b, 0, 2);			// more inlets: the first one is copied
	TTObjectRelease((TTObjectPtr*)&a);
	TTTestAssertion("an object is deleted after the inlets were copied: silence at the first one", play() == 0.0, count, errors);
	TTObjectRelease((TTObjectPtr*)&b);
	TTObjectRelease((TTObjectPtr*)&thru);
}

// The same for the control graph (the # objects), where copies even shared one callback
void controlCordTests(int& errors, int& count)
{
	TTTestLog("TTGraphInlet (cords of the # objects)");
	struct Inlet : TTGraphInlet {
		size_t cords() const { return mSourceObjects.size(); }
		bool has(TTGraphObjectPtr object)
		{
			for (TTGraphSource& source : mSourceObjects)
				if (source.match(object, 0))
					return true;
			return false;
		}
	};
	TTGraphObjectPtr	object[4];
	for (TTGraphObjectPtr& o : object) {
		TTValue what;
		what.append(TT("thru"));
		o = NULL;
		TTObjectInstantiate(TT("graph.object"), (TTObjectPtr*)&o, what);
	}
	if (!object[0] || !object[3]) {
		TTTestAssertion("graph.object exists", false, count, errors);
		return;
	}
	std::vector<Inlet>	inlets(1);
	for (TTGraphObjectPtr o : object)
		inlets[0].connect(o, 0);
	inlets[0].connect(object[1], 0);			// exists already
	inlets[0].connect(object[1], 1);
	TTTestAssertion("four objects, five cords", inlets[0].cords() == 5, count, errors);
	inlets[0].drop(object[0], 0);
	TTObjectRelease((TTObjectPtr*)&object[0]);
	TTTestAssertion("the first cord is removed, then its object deleted: the others stay", inlets[0].cords() == 4
		&& inlets[0].has(object[1]) && inlets[0].has(object[2]) && inlets[0].has(object[3]), count, errors);
	TTObjectRelease((TTObjectPtr*)&object[1]);
	TTTestAssertion("an object with two cords is deleted: both go", inlets[0].cords() == 2 && inlets[0].has(object[2])
		&& inlets[0].has(object[3]), count, errors);
	inlets.resize(3);							// the first one is copied
	TTObjectRelease((TTObjectPtr*)&object[2]);
	TTTestAssertion("an object is deleted after the inlets were copied", inlets[0].cords() == 1 && inlets[0].has(object[3]), count, errors);
	inlets[1] = inlets[0];
	TTObjectRelease((TTObjectPtr*)&object[3]);
	TTTestAssertion("the last object is deleted: no cord at the inlet and at its copy", inlets[0].cords() == 0 && inlets[1].cords() == 0, count, errors);
}

void spatTests(int& errors, int& count)
{
	TTTestLog("TTSpat (jcom.spat≈)");
	TTAudioObjectPtr spat = NULL;
	if (TTObjectInstantiate(TT("spat"), (TTObjectPtr*)&spat, TTValue(1)) || !spat) {
		TTTestAssertion("spat class exists", false, count, errors);
		return;
	}
	TTValue unused;
	const std::vector<double> square = {-1,1,0, 1,1,0, 1,-1,0, -1,-1,0};
	spat->setAttributeValue(TT("sourceCount"), 2);
	spat->setAttributeValue(TT("destinationCount"), 4);
	TTTestAssertion("spat.thru, the default, is unchanged", same(spatGains(spat, 2, 4), {1,0,0,0, 0,1,0,0}), count, errors);
	TTTestAssertion("spat.thru accepts positions (kept for the other methods)",
		setList(spat, "destinationPositions", list(square)) == kTTErrNone, count, errors);
	setList(spat, "sourcePositions", list({0.9,0.8,0, -0.2,-0.3,0}));

	// matrix
	TTTestAssertion("gains can be set before spat.matrix is chosen",
		spat->sendMessage(TT("setLinearGain"), list({0, 3, 0.25}), unused) == kTTErrNone, count, errors);
	spat->setAttributeValue(TT("spatFunction"), TT("spat.matrix"));
	TTTestAssertion("spat.matrix has the gain set before", same(spatGains(spat, 2, 4), {0,0,0,0.25, 0,0,0,0}), count, errors);
	spat->sendMessage(TT("setGain"), list({1, 0, 0.}), unused);
	spat->sendMessage(TT("setMidiGain"), list({1, 1, 100}), unused);
	TTTestAssertion("gains in decibels and as MIDI value", same(spatGains(spat, 2, 4), {0,0,0,0.25, 1,1,0,0}), count, errors);
	TTTestAssertion("a gain needs three numbers, none below 0 for the channels",
		spat->sendMessage(TT("setGain"), list({1, 0}), unused) && spat->sendMessage(TT("setGain"), list({-1, 0, 0}), unused),
		count, errors);
	spat->sendMessage(TT("setLinearGain"), list({0, 5, 0.5}), unused);
	TTTestAssertion("a gain beyond the last loudspeaker adds no channel", same(spatGains(spat, 2, 5), {0,0,0,0.25,-1, 1,1,0,0,-1}),
		count, errors);

	// snap
	spat->setAttributeValue(TT("spatFunction"), TT("spat.snap"));
	TTTestAssertion("spat.snap: the nearest loudspeaker, positions set before", same(spatGains(spat, 2, 4), {0,1,0,0, 0,0,0,1}),
		count, errors);
	setList(spat, "sourcePositions", list({0,0,0, 0.1,-5,0}));
	TTTestAssertion("spat.snap: equally near = the first one; far outside", same(spatGains(spat, 2, 4), {1,0,0,0, 0,0,1,0}),
		count, errors);

	// dbap
	spat->setAttributeValue(TT("spatFunction"), TT("spat.dbap"));
	std::vector<double> g = spatGains(spat, 2, 4);
	TTTestAssertion("spat.dbap: a source in the middle plays equally from all", same({g.begin(), g.begin()+4}, {0.5,0.5,0.5,0.5}),
		count, errors);
	const std::vector<double> speakers = {-1,1,0, 1,1.5,0.5, 2,-1,0, -1,-1,1};
	setList(spat, "destinationPositions", list(speakers));
	setList(spat, "sourcePositions", list({0.9,0.8,0.1, -0.2,-0.3,2}));
	bool agree = true;
	for (double rolloff : {6.0, 3.0, 12.0}) {
		for (double width : {0.000001, 0.5}) {
			spatParameter(spat, "rolloff", {rolloff});
			spatParameter(spat, "sourceWidths", {width, width});
			std::vector<double> right = dbapGains({0.9,0.8,0.1}, speakers, rolloff, width);
			std::vector<double> second = dbapGains({-0.2,-0.3,2}, speakers, rolloff, width);
			right.insert(right.end(), second.begin(), second.end());
			agree = agree && same(spatGains(spat, 2, 4), right);
		}
	}
	TTTestAssertion("spat.dbap: the gains of jcom.dbap, 3 rolloffs and 2 widths", agree, count, errors);
	TTTestAssertion("spat.dbap: a rolloff of 0 is refused", spatParameter(spat, "rolloff", {0.0}) != kTTErrNone, count, errors);
	spatParameter(spat, "sourceWidths", {0, 0});
	setList(spat, "sourcePositions", list({2,-1,0, -1,1,0}));
	bool onSpeaker = true;
	for (double rolloff : {6.0, 200.0}) {
		spatParameter(spat, "rolloff", {rolloff});
		onSpeaker = onSpeaker && same(spatGains(spat, 2, 4), {0,0,1,0, 1,0,0,0}, 1e-5);	// jcom.dbap: 0.000002
	}
	TTTestAssertion("spat.dbap: a point exactly on a loudspeaker plays only there", onSpeaker, count, errors);
	setList(spat, "destinationPositions", list({}));
	g = spatGains(spat, 2, 4);
	TTTestAssertion("spat.dbap: loudspeakers without positions are equally loud", same({g.begin(), g.begin()+4}, {0.5,0.5,0.5,0.5}),
		count, errors);

	// new gains glide over one vector instead of clicking
	const TTUInt16 vs = 16;
	TTAudioSignalPtr in = newSignal(1, vs), out = newSignal(4, vs);
	for (int i = 0; i < vs; i++)
		in->mSampleVectors[0][i] = 1.0;
	spat->setAttributeValue(TT("spatFunction"), TT("spat.matrix"));
	TTTestAssertion("spat.matrix keeps its gains while another method is used", same(spatGains(spat, 2, 4), {0,0,0,0.25, 1,1,0,0}),
		count, errors);
	spat->sendMessage(TT("setLinearGain"), list({0, 3, 1.25}), unused);
	spat->process(in, out);
	double step = 0, last = 0.25;
	for (int i = 0; i < vs; i++) {
		step = std::max(step, std::fabs(out->mSampleVectors[3][i] - last));
		last = out->mSampleVectors[3][i];
	}
	TTTestAssertion("a new gain is reached in even steps within one vector", step < 1.0/vs + 1e-9 && std::fabs(last - 1.25) < 1e-9,
		count, errors);
	spat->setAttributeValue(TT("destinationCount"), 6);
	TTTestAssertion("more loudspeakers: the gain for the sixth is used now",
		same(spatGains(spat, 2, 6), {0,0,0,1.25,0,0.5, 1,1,0,0,0,0}), count, errors);
	spat->sendMessage(TT("clear"));
	TTTestAssertion("clear sets all gains to 0", same(spatGains(spat, 2, 6), std::vector<double>(12, 0.0)), count, errors);
	TTObjectRelease((TTObjectPtr*)&in);
	TTObjectRelease((TTObjectPtr*)&out);

	// Messages while another thread plays: no crash, no vector with a wrong number (AddressSanitizer build: no freed memory)
	setList(spat, "destinationPositions", list(speakers));
	std::atomic<bool> stop(false), bad(false);
	std::thread audio([&] {
		TTAudioSignalPtr i1 = newSignal(2, 16), o1 = newSignal(4, 16);
		for (int i = 0; i < 16; i++)
			i1->mSampleVectors[0][i] = i1->mSampleVectors[1][i] = 1.0;
		while (!stop) {
			spat->process(i1, o1);
			for (int c = 0; c < o1->getNumChannelsAsInt(); c++)
				for (int i = 0; i < 16; i++)
					if (!(std::fabs(o1->mSampleVectors[c][i]) <= 2.000001))
						bad = true;
		}
		TTObjectRelease((TTObjectPtr*)&i1);
		TTObjectRelease((TTObjectPtr*)&o1);
	});
	const char* methods[] = {"spat.thru", "spat.matrix", "spat.dbap", "spat.snap"};
	for (int i = 0; i < 2000; i++) {
		setList(spat, "sourcePositions", list({i * 0.001, 0, 0, 0, i * -0.001, 0}));
		if (i % 5 == 0)
			spat->setAttributeValue(TT("spatFunction"), TT(methods[i/5 % 4]));
		if (i % 50 == 0)
			spat->setAttributeValue(TT("destinationCount"), 2 + i/50 % 7);
	}
	stop = true;
	audio.join();
	TTTestAssertion("methods, positions and counts change while another thread plays", !bad, count, errors);
	TTObjectRelease((TTObjectPtr*)&spat);
}

// Test 11 (user, 2026-12-15): srRatio of jcom.degrade~ did not reduce the sample rate. The input moved on only when
// a sample was kept, so each vector played its first part stretched. (Jamoma fixed it in 2015, after 0.5.7.)
void degradeTests(int& errors, int& count)
{
	TTTestLog("TTDegrade (jcom.degrade~)");
	TTAudioObjectPtr degrade = NULL;
	if (TTObjectInstantiate(TT("degrade"), (TTObjectPtr*)&degrade, TTValue(1)) || !degrade) {
		TTTestAssertion("degrade class exists", false, count, errors);
		return;
	}
	const int vs = 64;
	TTAudioSignalPtr in = newSignal(1, vs), out = newSignal(1, vs);
	const double ratios[] = {1.0, 0.5, 0.25};
	for (double ratio : ratios) {
		degrade->setAttributeValue(TT("srRatio"), ratio);
		const int hold = int(1.0 / ratio);
		bool right = true;
		for (int v = 0; v < 4; v++) {
			for (int i = 0; i < vs; i++)
				in->mSampleVectors[0][i] = (v * vs + i) / 1024.0;	// a ramp: every output tells which sample it is
			degrade->process(in, out);
			for (int i = 0; i < vs; i++) {
				int n = v * vs + i, kept = (n + 1) / hold * hold - 1;	// the last sample kept
				if (kept >= 0)
					right = right && std::fabs(out->mSampleVectors[0][i] - kept / 1024.0) < 1e-6;
			}
		}
		std::string what = "srRatio " + std::to_string(ratio) + ": holds every " + std::to_string(hold) + ". sample, in time";
		TTTestAssertion(what.c_str(), right, count, errors);
	}
	TTObjectRelease((TTObjectPtr*)&in);
	TTObjectRelease((TTObjectPtr*)&out);
	TTObjectRelease((TTObjectPtr*)&degrade);
}

TTAudioObjectPtr newObject(const char* name, TTUInt16 channels)
{
	TTAudioObjectPtr o = NULL;
	TTObjectInstantiate(TT(name), (TTObjectPtr*)&o, TTValue(channels));
	if (o)
		o->setAttributeValue(TT("sampleRate"), 44100);
	return o;
}

// Extreme values (2026-12-16, extreme_tests.cpp): the delay memory was one sample short in every round, also with normal
// values (AddressSanitizer sees it here), and a maximum below 0, too large or below the current delay read other memory.
void delayTests(int& errors, int& count)
{
	TTTestLog("TTDelay, TTAllpass1, TTAverage: the delay memory");
	const TTUInt16 vs = 64;
	TTAudioSignalPtr in = newSignal(1, vs), out = newSignal(1, vs);
	TTAudioObjectPtr delay = newObject("delay", 1);
	int n = 0;
	// feeds a rising number: the output tells how long the delay is
	auto delayIs = [&](int samples, int vectors) {
		bool right = true;
		for (int v = 0; v < vectors; v++) {
			for (int i = 0; i < vs; i++)
				in->mSampleVectors[0][i] = ++n;
			delay->process(in, out);
			for (int i = 0; i < vs; i++)
				if (v * vs + i >= samples)
					right = right && out->mSampleVectors[0][i] == n - vs + 1 + i - samples;
		}
		return right;
	};
	for (const char* interpolation : {"none", "linear", "cosine", "cubic"}) {
		delay->setAttributeValue(TT("interpolation"), TT(interpolation));
		for (int samples : {0, 1, 100, 255, 256}) {
			delay->setAttributeValue(TT("delayMaxInSamples"), 256);
			delay->setAttributeValue(TT("delayInSamples"), samples);
			bool cubicEdge = !strcmp(interpolation, "cubic") && (samples < 2 || samples > 254);	// its neighbours wrap
			if (cubicEdge)
				delayIs(samples, 20);	// for AddressSanitizer
			else {
				std::string what = std::string(interpolation) + ": " + std::to_string(samples) + " of 256 samples, 20 vectors";
				TTTestAssertion(what.c_str(), delayIs(samples, 20), count, errors);
			}
		}
	}
	delay->setAttributeValue(TT("interpolation"), TT("none"));
	delay->setAttributeValue(TT("delayInSamples"), 200);
	delay->setAttributeValue(TT("delayMaxInSamples"), 50);
	TTTestAssertion("maximum below the delay: the delay becomes the maximum", delayIs(50, 10), count, errors);
	delay->setAttributeValue(TT("delayMax"), -5.0);
	TTTestAssertion("negative maximum: no delay", delayIs(0, 10), count, errors);
	delay->setAttributeValue(TT("delayMaxInSamples"), 256);
	delay->setAttributeValue(TT("delayInSamples"), 100);
	TTTestAssertion("a maximum of 1e15 ms is refused", delay->setAttributeValue(TT("delayMax"), 1e15) != kTTErrNone, count, errors);
	TTTestAssertion("... and the old one stays", delayIs(100, 10), count, errors);

	// the maximum changes while another thread processes
	std::atomic<bool> stop(false);
	std::thread audio([&]() {
		while (!stop)
			delay->process(in, out);
	});
	for (int i = 0; i < 300; i++) {
		delay->setAttributeValue(TT("delayMaxInSamples"), 100 + (i * 7919) % 5000);
		if (!(i % 20))
			std::this_thread::sleep_for(std::chrono::milliseconds(1));
	}
	stop = true;
	audio.join();
	TTTestAssertion("the maximum can change while audio runs", true, count, errors);

	// average of the last N samples, also after the memory went round and was changed
	TTAudioObjectPtr average = newObject("average", 1);
	auto averageOf = [&](double value, int vectors) {
		for (int i = 0; i < vs; i++)
			in->mSampleVectors[0][i] = value;
		for (int v = 0; v < vectors; v++)
			average->process(in, out);
		return out->mSampleVectors[0][vs - 1];
	};
	TTValue interval;
	TTTestAssertion("average of a constant", std::fabs(averageOf(0.5, 100) - 0.5) < 1e-9, count, errors);
	average->setAttributeValue(TT("maxInterval"), 3000);
	TTTestAssertion("new maximum: no rest of the old sum", std::fabs(averageOf(0.0, 100)) < 1e-9, count, errors);
	average->setAttributeValue(TT("interval"), 2500);
	average->getAttributeValue(TT("interval"), interval);
	TTTestAssertion("interval up to the new maximum", TTInt32(interval) == 2500, count, errors);
	TTTestAssertion("... with the right average", std::fabs(averageOf(0.5, 200) - 0.5) < 1e-9, count, errors);
	average->setAttributeValue(TT("maxInterval"), 50);
	average->getAttributeValue(TT("interval"), interval);
	TTTestAssertion("maximum below the interval: the interval follows", TTInt32(interval) == 50, count, errors);
	TTTestAssertion("... with the right average", std::fabs(averageOf(0.5, 100) - 0.5) < 1e-9, count, errors);

	TTObjectRelease((TTObjectPtr*)&in);
	TTObjectRelease((TTObjectPtr*)&out);
	TTObjectRelease((TTObjectPtr*)&delay);
	TTObjectRelease((TTObjectPtr*)&average);
}

// FFT and back must give the input again, on every channel (the work memory was half as long as needed; the inverse
// took the real part of the second channel from the first one's imaginary part).
void fftTests(int& errors, int& count)
{
	TTTestLog("TTfft (jcom.fft~)");
	const TTUInt16 vs = 64;
	TTAudioSignalPtr in = newSignal(2, vs), spectrum = newSignal(4, vs), out = newSignal(2, vs);
	TTAudioObjectPtr forward = newObject("fft", 2), inverse = newObject("fft", 4);
	inverse->setAttributeValue(TT("inverse"), true);
	for (int i = 0; i < vs; i++) {
		in->mSampleVectors[0][i] = std::sin(i * 0.3);
		in->mSampleVectors[1][i] = i == 3 ? 1.0 : 0.25;
	}
	// "complex" reads vs numbers as vs/2 pairs; only the real mode returns the same scale
	for (const char* algorithm : {"ooura"}) {
		forward->setAttributeValue(TT("algorithm"), TT(algorithm));
		inverse->setAttributeValue(TT("algorithm"), TT(algorithm));
		forward->process(in, spectrum);
		inverse->process(spectrum, out);
		double worst[2] = {0, 0};
		for (int c = 0; c < 2; c++)
			for (int i = 0; i < vs; i++)
				worst[c] = std::max(worst[c], std::fabs(out->mSampleVectors[c][i] - in->mSampleVectors[c][i]));
		TTTestLog("%s: worst error %g, %g", algorithm, worst[0], worst[1]);
		TTTestAssertion("first channel comes back", worst[0] < 1e-9, count, errors);
		TTTestAssertion("second channel comes back", worst[1] < 1e-9, count, errors);
	}
	for (const char* mode : {"real", "complex"})
		for (const char* algorithm : {"ooura", "mayer"}) {
			forward->setAttributeValue(TT("mode"), TT(mode));
			forward->setAttributeValue(TT("algorithm"), TT(algorithm));
			forward->process(in, spectrum);		// for AddressSanitizer
		}
	TTObjectRelease((TTObjectPtr*)&in);
	TTObjectRelease((TTObjectPtr*)&spectrum);
	TTObjectRelease((TTObjectPtr*)&out);
	TTObjectRelease((TTObjectPtr*)&forward);
	TTObjectRelease((TTObjectPtr*)&inverse);
}

// tables, gains, sizes: the other findings of the extreme values
void limitTests(int& errors, int& count)
{
	TTTestLog("limits of tables, gains and sizes");
	const TTUInt16 vs = 64;
	TTAudioSignalPtr in = newSignal(1, vs), out = newSignal(1, vs);
	auto finite = [&](TTAudioObjectPtr o, double input) {
		for (int i = 0; i < vs; i++)
			in->mSampleVectors[0][i] = input;
		o->process(in, out);
		for (int i = 0; i < out->getVectorSizeAsInt(); i++)
			if (!std::isfinite(out->mSampleVectors[0][i]))
				return false;
		return true;
	};
	for (const char* name : {"function", "WindowFunction"}) {
		TTAudioObjectPtr o = newObject(name, 1);
		o->setAttributeValue(TT("mode"), TT("lookup"));
		finite(o, 1.0);
		std::string what = std::string(name) + ": an input of 1 gives the end of the table";
		TTTestAssertion(what.c_str(), out->mSampleVectors[0][0] > 0.99, count, errors);
		for (double padding : {-1.0, 5000.0, 1e9}) {
			o->setAttributeValue(TT("padding"), padding);
			what = std::string(name) + ": padding " + std::to_string(padding);
			TTTestAssertion(what.c_str(), finite(o, 0.5), count, errors);
		}
		o->setAttributeValue(TT("padding"), 0);
		o->setAttributeValue(TT("numPoints"), -1);
		TTTestAssertion("numPoints below 1", finite(o, 0.5), count, errors);
		TTObjectRelease((TTObjectPtr*)&o);
	}
	TTAudioObjectPtr kaiser = newObject("kaiser", 1);
	for (double beta : {1e6, -1e6, 6.0}) {
		kaiser->setAttributeValue(TT("beta"), beta);
		TTTestAssertion("kaiser: beta ends and is finite", finite(kaiser, 0.25), count, errors);
	}
	TTTestAssertion("kaiser: 1 in the middle", finite(kaiser, 0.5) && std::fabs(out->mSampleVectors[0][0] - 1.0) < 1e-12, count, errors);
	TTObjectRelease((TTObjectPtr*)&kaiser);

	// functions without a result for an input give 0, base 1 is the straight line (both as in JamomaMax3)
	TTAudioObjectPtr f = newObject("exponential", 1);
	f->setAttributeValue(TT("base"), 1.0);
	TTTestAssertion("exponential, base 1: the straight line", finite(f, 0.25) && out->mSampleVectors[0][0] == 0.25, count, errors);
	TTObjectRelease((TTObjectPtr*)&f);
	f = newObject("logarithm", 1);
	TTTestAssertion("logarithm: -2 gives 0", finite(f, -2.0) && out->mSampleVectors[0][0] == 0.0, count, errors);
	f->setAttributeValue(TT("base"), 0.0);
	TTTestAssertion("logarithm: 1 gives 1, also with the smallest base", finite(f, 1.0) && std::fabs(out->mSampleVectors[0][0] - 1.0) < 1e-2, count, errors);
	TTObjectRelease((TTObjectPtr*)&f);

	TTAudioObjectPtr gain = newObject("gain", 1);
	gain->setAttributeValue(TT("midiGain"), -1.0);
	TTTestAssertion("midiGain below 0 is silence", finite(gain, 1.0) && out->mSampleVectors[0][0] == 0.0, count, errors);
	gain->setAttributeValue(TT("midiGain"), 100.0);
	TTTestAssertion("midiGain 100 is unity", finite(gain, 1.0) && std::fabs(out->mSampleVectors[0][0] - 1.0) < 1e-12, count, errors);
	TTObjectRelease((TTObjectPtr*)&gain);

	// the waveform stays after a new size, a refused size changes nothing, and "interpolation" keeps the mode
	TTAudioObjectPtr wave = newObject("wavetable", 1);
	TTValue mode;
	TTSymbol modeName;
	wave->getAttributeValue(TT("mode"), mode);
	mode.get(0, modeName);
	TTTestAssertion("wavetable: interpolation does not overwrite the mode", modeName == TT("sine"), count, errors);
	auto peak = [&]() {
		double top = 0;
		for (int v = 0; v < 20; v++) {
			wave->process(*out);
			for (int i = 0; i < vs; i++)
				top = std::max(top, std::isfinite(out->mSampleVectors[0][i]) ? std::fabs(out->mSampleVectors[0][i]) : 1e9);
		}
		return top;
	};
	peak();
	TTTestAssertion("wavetable: sine up to 1", std::fabs(peak() - 1.0) < 0.01, count, errors);
	TTTestAssertion("wavetable: a negative size is refused", wave->setAttributeValue(TT("size"), -1000) != kTTErrNone, count, errors);
	TTTestAssertion("wavetable: ... and the sine stays", std::fabs(peak() - 1.0) < 0.01, count, errors);
	TTTestAssertion("wavetable: a new size still works after that", wave->setAttributeValue(TT("size"), 1024) == kTTErrNone, count, errors);
	peak();		// until it takes the new table
	TTTestAssertion("wavetable: ... with the sine drawn again", std::fabs(peak() - 1.0) < 0.01, count, errors);
	// "linear" reads between the samples: in a table of 64 a low sine moves in small steps; without it, in 64 stairs (0.1 high)
	wave->setAttributeValue(TT("size"), 64);
	wave->setAttributeValue(TT("frequency"), 100.0);
	peak();
	peak();
	auto step = [&]() {
		double top = 0, last = 0;
		for (int v = 0; v < 20; v++) {
			wave->process(*out);
			for (int i = 0; i < vs; i++) {
				if (v || i)
					top = std::max(top, std::fabs(out->mSampleVectors[0][i] - last));
				last = out->mSampleVectors[0][i];
			}
		}
		return top;
	};
	TTTestAssertion("wavetable: linear interpolation, no stairs", step() < 0.02, count, errors);
	TTTestAssertion("wavetable: ... and still up to 1", std::fabs(peak() - 1.0) < 0.01, count, errors);
	wave->setAttributeValue(TT("interpolation"), TT("none"));
	TTTestAssertion("wavetable: interpolation none keeps the stairs", step() > 0.05, count, errors);
	TTObjectRelease((TTObjectPtr*)&wave);

	// more outlets than groups: no channels for them
	TTAudioObjectPtr split = newObject("audio.split", 1);
	TTAudioSignalArrayPtr ins = NULL, outs = NULL;
	TTAudioSignalPtr wide = newSignal(3, vs), part[3] = {newSignal(1, vs), newSignal(1, vs), newSignal(1, vs)};
	TTObjectInstantiate(kTTSym_audiosignalarray, (TTObjectPtr*)&ins, 1);
	TTObjectInstantiate(kTTSym_audiosignalarray, (TTObjectPtr*)&outs, 3);
	ins->setSignal(0, wide);
	ins->numAudioSignals = 1;
	for (int i = 0; i < 3; i++)
		outs->setSignal(i, part[i]);
	outs->numAudioSignals = 3;
	for (int c = 0; c < 3; c++)
		for (int i = 0; i < vs; i++)
			wide->mSampleVectors[c][i] = c + 1;
	split->process(ins, outs);
	TTTestAssertion("split without groups: no channels", part[0]->getNumChannelsAsInt() == 0, count, errors);
	TTValue groups;
	groups.append(2);
	groups.append(1);
	split->setAttributeValue(TT("groups"), groups);
	split->process(ins, outs);
	TTTestAssertion("split 2 1: channels 1 2 | 3 | none", part[0]->getNumChannelsAsInt() == 2 && part[1]->getNumChannelsAsInt() == 1
		&& part[2]->getNumChannelsAsInt() == 0 && part[0]->mSampleVectors[1][0] == 2 && part[1]->mSampleVectors[0][0] == 3, count, errors);
	TTObjectRelease((TTObjectPtr*)&ins);
	TTObjectRelease((TTObjectPtr*)&outs);
	TTObjectRelease((TTObjectPtr*)&wide);
	for (int i = 0; i < 3; i++)
		TTObjectRelease((TTObjectPtr*)&part[i]);
	TTObjectRelease((TTObjectPtr*)&split);

	// 100000 x 100000 doubles do not fit 32 bits: an error, and the matrix can still be used
	TTMatrixPtr matrix = NULL;
	TTObjectInstantiate(kTTSym_matrix, (TTObjectPtr*)&matrix, kTTValNONE);
	TTValue big;
	big.append(100000);
	big.append(100000);
	TTTestAssertion("matrix: 100000 x 100000 is refused", matrix->setAttributeValue(kTTSym_dimensions, big) != kTTErrNone, count, errors);
	matrix->clear();
	TTObjectRelease((TTObjectPtr*)&matrix);

	TTObjectRelease((TTObjectPtr*)&in);
	TTObjectRelease((TTObjectPtr*)&out);
}

// Filters (2026-12-16). Their built-in tests in FilterLib/tests are empty (2012, "silence ruby noise"), and those of newer Jamoma compare with
// values "calculated from this filter itself". Here: the spectrum of the impulse response against the formulas of the textbooks.
typedef std::complex<double> Spectrum;
const double kFilterRate = 44100.0;

struct Setting { const char* name; double number; const char* symbol; };

// The spectra of all outputs of CLASS at the frequencies F; empty if the class does not exist or refuses a setting.
std::vector<std::vector<Spectrum>> spectra(const char* className, const std::vector<Setting>& settings, const std::vector<double>& f, int outputs = 1)
{
	std::vector<std::vector<Spectrum>> result;
	TTAudioObjectPtr	filter = NULL;
	const TTUInt16		vs = 64;
	const int			vectors = 512;

	if (TTObjectInstantiate(TT(className), (TTObjectPtr*)&filter, TTValue(1)) || !filter)
		return result;
	bool ok = true;
	filter->setAttributeValue(TT("sampleRate"), TTFloat64(kFilterRate));
	for (const Setting& s : settings)
		ok = ok && !(s.symbol ? filter->setAttributeValue(TT(s.name), TT(s.symbol)) : filter->setAttributeValue(TT(s.name), s.number));
	filter->sendMessage(TT("clear"));
	TTAudioSignalArrayPtr in = NULL, out = NULL;
	TTObjectInstantiate(kTTSym_audiosignalarray, (TTObjectPtr*)&in, 1);
	TTObjectInstantiate(kTTSym_audiosignalarray, (TTObjectPtr*)&out, outputs);
	in->allocAllWithVectorSize(vs);
	in->setMaxNumAudioSignals(1);
	out->setMaxNumAudioSignals(outputs);
	std::vector<TTAudioSignalPtr> signals;
	signals.push_back(newSignal(1, vs));
	in->setSignal(0, signals[0]);
	in->numAudioSignals = 1;
	for (int o = 0; o < outputs; o++) {
		signals.push_back(newSignal(1, vs));
		out->setSignal(o, signals.back());
	}
	out->numAudioSignals = outputs;
	result.assign(outputs, std::vector<Spectrum>(f.size(), 0.0));
	for (int v = 0; v < vectors && ok; v++) {
		for (int i = 0; i < vs; i++)
			signals[0]->mSampleVectors[0][i] = !v && !i ? 1.0 : 0.0;
		ok = !filter->process(in, out);
		for (int o = 0; o < outputs; o++)
			for (size_t k = 0; k < f.size(); k++)
				for (int i = 0; i < vs; i++)
					result[o][k] += signals[o + 1]->mSampleVectors[0][i] * std::polar(1.0, -2.0 * kTTPi * f[k] / kFilterRate * (v * vs + i));
	}
	for (TTAudioSignalPtr& s : signals)
		TTObjectRelease((TTObjectPtr*)&s);
	TTObjectRelease((TTObjectPtr*)&in);
	TTObjectRelease((TTObjectPtr*)&out);
	TTObjectRelease((TTObjectPtr*)&filter);
	if (!ok)
		result.clear();
	return result;
}

// Every filter that has a formula is compared with it at all frequencies; bilinear transform with prewarping, so r = tan(pi f/sr) / tan(pi fc/sr).
void filterTests(int& errors, int& count)
{
	TTTestLog("Filters against their formulas");
	const std::vector<double> f = {50, 200, 500, 900, 1000, 1500, 3000, 6000, 11025, 15000, 19000, 21500};
	auto check = [&](const std::string& what, bool ok) { TTTestAssertion(what.c_str(), ok, count, errors); };
	// the largest difference between the magnitudes and a formula; 1e9 if the filter gave nothing
	auto worst = [&](const std::vector<Spectrum>& h, const std::function<double(double)>& formula) {
		double d = h.size() == f.size() ? 0.0 : 1e9;
		for (size_t k = 0; k < h.size(); k++) {
			double e = std::abs(std::abs(h[k]) - formula(f[k]));
			d = e <= d ? d : std::isfinite(e) ? e : 1e9;
		}
		return d;
	};
	auto first = [&](const char* c, const std::vector<Setting>& settings) {
		auto h = spectra(c, settings, f);
		return h.empty() ? std::vector<Spectrum>() : h[0];
	};

	for (double fc : {300.0, 1000.0, 5000.0}) {
		const std::string at = " at " + std::to_string((int)fc) + " Hz";
		const std::vector<Setting> settings = {{"frequency", fc, NULL}};
		auto r = [fc](double x) { return tan(kTTPi * x / kFilterRate) / tan(kTTPi * fc / kFilterRate); };
		for (int n = 1; n <= 4; n++) {
			std::string order = std::to_string(n);
			check("lowpass.butterworth." + order + at, worst(first(("lowpass.butterworth." + order).c_str(), settings),
				[&](double x) { return 1.0 / sqrt(1.0 + pow(r(x), 2 * n)); }) < 1e-5);
			check("highpass.butterworth." + order + at, worst(first(("highpass.butterworth." + order).c_str(), settings),
				[&](double x) { return 1.0 / sqrt(1.0 + pow(r(x), -2 * n)); }) < 1e-5);
		}
		for (int n : {2, 4}) {
			std::string order = std::to_string(n);
			check("lowpass.linkwitzriley." + order + at, worst(first(("lowpass.linkwitzriley." + order).c_str(), settings),
				[&](double x) { return 1.0 / (1.0 + pow(r(x), n)); }) < 1e-5);
			check("highpass.linkwitzriley." + order + at, worst(first(("highpass.linkwitzriley." + order).c_str(), settings),
				[&](double x) { return 1.0 / (1.0 + pow(r(x), -n)); }) < 1e-5);
		}
		const double q = 5.0;
		auto band = [&](double x) {
			double w = kTTTwoPi * x / kFilterRate, c = 1.0 / tan(kTTPi * fc / q / kFilterRate);
			double e = c * (cos(w) - cos(kTTTwoPi * fc / kFilterRate)) / sin(w);
			return 1.0 / (1.0 + e * e);
		};
		const std::vector<Setting> withQ = {{"frequency", fc, NULL}, {"q", q, NULL}};
		check("bandpass.butterworth.2" + at, worst(first("bandpass.butterworth.2", withQ), [&](double x) { return sqrt(band(x)); }) < 1e-5);
		check("bandreject.butterworth.2" + at, worst(first("bandreject.butterworth.2", withQ), [&](double x) { return sqrt(1.0 - band(x)); }) < 1e-5);
	}

	for (const char* c : {"allpass", "allpass.1", "allpass.1a", "allpass.1b", "allpass.1c", "allpass.2a", "allpass.2b", "allpass.2c", "allpass.4a", "allpass.1a.cascade2"})
		check(std::string(c) + " lets every frequency through unchanged", worst(first(c, {}), [](double) { return 1.0; }) < 1e-4);

	// svf: it multiplied with the frequency in Hz (2010 to 2026) and gave only infinity. Formula: its own difference equations, z-transformed.
	for (double fc : {300.0, 1000.0, 3000.0})
		for (double resonance : {0.1, 1.0, 5.0}) {
			const double F = 2.0 * sin(kTTHalfPi * fc / kFilterRate), d = std::min(2.0 / F - F * 0.5, 2.0 * (1.0 - pow(resonance * 0.1, 0.25)));
			auto svf = [&](double x, int output) {
				// two passes per sample: s' = A(A s + b x) + b x, with s = (low, band)
				Spectrum z = std::polar(1.0, kTTTwoPi * x / kFilterRate);
				double a[2][2] = {{1.0, F}, {-F, 1.0 - F * d - F * F}}, b[2] = {0.0, F};
				double m[2][2], g[2];
				for (int i = 0; i < 2; i++) {
					g[i] = a[i][0] * b[0] + a[i][1] * b[1] + b[i];
					for (int k = 0; k < 2; k++)
						m[i][k] = a[i][0] * a[0][k] + a[i][1] * a[1][k];
				}
				Spectrum det = (z - m[0][0]) * (z - m[1][1]) - m[0][1] * m[1][0];
				Spectrum low = z * ((z - m[1][1]) * g[0] + m[0][1] * g[1]) / det, bandOut = z * (m[1][0] * g[0] + (z - m[0][0]) * g[1]) / det;
				return 0.5 * std::abs(output ? bandOut : low);
			};
			const std::string at = " at " + std::to_string((int)fc) + " Hz, resonance " + std::to_string(resonance);
			const std::vector<Setting> low = {{"mode", 0, "lowpass"}, {"frequency", fc, NULL}, {"resonance", resonance, NULL}};
			const std::vector<Setting> mid = {{"mode", 0, "bandpass"}, {"frequency", fc, NULL}, {"resonance", resonance, NULL}};
			check("svf lowpass" + at, worst(first("svf", low), [&](double x) { return svf(x, 0); }) < 1e-5);
			check("svf bandpass" + at, worst(first("svf", mid), [&](double x) { return svf(x, 1); }) < 1e-5);
		}
	for (double resonance : {10.0, 100.0})
		for (const char* mode : {"lowpass", "highpass", "bandpass", "notch", "peak"})
			check(std::string("svf ") + mode + " stays limited at resonance " + std::to_string((int)resonance),
				worst(first("svf", {{"mode", 0, mode}, {"frequency", 1000.0, NULL}, {"resonance", resonance, NULL}}), [](double) { return 0.0; }) < 1e3);
}

int finish(const char* name, void (*tests)(int&, int&))
{
	int errors = 0, count = 0;
	TTValue info;
	tests(errors, count);
	TTTestFinish(count, errors, info);
	delete TTDictionaryPtr(TTPtr(info));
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
	r |= finish("signal lists", signalListTests);
	r |= finish("control cords", controlCordTests);
	r |= finish("spat", spatTests);
	r |= finish("degrade", degradeTests);
	r |= finish("delay", delayTests);
	r |= finish("fft", fftTests);
	r |= finish("limits", limitTests);
	r |= finish("filters", filterTests);
	return finish("array", arrayTests) | r;
}
