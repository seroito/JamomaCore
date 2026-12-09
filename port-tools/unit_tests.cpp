// Jamoma057: runs the unit tests built into the Jamoma libraries (the old builds ran them from Ruby).
//   jamoma057_unit_tests foundation|audiograph [--create|--messages] CLASS...
// Each CLASS is instantiated and sent the message "test"; with --create only instantiated (for classes the
// Max externals create by name: a missing one crashed Max at launch before the wrappers checked for it);
// with --messages also lists the message and attribute names, which the Max wrappers register as A_GIMME
// methods (port-tools/check_methods.py compares them with the methods Max calls itself). The assertions go to stderr (TTLogMessage),
// the class summary to stdout; port-tools/check_tests.cmake compares the failures with a known list.
#include "TTFoundationAPI.h"
#ifdef JAMOMA057_WITH_AUDIOGRAPH	// set by cmake/tests; port-tools/probe_linux.sh builds Foundation only
#include "TTAudioGraph.h"
#endif
#include <cstdio>
#include <cstring>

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

	int failedClasses = 0;
	int first = 2;
	bool listMessages = argc > 2 && !strcmp(argv[2], "--messages");
	bool createOnly = listMessages || (argc > 2 && !strcmp(argv[2], "--create"));
	if (createOnly)
		first = 3;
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
				printf("attribute %s %s\n", argv[i], name.c_str());
			}
		}
		if (createOnly) {
			printf("=== %s: created\n", argv[i]);
			TTObjectRelease(&o);
			continue;
		}
		TTValue none, info;
		err = o->sendMessage(TT("test"), none, info);
		printf("=== %s: %s\n", argv[i], err ? "FAILED" : "passed");
		if (err)
			failedClasses++;
		TTObjectRelease(&o);
	}
	printf("TEST CLASSES FAILED: %d\n=== RUNNER DONE\n", failedClasses);
	return failedClasses ? 1 : 0;
}
