// Jamoma057: extreme numbers into every DSP class (idea: LitterPower tests/fuzz.py, 2026-12-16).
//   jamoma057_unit_tests audiograph --extremes [CLASS...]     Linux/macOS only (one process per class: a crash is a finding)
// For every class tagged "audio": a fresh object, one numeric attribute set to one extreme value, then a few vectors of
// a sine, silence and the constant 1. Reported: output that is not finite (NaN, infinity), a crash, a hang (20 s).
// Findings need a look: some infinities are mathematically right. Accepted ones: port-tools/known/extremes.known.
#ifndef _WIN32
#include "TTDSP.h"
#include <cmath>
#include <cstdio>
#include <cstring>
#include <string>
#include <csignal>
#include <sys/wait.h>
#include <unistd.h>

static const double kValues[] = {-1e6, -1000., -1., -0.5, 0., 1e-12, 0.5, 1., 2., 1000., 1e6};
static const TTUInt16 kVec = 64;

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
		for (double value : kValues) {
			TTObjectPtr o = NULL;
			TTObjectInstantiate(name, &o, TTValue(1));
			TTAudioObject* audio = dynamic_cast<TTAudioObject*>(o);
			fprintf(stderr, "@ %s %s %g\n", name.c_str(), attribute.c_str(), value);		// where a crash happened
			if (a)
				o->setAttributeValue(attribute, value);
			TTAudioSignalPtr in = signal(1), out = signal(1);
			int bad = -1;
			for (int v = 0; v < 12 && bad < 0; v++) {
				for (int i = 0; i < kVec; i++)
					in->mSampleVectors[0][i] = v < 4 ? 0.9 * std::sin((v * kVec + i) * 0.1) : v < 8 ? 0. : 1.;
				audio->process(in, out);
				for (int i = 0; i < kVec && bad < 0; i++)
					if (!std::isfinite(out->mSampleVectors[0][i]))
						bad = v;
			}
			if (bad >= 0) {
				printf("NOT FINITE %s %s %g (vector %d)\n", name.c_str(), a ? attribute.c_str() : "-", value, bad);
				findings++;
			}
			TTObjectRelease((TTObjectPtr*)&in);
			TTObjectRelease((TTObjectPtr*)&out);
			TTObjectRelease(&o);
			if (!a)
				break;
		}
	}
	TTObjectRelease(&first);
	return findings;
}

int extremeTests(int argc, char** argv)
{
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
		fflush(stdout);
		pid_t child = fork();
		if (!child) {
			alarm(20);
			int n = tryClass(name);
			fflush(stdout);
			_exit(n ? 1 : 0);
		}
		int status = 0;
		waitpid(child, &status, 0);
		if (WIFSIGNALED(status))
			printf("%s %s (signal %d)\n", WTERMSIG(status) == SIGALRM ? "HANGS" : "CRASH", name.c_str(), WTERMSIG(status));
		else if (WEXITSTATUS(status) > 1)
			printf("CRASH %s (exit %d)\n", name.c_str(), WEXITSTATUS(status));
		bad += status != 0;
	}
	printf("%d classes, %d with findings\n=== EXTREMES DONE\n", (int)names.getSize(), bad);
	return bad ? 1 : 0;
}
#endif
