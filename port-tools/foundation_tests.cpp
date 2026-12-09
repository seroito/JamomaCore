// Runs the unit tests built into JamomaFoundation 0.5.7 without the Ruby binding.
// Each test class is instantiated and sent "test"; TTTestLog prints the assertions.
#include "TTFoundationAPI.h"
#include <cstdio>
extern void TTFoundationInit(const char* pathToBinaries);
int main(int argc, char** argv) {
    TTFoundationInit(argc > 1 ? argv[1] : NULL);
    // the test classes TTFoundationInit registers in 0.5.7 (Foundation/library/source/TTFoundation.cpp)
    const char* names[] = {"string.test", "symbol.test", "value.test", "interpolate.test", "nodelib.test"};
    int failedClasses = 0;
    for (const char* n : names) {
        TTObjectPtr o = NULL;
        TTErr err = TTObjectInstantiate(TT(n), &o, kTTValNONE);
        if (err || !o) { printf("=== %s: cannot instantiate (err %d)\n", n, (int)err); failedClasses++; continue; }

        TTValue none, info; err = o->sendMessage(TT("test"), none, info);
        printf("=== %s: %s\n", n, err ? "FAILED" : "passed");
        if (err) failedClasses++;
        TTObjectRelease(&o);
    }
    printf("TEST CLASSES FAILED: %d\n", failedClasses);
    return failedClasses ? 1 : 0;
}
