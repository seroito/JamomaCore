# Jamoma extensions (runtime plug-ins): <Name>.ttdll (Windows) / <Name>.ttso (Linux) in support/, where
# Foundation loads them from (TTFoundationLoadExternalClasses, Jamoma057: the library's own folder).
# Each exports TTLoadJamomaExtension_<Name>, so the file name must stay <Name>.
# Only the extensions the suite and Jamoma 0.5.7's Max objects need (port-notes/research.md).
function(jamoma057_extension name dir)
	set(E "${PROJECT_SOURCE_DIR}/${dir}")
	jamoma057_yml_sources("${E}/${name}.yml" sources)
	add_library(${name} MODULE ${sources})
	target_include_directories(${name} PRIVATE "${E}" "${E}/includes")
	target_link_libraries(${name} PRIVATE ${ARGN})
	jamoma057_old_code_options(${name})
	jamoma057_strict_link(${name})
	if(WIN32)
		set(suffix ".ttdll")
	elseif(APPLE)
		set(suffix ".ttdylib")
	else()
		set(suffix ".ttso")
	endif()
	set_target_properties(${name} PROPERTIES PREFIX "" SUFFIX "${suffix}")
endfunction()

jamoma057_extension(DataspaceLib Foundation/extensions/DataspaceLib Jamoma057Foundation)
jamoma057_extension(FunctionLib DSP/extensions/FunctionLib Jamoma057DSP)
jamoma057_extension(EffectsLib DSP/extensions/EffectsLib Jamoma057DSP)
jamoma057_extension(Crossfade DSP/extensions/Crossfade Jamoma057DSP)
jamoma057_extension(GeneratorLib DSP/extensions/GeneratorLib Jamoma057DSP)
# audio.offset (jcom.offset≈), audio.join/pick/split/sig. Missing in the first Max test: jcom.offset≈'s class
# setup got NULL for audio.offset and crashed Max at launch (2026-12-09).
# dcblock (TTLimiter, i.e. jcom.limiter~/≈ and jcom.out~) and operator (EffectsLib's pulsesub): missing in the
# first Max test as well; port-tools/class_closure.py lists what the built code creates by name.
jamoma057_extension(FilterLib DSP/extensions/FilterLib Jamoma057DSP)
jamoma057_extension(MathLib DSP/extensions/MathLib Jamoma057DSP)
jamoma057_extension(AudioGraphUtilityLib AudioGraph/extensions/AudioGraphUtilityLib Jamoma057DSP)
target_include_directories(GeneratorLib PRIVATE "${PROJECT_SOURCE_DIR}/Foundation/library/Mersenne-1.1")
# Export defines the old Visual Studio projects set (not in the ymls): without them the extension's own
# classes are declared dllimport on Windows.
target_compile_definitions(EffectsLib PRIVATE TT_EFFECTS_LIB)
target_compile_definitions(DataspaceLib PRIVATE TT_DATASPACE_LIB)

# The classes the other Max objects of Jamoma 0.5.7 create (port-tools/class_closure.py): average/zerocross
# (jcom.average≈, jcom.zerox~), clipper (jcom.clip≈), fft, resample, spat, trajectory, WindowFunction
# (jcom.window≈), matrix.gain/matrix.stencil (jcom.gain%, jcom.stencil%), net.send/net.receive.
jamoma057_extension(AnalysisLib DSP/extensions/AnalysisLib Jamoma057DSP)
jamoma057_extension(Clipper DSP/extensions/Clipper Jamoma057DSP)
jamoma057_extension(FFTLib DSP/extensions/FFTLib Jamoma057DSP)
jamoma057_extension(ResamplingLib DSP/extensions/ResamplingLib Jamoma057DSP)
jamoma057_extension(SpatLib DSP/extensions/SpatLib Jamoma057DSP)
jamoma057_extension(TrajectoryLib DSP/extensions/TrajectoryLib Jamoma057DSP)
jamoma057_extension(WindowFunctionLib DSP/extensions/WindowFunctionLib Jamoma057DSP)
jamoma057_extension(MatrixProcessingLib Foundation/extensions/MatrixProcessingLib Jamoma057Foundation)
jamoma057_extension(NetworkLib Foundation/extensions/NetworkLib Jamoma057Foundation)
if(WIN32)
	target_link_libraries(NetworkLib PRIVATE ws2_32 winmm)
