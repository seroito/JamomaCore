/*
 * Jamoma Foundation
 * Copyright © 2008, Timothy Place
 *
 * License: This code is licensed under the terms of the "New BSD License"
 * http://creativecommons.org/licenses/BSD/
 */

#include "TTFoundation.h"
#include "TTSymbolTable.h"
#include "TTEnvironment.h"
#include "TTSymbolCache.h"
#include "TTValueCache.h"
#include "TTCallback.h"

// Nodelib currently requires Boost Regex, which we don't have on the iOS
#ifndef TT_PLATFORM_IOS
#include "TTNodeLib.h"
#include "TTPath.h"
#endif

// Unit Tests
#include "TTMatrix.h"
#include "TTMatrixArray.h"
#include "TTInterpolate.test.h"
#include "TTString.test.h"
#include "TTSymbol.test.h"
#include "TTValue.test.h"
// Nodelib currently requires Boost Regex, which we don't have on the iOS
#ifndef TT_PLATFORM_IOS
#include "TTNodeLib.test.h"
#endif

#ifdef TT_PLATFORM_MAC
#include <dlfcn.h>
#elif TT_PLATFORM_LINUX
#include <dlfcn.h>
#elif TT_PLATFORM_WIN
#include <ShlObj.h>
#endif

#ifdef TT_PLATFORM_MAC
//#include <Carbon/Carbon.h>
#define __COREFOUNDATION_CFMESSAGEPORT__ 1
#include <CoreFoundation/CFBundle.h> 
#endif


static bool		TTFoundationHasInitialized = false;
static TTString	TTFoundationBinaryPath = "";

void		TTFoundationLoadExternalClasses();
TTErr		TTFoundationLoadExternalClassesFromFolder(const TTString& fullpath);
TTObjectPtr	TTFoundationInstantiateInternalClass(TTSymbol& className, TTValue& arguments);


/****************************************************************************************************/
void TTFoundationInit(const char* pathToBinaries)
{
	if (!TTFoundationHasInitialized) {
		TTFoundationHasInitialized = true;

		if (pathToBinaries)
			TTFoundationBinaryPath = pathToBinaries;

		for (int i=0; i<kNumTTDataTypes; i++)
			TTDataInfo::addDataInfoForType(TTDataType(i));

// Regex requires Boost libraries, not available for iOS for the time-being
#ifndef DISABLE_NODELIB
		TTNodeLibInit();
#endif

		ttEnvironment = new TTEnvironment;

		TTValueCacheInit();
// Regex requires Boost libraries, not available for iOS for the time-being
//#ifndef DISABLE_NODELIB
//		TTAddressCacheInit();
//#endif
		
#ifdef TT_DEBUG
		TTLogMessage("JamomaFoundation (TT_DEBUG) -- Version %s", TTFOUNDATION_VERSION_STRING);
		ttEnvironment->mDebugBasic = true;
#else
		TTLogMessage("JamomaFoundation -- Version %s", TTFOUNDATION_VERSION_STRING);
#endif
		if (pathToBinaries)
			TTLogMessage("-- Path %s\n", pathToBinaries);
		else
			TTLogMessage("\n");

		// register classes -- both internal and external
		TTCallback::registerClass();
		TTMatrix::registerClass();
		TTMatrixArray::registerClass();
		TTStringTest::registerClass();
		TTSymbolTest::registerClass();
		TTValueTest::registerClass();
		TTInterpolateTest::registerClass();
// Regex requires Boost libraries, not available for iOS for the time-being
#ifndef DISABLE_NODELIB
		TTNodeLibTest::registerClass();
#endif

		TTFoundationLoadExternalClasses();
	}
}


void TTFoundationShutdown();
void TTFoundationShutdown()
{
	// FIXME: How do we call this (i.e. TTDSPShutdown()?) -- do we need to setup an observer of some sort on the environment class?
	// TODO: we need to free singletons like the environment here!
}


/****************************************************************************************************/

