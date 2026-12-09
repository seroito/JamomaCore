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