endif()
# include folders of their .yml files beyond the extension's own folder and includes/
target_include_directories(FFTLib PRIVATE "${PROJECT_SOURCE_DIR}/DSP/extensions/FFTLib/mayer" "${PROJECT_SOURCE_DIR}/DSP/extensions/FFTLib/fft")
target_include_directories(NetworkLib PRIVATE "${PROJECT_SOURCE_DIR}/Foundation/extensions/NetworkLib/NetworkCommunication/ip"
	"${PROJECT_SOURCE_DIR}/Foundation/extensions/NetworkLib/NetworkCommunication/osc")

# SoundfileLib (soundfile.player, soundfile.recorder: jcom.soundfile.player≈/recorder≈) needs libsndfile (LGPL).
# Windows: vcpkg's DLL build (triplet x64-windows, not the static one used for libxml2), linked dynamically so
# the LGPL library stays replaceable; JAMOMA057_SNDFILE_ROOT = <vcpkg>/installed/x64-windows; the build copies
# its DLLs to support/ and its licences to licenses/. Install it with --host-triplet x64-windows-release so
# vcpkg's build tools (pkgconf, yasm, meson) land elsewhere; they are filtered out here as well.
# Linux: the system's (libsndfile1-dev). The 2009 32-bit/Mac copies in DSP/extensions/SoundfileLib/libsndfile
# are not used.
set(JAMOMA057_SNDFILE_ROOT "" CACHE PATH "libsndfile prefix (include/sndfile.h, lib/sndfile.lib); empty: system")
find_path(JAMOMA057_SNDFILE_INCLUDE sndfile.h HINTS "${JAMOMA057_SNDFILE_ROOT}/include")
find_library(JAMOMA057_SNDFILE_LIBRARY NAMES sndfile libsndfile libsndfile-1 HINTS "${JAMOMA057_SNDFILE_ROOT}/lib")
if(JAMOMA057_SNDFILE_INCLUDE AND JAMOMA057_SNDFILE_LIBRARY)
	jamoma057_extension(SoundfileLib DSP/extensions/SoundfileLib Jamoma057DSP)
	target_include_directories(SoundfileLib PRIVATE "${JAMOMA057_SNDFILE_INCLUDE}")
	target_link_libraries(SoundfileLib PRIVATE "${JAMOMA057_SNDFILE_LIBRARY}")
	set(JAMOMA057_HAVE_SNDFILE ON CACHE INTERNAL "SoundfileLib is built")
	if(WIN32)
		# The DLLs go beside SoundfileLib.ttdll in support/ (Max searches a package's support/ for DLLs; the
		# unit-test runner there finds them too), each vcpkg port's licence to licenses/<port>.txt.
		get_filename_component(sndfile_prefix "${JAMOMA057_SNDFILE_INCLUDE}" DIRECTORY)
		file(GLOB sndfile_dlls "${sndfile_prefix}/bin/*.dll")
		list(FILTER sndfile_dlls EXCLUDE REGEX "/(pkgconf[^/]*|yasm[^/]*)\\.dll$")
		if(NOT sndfile_dlls)
			message(FATAL_ERROR "no DLLs in ${sndfile_prefix}/bin (libsndfile must be the DLL build, triplet x64-windows)")
		endif()
		file(COPY ${sndfile_dlls} DESTINATION "${JAMOMA057_SUPPORT_DIR}")
		file(GLOB sndfile_licences "${sndfile_prefix}/share/*/copyright")
		foreach(lic IN LISTS sndfile_licences)
			get_filename_component(port_dir "${lic}" DIRECTORY)
			get_filename_component(port "${port_dir}" NAME)
			if(port MATCHES "^(pkgconf|yasm|vcpkg-.*)$")
				continue()
			endif()
			configure_file("${lic}" "${JAMOMA057_PACKAGE_DIR}/licenses/${port}.txt" COPYONLY)
		endforeach()
		message(STATUS "libsndfile DLLs for support/: ${sndfile_dlls}")
	endif()
