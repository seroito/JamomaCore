# Runs the unit tests built into the libraries (port-tools/unit_tests.cpp; the old builds ran them from Ruby).
# Allowed failures per group: port-tools/known/<group>.known.
add_executable(jamoma057_unit_tests "${PROJECT_SOURCE_DIR}/port-tools/unit_tests.cpp"
	"${PROJECT_SOURCE_DIR}/port-tools/foundation_tests.cpp" "${PROJECT_SOURCE_DIR}/port-tools/dsp_tests.cpp"
	"${PROJECT_SOURCE_DIR}/port-tools/extreme_tests.cpp")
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
		-DKNOWN=${PROJECT_SOURCE_DIR}/port-tools/known/${name}.known
		-P "${PROJECT_SOURCE_DIR}/port-tools/check_tests.cmake")
endfunction()

jamoma057_unit_test(foundation foundation string.test symbol.test value.test interpolate.test nodelib.test)
# Tests ported from Jamoma 1.0 for Foundation classes 0.5.7 does not test itself (port-notes/test-plan.md), and
# DSP tests for problems found in the user's Max tests (port-tools/dsp_tests.cpp).
jamoma057_unit_test(ported audiograph --ported)
jamoma057_unit_test(dsp audiograph delay buffer samplematrix array)
# Loaded at run time from the libraries' own folder (support/); "cannot instantiate" = not found or not loaded.
jamoma057_unit_test(extensions audiograph
	dataspace.angle dataspace.color dataspace.distance dataspace.gain dataspace.orientation dataspace.position
	dataspace.speed dataspace.temperature dataspace.time
	freehand exponential crossFadeOut logarithm cosine linear crossFadeIn tanh smoothPolynomial power
	gain thru ramp phasor)
# The other classes with a test of their own; until 2026-12-16 nobody ran them. Most are empty shells (2012), the filters are
# checked by filterTests in port-tools/dsp_tests.cpp. port-tools/check_class_tests.py (CI) fails if a class test is not listed here.
jamoma057_unit_test(builtin audiograph
	gauss hamming kaiser rectangular spat.dbap spat.matrix spat.snap spat.thru allpass allpass.1 allpass.1a
	allpass.1a.cascade2 allpass.1b allpass.1c allpass.2a allpass.2b allpass.2c allpass.4a audio.generator average
	bandpass.butterworth.2 bandreject.butterworth.2 filter halfband.3 halfband.5 halfband.9 halfband.linear.33
	highmidlowshelf highpass.butterworth.1 highpass.butterworth.2 highpass.butterworth.3 highpass.butterworth.4
	highpass.linkwitzriley.2 highpass.linkwitzriley.4 hilbert.9 hilbert.linear.33 lowpass.butterworth.1
	lowpass.butterworth.2 lowpass.butterworth.3 lowpass.butterworth.4 lowpass.4 lowpass.linkwitzriley.2
	lowpass.linkwitzriley.4 lowpass.1 lowpass.2 matrix matrix.gain matrix.stencil mirror.5 mirror.bandpass.10
	onepole svf tukey)
# The classes the 26 Max externals create by name (wrapAsMaxAudioGraph, wrapTTClassAsMaxClass, TTObjectInstantiate):
# all must load from support/. audio.offset was missing in the first Max test (AudioGraphUtilityLib not built).
# (audio.object needs the wrapped class as argument; the dsp group covers it.)
# dictionary.append (DictionaryLib: jcom.append#) and the MIDI classes (MidiLib: jcom.midi.*#) were not built
# before 2026-12-11; without a MIDI device midi.in/midi.out log "cannot open MIDI ... default" once and are created.
set(graph_classes dictionary.append)
if(JAMOMA057_HAVE_PORTMIDI)
	list(APPEND graph_classes midi.filter midi.format midi.in midi.out)
endif()
jamoma057_unit_test(classes audiograph --create
	audio.offset audio.join audio.pick audio.split audio.sig
	gain limiter crossfade ramp dataspace dcblock operator ${graph_classes})

# Every registered class created and deleted once: the leak check of the AddressSanitizer build sees what a class does not free.
jamoma057_unit_test(every audiograph --create all)

# No class starts with a random value (port-tools/class_members.py: two runs with other bytes in new memory), and
# the members file behind the reference pages is up to date. glibc only (MALLOC_PERTURB_).
find_package(Python3 COMPONENTS Interpreter)
if(Python3_FOUND AND CMAKE_SYSTEM_NAME STREQUAL "Linux" AND JAMOMA057_HAVE_SNDFILE)
	add_test(NAME members COMMAND "${Python3_EXECUTABLE}" -I "${PROJECT_SOURCE_DIR}/port-tools/class_members.py"
		--check $<TARGET_FILE:jamoma057_unit_tests>)
endif()

# Extreme numbers into every DSP class (port-tools/extreme_tests.cpp; one process per class, so not on Windows).
if(NOT WIN32)
	add_test(NAME extremes COMMAND jamoma057_unit_tests audiograph --extremes
		--known "${PROJECT_SOURCE_DIR}/port-tools/known/extremes.known")
endif()

# SoundfileLib (libsndfile): record a file under a UTF-8 name and play it back (port-tools/unit_tests.cpp).
if(JAMOMA057_HAVE_SNDFILE)
	add_test(NAME soundfile COMMAND jamoma057_unit_tests --soundfile "${CMAKE_CURRENT_BINARY_DIR}")
endif()

# The tablet side of "wacom" with a stand-in for the tablet driver (port-tools/wacom_test.c).
add_executable(jamoma057_wacom_test "${PROJECT_SOURCE_DIR}/port-tools/wacom_test.c")
target_include_directories(jamoma057_wacom_test PRIVATE "${PROJECT_SOURCE_DIR}/Modular/implementations/MaxMSP/wacom")
if(NOT WIN32)
	target_link_libraries(jamoma057_wacom_test PRIVATE m)
endif()
add_test(NAME wacom COMMAND jamoma057_wacom_test)
