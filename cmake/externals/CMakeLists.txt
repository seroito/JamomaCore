# The Max externals the ag.granular.suite and Jamoma 0.5.7's own modules need (port-notes/research.md §2):
# externals/<name>.mxe64 in the package on Windows. On Linux only a compile check (Max symbols unresolved).
# Sources and defines come from each object's old .yml; commonsyms comes from the current SDK.
set(JAMOMA057_EXTERNALS_DIR "${JAMOMA057_PACKAGE_DIR}/externals")

function(jamoma057_max_external maxname yml)
	cmake_parse_arguments(X "" "" "LIBS" ${ARGN})
	jamoma057_yml_sources("${PROJECT_SOURCE_DIR}/${yml}" sources)
	jamoma057_yml_defines("${PROJECT_SOURCE_DIR}/${yml}" defines)
	list(FILTER sources EXCLUDE REGEX "commonsyms\\.cpp$")
	list(APPEND sources "${JAMOMA057_C74}/max-includes/common/commonsyms.c")
	get_filename_component(dir "${PROJECT_SOURCE_DIR}/${yml}" DIRECTORY)

	# CMake target names cannot hold ~ or ≈; the file keeps the Max name.
	string(REPLACE "~" "_tilde" target "${maxname}")
	string(REPLACE "≈" "_approx" target "${target}")
	add_library(${target} MODULE ${sources})
	target_include_directories(${target} PRIVATE "${dir}")
	target_compile_definitions(${target} PRIVATE ${defines})
	target_link_libraries(${target} PRIVATE ${X_LIBS})
	jamoma057_old_code_options(${target})
	set_target_properties(${target} PROPERTIES PREFIX "" OUTPUT_NAME "${maxname}")
	if(WIN32)
		set_target_properties(${target} PROPERTIES SUFFIX ".mxe64")
		foreach(cfg "" _DEBUG _RELEASE _RELWITHDEBINFO _MINSIZEREL)
			set_target_properties(${target} PROPERTIES LIBRARY_OUTPUT_DIRECTORY${cfg} "${JAMOMA057_EXTERNALS_DIR}")
		endforeach()
	else()
		foreach(cfg "" _DEBUG _RELEASE _RELWITHDEBINFO _MINSIZEREL)
			set_target_properties(${target} PROPERTIES LIBRARY_OUTPUT_DIRECTORY${cfg}
				"${CMAKE_BINARY_DIR}/compile-check-externals")
		endforeach()
	endif()
endfunction()

set(MX Modular/implementations/MaxMSP)
foreach(o hub parameter message return oscroute in in~ out out~ init remote ui meter~ cuemanager textslider
		route pass stats loader)
	jamoma057_max_external(jcom.${o} ${MX}/jcom.${o}/jcom.${o}.yml LIBS Jamoma057Modular)
endforeach()

jamoma057_max_external(jcom.limiter~ DSP/implementations/MaxMSP/jcom.limiter~/jcom.limiter~.yml
	LIBS Jamoma057DSP jamoma057_maxsdk)

set(AX AudioGraph/implementations/MaxMSP)
foreach(o gain info limiter offset pack unpack)
	jamoma057_max_external(jcom.${o}≈ "${AX}/jcom.${o}≈/jcom.${o}≈.yml" LIBS Jamoma057AudioGraph jamoma057_maxsdk)
	string(REPLACE "≈" "_approx" t "jcom.${o}≈")
	target_include_directories(${t} PRIVATE "${PROJECT_SOURCE_DIR}/${AX}")
endforeach()

# jcom.loader loads the Jamoma057 libraries when Max starts: Max runs what is in a package's extensions/.
if(WIN32)
	foreach(cfg "" _DEBUG _RELEASE _RELWITHDEBINFO _MINSIZEREL)
		set_target_properties(jcom.loader PROPERTIES LIBRARY_OUTPUT_DIRECTORY${cfg} "${JAMOMA057_PACKAGE_DIR}/extensions")
	endforeach()
endif()

# jcom.hub stores presets as XML (jcom.hub.presets.cpp). Windows: vcpkg, triplet x64-windows-static-md, so
# libxml2 is linked into jcom.hub.mxe64 (no extra DLL in the package). Linux: the system's libxml2.
find_package(LibXml2 REQUIRED)
target_link_libraries(jcom.hub PRIVATE LibXml2::LibXml2)
