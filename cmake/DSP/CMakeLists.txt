# Jamoma057DSP: DSP/library (sources from JamomaDSP.yml) without the PortAudio audio engine.
set(D "${PROJECT_SOURCE_DIR}/DSP/library")
jamoma057_yml_sources("${D}/JamomaDSP.yml" dsp_sources)
list(FILTER dsp_sources EXCLUDE REGEX "/TTAudioEngine\\.cpp$")

add_library(Jamoma057DSP SHARED ${dsp_sources})
target_include_directories(Jamoma057DSP PUBLIC "${D}/includes" PRIVATE "${D}/tests")
target_compile_definitions(Jamoma057DSP PRIVATE TTDSP_EXPORTS PUBLIC JAMOMA057_NO_AUDIO_ENGINE)
target_link_libraries(Jamoma057DSP PUBLIC Jamoma057Foundation)
jamoma057_old_code_options(Jamoma057DSP)
jamoma057_strict_link(Jamoma057DSP)
