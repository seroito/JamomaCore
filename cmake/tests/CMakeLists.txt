# Runs the unit tests built into the libraries (port-tools/unit_tests.cpp; the old builds ran them from Ruby).
# Allowed failures: port-tools/unit_tests.known (empty since 2026-12-09).
add_executable(jamoma057_unit_tests "${PROJECT_SOURCE_DIR}/port-tools/unit_tests.cpp")
target_link_libraries(jamoma057_unit_tests PRIVATE Jamoma057AudioGraph)
target_compile_definitions(jamoma057_unit_tests PRIVATE JAMOMA057_WITH_AUDIOGRAPH)
jamoma057_old_code_options(jamoma057_unit_tests)
if(NOT WIN32 AND NOT APPLE)
	set_target_properties(jamoma057_unit_tests PROPERTIES BUILD_RPATH "$ORIGIN")
endif()

function(jamoma057_unit_test name)
	string(REPLACE ";" "," args "${ARGN}")	# check_tests.cmake splits at the commas
	add_test(NAME ${name} COMMAND "${CMAKE_COMMAND}"
		-DRUNNER=$<TARGET_FILE:jamoma057_unit_tests>
		"-DARGS=${args}"
		-DKNOWN=${PROJECT_SOURCE_DIR}/port-tools/unit_tests.known
		-P "${PROJECT_SOURCE_DIR}/port-tools/check_tests.cmake")
endfunction()

jamoma057_unit_test(foundation foundation string.test symbol.test value.test interpolate.test nodelib.test)
jamoma057_unit_test(dsp audiograph delay buffer samplematrix array)
