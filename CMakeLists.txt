# Jamoma057: Jamoma 0.5.7 (Core a3a4e3a2 + Modular 99c36245) for 64-bit Max 9.
# Replaces the old Ruby/yml, Xcode and Visual Studio builds; the source lists come from the .yml files.
#
#   cmake -S . -B build [-DJAMOMA057_MAX=OFF]
#   cmake --build build --config Release
#   ctest --test-dir build -C Release          # Foundation's built-in unit tests
#
# The Max package is assembled in build/package/Jamoma057 (support/ = shared libraries and extensions).
# Platforms: Windows x64 (MSVC) and Linux (only for the libraries and their unit tests). macOS later, when
# the user asks for it (user, 2026-12-09).

cmake_minimum_required(VERSION 3.21)
project(Jamoma057 LANGUAGES C CXX)

set(CMAKE_CXX_STANDARD 14)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)
set(CMAKE_POSITION_INDEPENDENT_CODE ON)

# One C runtime for every binary (shared libraries pass std types across the boundary): /MD on Windows.
set(CMAKE_MSVC_RUNTIME_LIBRARY "MultiThreaded$<$<CONFIG:Debug>:Debug>DLL")

set(JAMOMA057_PACKAGE_DIR "${CMAKE_BINARY_DIR}/package/Jamoma057" CACHE PATH "Where the Max package is assembled")
set(JAMOMA057_SUPPORT_DIR "${JAMOMA057_PACKAGE_DIR}/support")
# Mark the package folder as ours from the start: port-tools/make_package.py rebuilds only a folder whose
# package-info.json carries "name": "Jamoma057" (it then writes the full file).
if(NOT EXISTS "${JAMOMA057_PACKAGE_DIR}/package-info.json")
	file(WRITE "${JAMOMA057_PACKAGE_DIR}/package-info.json" "{\n\t\"name\": \"Jamoma057\"\n}\n")
endif()
foreach(cfg "" _DEBUG _RELEASE _RELWITHDEBINFO _MINSIZEREL)
	set(CMAKE_RUNTIME_OUTPUT_DIRECTORY${cfg} "${JAMOMA057_SUPPORT_DIR}")
	set(CMAKE_LIBRARY_OUTPUT_DIRECTORY${cfg} "${JAMOMA057_SUPPORT_DIR}")
	set(CMAKE_ARCHIVE_OUTPUT_DIRECTORY${cfg} "${CMAKE_BINARY_DIR}/lib")
endforeach()

include(cmake/Jamoma057.cmake)


enable_testing()
add_subdirectory(cmake/Foundation)
add_subdirectory(cmake/DSP)
add_subdirectory(cmake/Graph)
add_subdirectory(cmake/AudioGraph)
add_subdirectory(cmake/MaxSDK)
add_subdirectory(cmake/Modular)
add_subdirectory(cmake/extensions)
# The Max externals (need libxml2 for jcom.hub; on Windows from vcpkg, see the CI workflow).
option(JAMOMA057_EXTERNALS "Build the Max externals" ON)
if(JAMOMA057_EXTERNALS)
	add_subdirectory(cmake/externals)
endif()
add_subdirectory(cmake/tests)
