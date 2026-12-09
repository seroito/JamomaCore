// Jamoma057: runs the unit tests built into the Jamoma libraries (the old builds ran them from Ruby).
//   jamoma057_unit_tests foundation|audiograph CLASS...
// Each CLASS is instantiated and sent the message "test". The assertions go to stderr (TTLogMessage),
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
	for (int i = 2; i < argc; i++) {
		TTObjectPtr o = NULL;
		TTErr err = TTObjectInstantiate(TT(argv[i]), &o, kTTValNONE);
		if (err || !o) {
			printf("=== %s: cannot instantiate (err %d)\n", argv[i], (int)err);
			failedClasses++;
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
