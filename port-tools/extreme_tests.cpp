// Jamoma057: extreme numbers into every DSP class (idea: LitterPower tests/fuzz.py, 2026-12-16).
//   jamoma057_unit_tests audiograph --extremes [--sums] [--known FILE] [CLASS...]     Linux/macOS only (one process per value: a crash is a finding)
//   --sums prints a checksum of every output: run it with an old and a new build, and compare (is a fix silent for normal values?)
//   --dump ATTRIBUTE CLASS prints every sample (DUMP class attribute value, signal.channel, sample, input, output), "-" = nothing changed:
//   where exactly do two builds differ?
// For every class tagged "audio": a fresh object, one numeric attribute set to one extreme value, then a few vectors of
// a sine, silence and the constant 1. Reported: output that is not finite (NaN, infinity), a crash, a hang (10 s; 60 s with AddressSanitizer).
// Findings need a look: some infinities are mathematically right. Accepted ones: port-tools/known/extremes.known (ctest "extremes");
// an accepted one that does not occur any more is reported too.
#ifndef _WIN32
#include "TTDSP.h"
#include <cmath>
#include <cstdio>
#include <cstring>
#include <fstream>
#include <set>
#include <string>
#include <csignal>
#include <sys/wait.h>
#include <unistd.h>

static const double kValues[] = {-1e6, -1000., -1., -0.5, 0., 1e-12, 0.5, 1., 2., 1000., 1e6};
static const TTUInt16 kVec = 64, kSignals = 4;

static bool gSums = false;
static std::string gDump;
static std::set<std::string> gKnown;
#ifdef __SANITIZE_ADDRESS__
static const int kSeconds = 60;		// several times slower (65535 instances of "array")
#else
static const int kSeconds = 10;
#endif
static const int kFindings = 3;		// exit code of a class with findings; AddressSanitizer ends with 1

static TTAudioSignalPtr signal(TTUInt16 channels)
{
	TTAudioSignalPtr s = NULL;
	TTObjectInstantiate(kTTSym_audiosignal, (TTObjectPtr*)&s, channels);
	s->setAttributeValue(TT("numChannels"), channels);
	s->setAttributeValue(TT("vectorSize"), kVec);
	s->sendMessage(TT("alloc"));
	return s;
}