// Jamoma057: extensions are loaded from one folder only: the folder given to TTFoundationInit(), else the
// folder this library itself was loaded from (support/ in the Max package Jamoma057). 0.5.7 looked in
// system-wide places (Program Files\Common Files\Jamoma\Extensions, /usr/local/jamoma/extensions, ...),
// which a Max package does not install to and which could hold another Jamoma version's extensions.
static TTString TTFoundationOwnFolder()
{
	TTString folder;
#ifdef TT_PLATFORM_WIN
	HMODULE	module = NULL;
	char	modulePath[4096];

	if (GetModuleHandleExA(GET_MODULE_HANDLE_EX_FLAG_FROM_ADDRESS | GET_MODULE_HANDLE_EX_FLAG_UNCHANGED_REFCOUNT,
						   (LPCSTR)&TTFoundationOwnFolder, &module)
		&& GetModuleFileNameA(module, modulePath, sizeof(modulePath)) > 0) {
		modulePath[sizeof(modulePath) - 1] = 0;
		char* s = strrchr(modulePath, '\\');
		if (s)
			*s = 0;
		folder = modulePath;
	}
#else
	Dl_info info;

	if (dladdr((void*)&TTFoundationOwnFolder, &info) && info.dli_fname) {
		const char* s = strrchr(info.dli_fname, '/');
		if (s)
			folder = std::string(info.dli_fname, s - info.dli_fname);
	}
#endif
	return folder;
}


void TTFoundationLoadExternalClasses()
{
	TTString folder = TTFoundationBinaryPath.empty() ? TTFoundationOwnFolder() : TTFoundationBinaryPath;

	if (folder.empty())
		TTLogMessage("Jamoma057: cannot find the folder of the extensions\n");
	else if (TTFoundationLoadExternalClassesFromFolder(folder))
		TTLogMessage("Jamoma057: cannot list the extensions folder %s\n", folder.c_str());
}



TTErr TTFoundationLoadExternalClassesFromFolder(const TTString& fullpath)
{
#if defined(TT_PLATFORM_MAC) || defined(TT_PLATFORM_LINUX) || defined(TT_PLATFORM_WIN)
 	TTExtensionInitializationMethod	initializer;
	TTString						initializerFunctionName;
	TTErr							err;
	TTPath							path(fullpath);
	TTString						extensionFilename;
	TTString						extensionFileExtension;
    TTPathVector					paths;
    TTPathIter						i;

	err = path.getDirectoryListing(paths);
    if (!err) {
        for (i = paths.begin(); i != paths.end(); ++i) {
            TTPath							aPath = *i;
            TTString						aPathString;
            void*							handle = NULL;
 
            aPath.getString(aPathString);
//            cout << "EXTENSION: " << aPathString << endl;

			// make sure the files have the correct extension before trying to load them
			aPath.getExtension(extensionFileExtension);
#ifdef TT_PLATFORM_LINUX
			if (extensionFileExtension != ".ttso")
#elif defined(TT_PLATFORM_MAC)
			if (extensionFileExtension != ".ttdylib")
#elif defined(TT_PLATFORM_WIN)
			if (extensionFileExtension != ".ttdll")
#endif
				continue;

#ifdef TT_PLATFORM_WIN
			// Jamoma057: also resolve the extension's own dependencies from its folder
			handle = LoadLibraryExA(aPathString.c_str(), NULL, LOAD_WITH_ALTERED_SEARCH_PATH);
#else
            handle = dlopen(aPathString.c_str(), RTLD_LAZY);
#endif
//            cout << "HANDLE: " << handle << endl;
            if (!handle) {
                TTLogMessage("Jamoma057: cannot load the extension %s\n", aPathString.c_str());
                continue;
            }

            // TODO: assert -- or at least do a log post -- if handle is NULL
			aPath.getStem(extensionFilename);
			initializerFunctionName = "TTLoadJamomaExtension_";
			initializerFunctionName += extensionFilename;
#ifdef TT_PLATFORM_WIN
			initializer = (TTExtensionInitializationMethod)GetProcAddress((HMODULE)handle, initializerFunctionName.c_str());
#else
            initializer = (TTExtensionInitializationMethod)dlsym(handle, initializerFunctionName.c_str());
#endif
            if (initializer)
                err = initializer();
        }
    }
	else
		return err;
#endif
// No dynamic loading on iOS
	return kTTErrNone;
}