elseif(WIN32)
	message(FATAL_ERROR "libsndfile not found (set JAMOMA057_SNDFILE_ROOT to vcpkg's installed/x64-windows)")
else()
	message(WARNING "libsndfile not found: SoundfileLib and jcom.soundfile.player≈/recorder≈ are not built")
	set(JAMOMA057_HAVE_SNDFILE OFF CACHE INTERNAL "SoundfileLib is built")
endif()

# DictionaryLib (dictionary.append: jcom.append#). Not built before 2026-12-11 (overlooked; found by
# port-tools/class_closure.py once it also saw class names passed as values).
jamoma057_extension(DictionaryLib Graph/extensions/DictionaryLib Jamoma057Graph Jamoma057DSP)

# MidiLib (midi.in, midi.out, midi.filter, midi.format: jcom.midi.in#/out#/filter#/format#) needs PortMidi
# (MIT-style licence). The 2011 copies in Graph/extensions/MidiLib/portmidi (32-bit Windows .lib, Mac .a) are
# not used and its old pm_common headers are not on the include path. Windows: vcpkg's static build (triplet
# x64-windows-static-md like libxml2, found through the vcpkg toolchain; no DLL to ship), its licence to
# licenses/portmidi.txt. Linux: the system's (libportmidi-dev). MidiLib uses only PortMidi's basic API
# (Pm_Initialize, Pm_OpenInput/Output, Pm_Read, Pm_WriteShort, device info), the same in 217 and 2.x.
set(JAMOMA057_PORTMIDI_ROOT "" CACHE PATH "PortMidi prefix (include/portmidi.h, lib/portmidi.lib); empty: vcpkg or system")
find_path(JAMOMA057_PORTMIDI_INCLUDE portmidi.h HINTS "${JAMOMA057_PORTMIDI_ROOT}/include")
find_library(JAMOMA057_PORTMIDI_LIBRARY NAMES portmidi portmidi_s HINTS "${JAMOMA057_PORTMIDI_ROOT}/lib")
if(JAMOMA057_PORTMIDI_INCLUDE AND JAMOMA057_PORTMIDI_LIBRARY)
	jamoma057_extension(MidiLib Graph/extensions/MidiLib Jamoma057Graph Jamoma057DSP)
	target_include_directories(MidiLib BEFORE PRIVATE "${JAMOMA057_PORTMIDI_INCLUDE}")
	target_link_libraries(MidiLib PRIVATE "${JAMOMA057_PORTMIDI_LIBRARY}")
	set(JAMOMA057_HAVE_PORTMIDI ON CACHE INTERNAL "MidiLib is built")
	if(WIN32)
		# static PortMidi: Windows MIDI (winmm) and the registry calls of its pmwin.c (advapi32)
		target_link_libraries(MidiLib PRIVATE winmm advapi32)
		get_filename_component(portmidi_prefix "${JAMOMA057_PORTMIDI_INCLUDE}" DIRECTORY)
		if(EXISTS "${portmidi_prefix}/share/portmidi/copyright")
			configure_file("${portmidi_prefix}/share/portmidi/copyright" "${JAMOMA057_PACKAGE_DIR}/licenses/portmidi.txt" COPYONLY)
		else()
			message(FATAL_ERROR "PortMidi licence not found in ${portmidi_prefix}/share/portmidi")
		endif()
	endif()
	message(STATUS "PortMidi: ${JAMOMA057_PORTMIDI_LIBRARY}")
elseif(WIN32)
	message(FATAL_ERROR "PortMidi not found (vcpkg install portmidi:x64-windows-static-md)")
else()
	message(WARNING "PortMidi not found: MidiLib and jcom.midi.in#/out#/filter#/format# are not built")
	set(JAMOMA057_HAVE_PORTMIDI OFF CACHE INTERNAL "MidiLib is built")
endif()
