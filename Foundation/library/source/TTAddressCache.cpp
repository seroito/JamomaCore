/* 
 * TTBlue Class for caching common address for speed
 * Copyright © 2011, Théo de la Hogue
 * 
 * License: This code is licensed under the terms of the "New BSD License"
 * http://creativecommons.org/licenses/BSD/
 */

#ifndef DISABLE_NODELIB

#include "TTAddressCache.h"


// Jamoma057: gTTAddressTable and kTTAdrsEmpty/Root/Zero are defined at the end of TTSymbolCache.cpp.
// They need gTTSymbolTable, and C++ guarantees the order of initialisation only within one file; the old
// Xcode build only worked because of its file order (a 64-bit Linux build linked alphabetically crashed
// at load in TTSymbolTable::lookup).

#endif
