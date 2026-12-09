# The Max SDK (submodule max-sdk-base, same commit as the suite fork's): headers and, on Windows, the x64
# import libraries MaxAPI.lib and MaxAudio.lib. On Linux the Max API is only compiled against (no Max there).
set(C74 "${PROJECT_SOURCE_DIR}/max-sdk-base/c74support")
if(NOT EXISTS "${C74}/max-includes/ext.h")
	message(FATAL_ERROR "Max SDK missing: git submodule update --init max-sdk-base")
endif()
add_library(jamoma057_maxsdk INTERFACE)
target_include_directories(jamoma057_maxsdk INTERFACE "${C74}/max-includes" "${C74}/msp-includes"
	"${C74}/jit-includes" "${PROJECT_SOURCE_DIR}/Shared/max")
if(WIN32)
	target_link_libraries(jamoma057_maxsdk INTERFACE
		"${C74}/max-includes/x64/MaxAPI.lib" "${C74}/msp-includes/x64/MaxAudio.lib"
		"${C74}/jit-includes/x64/jitlib.lib")	# TTClassWrapperMax.cpp has a Jitter part
endif()
if(CMAKE_SYSTEM_NAME STREQUAL "Linux")
	# Compile check only: stand-ins for Carbon.h, mach/*.h and include-name case fixes (port-tools/stubs).
	target_include_directories(jamoma057_maxsdk INTERFACE "${PROJECT_SOURCE_DIR}/port-tools/stubs")
endif()
target_compile_definitions(jamoma057_maxsdk INTERFACE C74_NO_DEPRECATION)
set(JAMOMA057_C74 "${C74}" PARENT_SCOPE)
