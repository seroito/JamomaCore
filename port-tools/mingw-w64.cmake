# CMake toolchain for the local Windows test build with MinGW-w64 (Debian package mingw-w64) on Linux.
# It finds Windows-only compile and link errors before CI (e.g. a .def export of a removed symbol). It is not
# the CI compiler (MSVC): CI's Windows job stays the final check, and the binaries are not for Max.
#   port-tools/mingw_deps.sh build/local/mingw          # libxml2, PortMidi, libsndfile as in CI's vcpkg
#   cmake -S . -B build/local/bwin -DCMAKE_TOOLCHAIN_FILE=port-tools/mingw-w64.cmake \
#         -DJAMOMA057_MINGW_DEPS=build/local/mingw/install -DCMAKE_BUILD_TYPE=Release
#   cmake --build build/local/bwin -j8 -- -k
set(CMAKE_SYSTEM_NAME Windows)
set(CMAKE_SYSTEM_PROCESSOR x86_64)
set(CMAKE_C_COMPILER x86_64-w64-mingw32-gcc)
set(CMAKE_CXX_COMPILER x86_64-w64-mingw32-g++)
set(CMAKE_RC_COMPILER x86_64-w64-mingw32-windres)
set(CMAKE_FIND_ROOT_PATH /usr/x86_64-w64-mingw32 ${JAMOMA057_MINGW_DEPS})
# mingw_deps.sh builds libxml2 static; its headers need LIBXML_STATIC (vcpkg's static libxml2 sets it for CI)
set(CMAKE_C_FLAGS_INIT "-DLIBXML_STATIC")
set(CMAKE_CXX_FLAGS_INIT "-DLIBXML_STATIC")
set(CMAKE_FIND_ROOT_PATH_MODE_PROGRAM NEVER)
set(CMAKE_FIND_ROOT_PATH_MODE_LIBRARY ONLY)
set(CMAKE_FIND_ROOT_PATH_MODE_INCLUDE ONLY)
set(CMAKE_FIND_ROOT_PATH_MODE_PACKAGE ONLY)
