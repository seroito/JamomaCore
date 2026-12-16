# Helpers shared by the Jamoma057 targets.

# Platform defines as the old projects set them (Foundation/library/includes/TTBase.h sniffs the rest).
if(WIN32)
	set(JAMOMA057_PLATFORM_DEFINES TT_PLATFORM_WIN WIN_VERSION WIN32 _WINDOWS _CRT_SECURE_NO_WARNINGS
		_CRT_NONSTDC_NO_DEPRECATE _SCL_SECURE_NO_WARNINGS _USE_MATH_DEFINES NOMINMAX)
elseif(APPLE)
	set(JAMOMA057_PLATFORM_DEFINES TT_PLATFORM_MAC)
else()
	set(JAMOMA057_PLATFORM_DEFINES TT_PLATFORM_LINUX)
endif()

# Compiler options for old code: no warnings as errors, permissive MSVC, exceptions on.
option(JAMOMA057_FORMAT_CHECK "Linux only: check post/error/TTLog format strings with Windows types (port-tools/fmtcheck.h); compile only" OFF)
option(JAMOMA057_WARNING_AUDIT "Linux only: compile with the warnings that point at bugs (build with -O2) instead of -w" OFF)
function(jamoma057_old_code_options target)
	target_compile_definitions(${target} PRIVATE ${JAMOMA057_PLATFORM_DEFINES})
	if(MSVC)
		target_compile_options(${target} PRIVATE /EHsc /permissive /bigobj /W1 /utf-8
			/we4700)		# a variable used before it is set: an error (from LitterPower, 2026-12-16)
	elseif(MINGW)
		# Local Windows test build (port-tools/mingw-w64.cmake): as lenient as MSVC's /permissive (e.g. TTRound
		# used before its declaration in TTLimits.h), and Windows header names in any case (port-tools/mingw-stubs).
		target_compile_options(${target} PRIVATE -w -fpermissive -Wno-narrowing)
		target_include_directories(${target} PRIVATE "${PROJECT_SOURCE_DIR}/port-tools/mingw-stubs")
	elseif(JAMOMA057_FORMAT_CHECK)
		# Format-string check build (port-tools/fmtcheck.h): only format warnings, as errors, with Windows types.
		target_compile_options(${target} PRIVATE -include "${PROJECT_SOURCE_DIR}/port-tools/fmtcheck.h"
			-Wformat -Wformat-security -Werror=format -Wno-error=format-truncation -Wno-format-zero-length
			# Also errors (from LitterPower, 2026-12-16): statements without effect, variables used before they are set
			# (the second needs an optimized build, as CI and build/local/bfmt have)
			-Werror=unused-value -Werror=uninitialized -Werror=maybe-uninitialized)
	elseif(JAMOMA057_WARNING_AUDIT)
		# Warning audit (local, with -O2 for the flow analysis): the warnings that point at bugs, not at old style.
		target_compile_options(${target} PRIVATE -Wreturn-type -Wuninitialized -Wmaybe-uninitialized
			-Warray-bounds -Wstringop-overflow -Wformat-overflow -Wrestrict -Wsizeof-pointer-memaccess
			-Wsizeof-array-argument -Wint-to-pointer-cast -Wpointer-to-int-cast -Wnonnull -Waddress
			-Wbool-compare -Wtautological-compare -Wlogical-not-parentheses -Wmemset-elt-size -Wfree-nonheap-object
			-Wunused-value -Wstrict-overflow=1 -Wdangling-pointer -Wuse-after-free -Wvla-larger-than=65536)
	else()
		target_compile_options(${target} PRIVATE -w)
	endif()
endfunction()

# Read the 'sources:' list of an old Jamoma .yml file (relative to the yml's folder) into OUT_VAR.
function(jamoma057_yml_sources yml out_var)
	set_property(DIRECTORY APPEND PROPERTY CMAKE_CONFIGURE_DEPENDS "${yml}")	# a new source file in the .yml is noticed
	file(STRINGS "${yml}" lines)
	get_filename_component(dir "${yml}" DIRECTORY)
	set(in_sources FALSE)
	set(result "")
	foreach(line IN LISTS lines)
		if(line MATCHES "^sources:")
			set(in_sources TRUE)
		elseif(line MATCHES "^[A-Za-z_]+:")
			set(in_sources FALSE)
		elseif(in_sources AND line MATCHES "^[ \t]*-[ \t]*\"?([^\" \t#]+)")
			set(path "${CMAKE_MATCH_1}")
			# The ymls of the Modular externals assume the old umbrella layout (Core/ beside Modules/):
			# ../../../../../Core/X is X in this repository.
			if(path MATCHES "^(\\.\\./)+Core/(.*)$")
				list(APPEND result "${PROJECT_SOURCE_DIR}/${CMAKE_MATCH_2}")
			else()
				list(APPEND result "${dir}/${path}")
			endif()
		endif()
	endforeach()
	set(${out_var} "${result}" PARENT_SCOPE)
endfunction()

# Unresolved symbols are link errors on Windows; make them errors on Linux too (for libraries that do not
# get symbols from the Max host).
function(jamoma057_strict_link target)
	if(CMAKE_SYSTEM_NAME STREQUAL "Linux")
		target_link_options(${target} PRIVATE "LINKER:--no-undefined")
	endif()
endfunction()

# Read the 'defines:' list of an old Jamoma .yml file into OUT_VAR.
function(jamoma057_yml_defines yml out_var)
	file(STRINGS "${yml}" lines)
	set(in_defines FALSE)
	set(result "")
	foreach(line IN LISTS lines)
		if(line MATCHES "^defines:")
			set(in_defines TRUE)
		elseif(line MATCHES "^[A-Za-z_]+:")
			set(in_defines FALSE)
		elseif(in_defines AND line MATCHES "^[ \t]*-[ \t]*\"?([^\" \t#]+)")
			list(APPEND result "${CMAKE_MATCH_1}")
		endif()
	endforeach()
	set(${out_var} "${result}" PARENT_SCOPE)
endfunction()