// what one class does; runs in a process of its own
static int tryClass(TTSymbol& name)
{
	int findings = 0;
	TTObjectPtr first = NULL;
	if (TTObjectInstantiate(name, &first, TTValue(1)) || !first || !dynamic_cast<TTAudioObject*>(first))
		return 0;
	// windows are defined for 0 ... 1 (the root of a negative number in kaiser)
	TTValue unit;
	TTBoolean onlyPositive = false;
	for (const char* tag : {"window"}) {
		TTGetRegisteredClassNamesForTags(unit, TT(tag));
		for (TTUInt32 i = 0; i < unit.getSize(); i++) {
			TTSymbol s;
			unit.get(i, s);
			onlyPositive |= s == name;
		}
	}
	TTValue names;
	first->getAttributeNames(names);
	for (TTUInt32 k = 0; k <= names.getSize(); k++) {		// the last round changes nothing: the class as it is created
		TTSymbol attribute("");
		TTAttributePtr a = NULL;
		if (k < names.getSize()) {
			names.get(k, attribute);
			if (attribute == TT("maxNumChannels") || attribute == TT("sampleRate") || first->findAttribute(attribute, &a) || !a)
				continue;
			if (a->type == kTypeSymbol || a->type == kTypeString || a->type == kTypeObject || a->type == kTypePointer)
				continue;
		}
		if (!gDump.empty() && gDump != (a ? attribute.c_str() : "-"))
			continue;
		for (double value : kValues) {
			// a process for every value: a crash or a hang does not hide the other values
			fflush(stdout);
			pid_t child = fork();
			if (child) {
				int status = 0;
				waitpid(child, &status, 0);
				char line[200];
				snprintf(line, sizeof(line), "%s %s %g", name.c_str(), a ? attribute.c_str() : "-", value);
				if (status && !gKnown.erase(line)) {
					if (WIFSIGNALED(status))
						printf("%s %s (signal %d)\n", WTERMSIG(status) == SIGALRM ? "HANGS" : "CRASH", line, WTERMSIG(status));
					else if (WEXITSTATUS(status) == kFindings)
						printf("NOT FINITE %s\n", line);
					else
						printf("CRASH %s (exit %d)\n", line, WEXITSTATUS(status));
					findings++;
				}
				if (!a)
					break;
				continue;
			}
			alarm(kSeconds);
			TTObjectPtr o = NULL;
			TTObjectInstantiate(name, &o, TTValue(1));
			TTAudioObject* audio = dynamic_cast<TTAudioObject*>(o);
			fprintf(stderr, "@ %s %s %g\n", name.c_str(), attribute.c_str(), value);		// where a crash happened
			if (a)
				o->setAttributeValue(attribute, value);
			// four signals each way: some classes have two inputs or outputs (zerocross, hilbert.9, gear.2D)
			TTAudioSignalArrayPtr ins = NULL, outs = NULL;
			TTAudioSignalPtr in[kSignals], out[kSignals];
			TTObjectInstantiate(kTTSym_audiosignalarray, (TTObjectPtr*)&ins, kSignals);
			TTObjectInstantiate(kTTSym_audiosignalarray, (TTObjectPtr*)&outs, kSignals);
			for (int n = 0; n < kSignals; n++) {
				ins->setSignal(n, in[n] = signal(1));
				outs->setSignal(n, out[n] = signal(2));		// zerocross writes two channels
			}
			ins->numAudioSignals = outs->numAudioSignals = kSignals;
			int bad = -1;
			unsigned long long sum = 1469598103934665603ULL;
			for (int v = 0; v < 60 && bad < 0; v++) {
				for (int n = 0; n < kSignals; n++)
				for (int i = 0; i < kVec; i++) {
					double x = v < 4 ? 0.9 * std::sin((v * kVec + i) * 0.1) : v < 8 ? 0. : 1.;
					in[n]->mSampleVectors[0][i] = onlyPositive ? std::fabs(x) : x;
				}
				for (int n = 0; n < kSignals; n++)
					out[n]->clear();
				audio->process(ins, outs);
				for (int n = 0; n < kSignals; n++)
					for (int c = 0; c < out[n]->getNumChannelsAsInt(); c++)
						for (int i = 0; i < out[n]->getVectorSizeAsInt() && bad < 0; i++)		// resample and staircase shorten the vector
							if (!std::isfinite(out[n]->mSampleVectors[c][i]))
								bad = v;
							else {
								unsigned long long bits;
								memcpy(&bits, &out[n]->mSampleVectors[c][i], sizeof(bits));
								sum = (sum ^ bits) * 1099511628211ULL;
								if (!gDump.empty())
									printf("DUMP %s %s %g %d.%d %d %.17g %.17g\n", name.c_str(), gDump.c_str(), value, n, c, v * kVec + i,
										   in[n]->mSampleVectors[0][i], out[n]->mSampleVectors[c][i]);
							}
			}
			if (gSums) {
				printf("SUM %s %s %g %s%016llx\n", name.c_str(), a ? attribute.c_str() : "-", value, bad >= 0 ? "not finite " : "", sum);
				fflush(stdout);
			}
			for (int n = 0; n < kSignals; n++) {
				TTObjectRelease((TTObjectPtr*)&in[n]);
				TTObjectRelease((TTObjectPtr*)&out[n]);
			}
			TTObjectRelease((TTObjectPtr*)&ins);
			TTObjectRelease((TTObjectPtr*)&outs);
			TTObjectRelease(&o);
			fflush(stdout);
			_exit(bad >= 0 ? kFindings : 0);
		}
	}
	TTObjectRelease(&first);
	for (const std::string& line : gKnown)
		if (!line.compare(0, strlen(name.c_str()) + 1, std::string(name.c_str()) + " ")) {
			printf("KNOWN, BUT GONE %s (update the list)\n", line.c_str());
			findings++;
		}
	return findings;
}

int extremeTests(int argc, char** argv)
{
	if (argc && !strcmp(argv[0], "--sums")) {
		gSums = true;
		argc--, argv++;
	}
	if (argc == 3 && !strcmp(argv[0], "--dump")) {
		gDump = argv[1];
		argc -= 2, argv += 2;
	}
	if (argc > 1 && !strcmp(argv[0], "--known")) {
		std::ifstream file(argv[1]);
		if (!file) {
			printf("cannot read %s\n", argv[1]);
			return 2;
		}
		for (std::string line; std::getline(file, line);)
			if (!line.empty() && line[0] != '#')
				gKnown.insert(line);
		argc -= 2, argv += 2;
	}
	for (int i = 0; i < argc; i++)
		if (argv[i][0] == '-') {
			printf("unknown option %s\n", argv[i]);
			return 2;
		}
	TTValue names;
	if (argc)
		for (int i = 0; i < argc; i++)
			names.append(TT(argv[i]));
	else
		TTGetRegisteredClassNamesForTags(names, TT("audio"));
	int bad = 0;
	for (TTUInt32 i = 0; i < names.getSize(); i++) {
		TTSymbol name;
		names.get(i, name);
		if (name == TT("audio.object"))
			continue;		// needs the wrapped class as argument; the classes themselves are all here
		fflush(stdout);
		pid_t child = fork();
		if (!child) {
			int n = tryClass(name);
			fflush(stdout);
			_exit(n ? kFindings : 0);
		}
		int status = 0;
		waitpid(child, &status, 0);
		if (WIFSIGNALED(status))
			printf("%s %s (signal %d)\n", WTERMSIG(status) == SIGALRM ? "HANGS" : "CRASH", name.c_str(), WTERMSIG(status));
		else if (WEXITSTATUS(status) && WEXITSTATUS(status) != kFindings)
			printf("CRASH %s (exit %d)\n", name.c_str(), WEXITSTATUS(status));
		bad += status != 0;
	}
	printf("%d classes, %d with findings\n=== EXTREMES DONE\n", (int)names.getSize(), bad);
	return bad ? 1 : 0;
}
#endif
