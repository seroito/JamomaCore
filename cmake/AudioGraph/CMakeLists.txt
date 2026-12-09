# Jamoma057AudioGraph: AudioGraph/library (sources from JamomaAudioGraph.yml) without the input/output
# classes, which need the PortAudio audio engine.
set(A "${PROJECT_SOURCE_DIR}/AudioGraph/library")
jamoma057_yml_sources("${A}/JamomaAudioGraph.yml" audiograph_sources)
list(FILTER audiograph_sources EXCLUDE REGEX "/TTAudioGraph(Input|Output)\\.cpp$")

add_library(Jamoma057AudioGraph SHARED ${audiograph_sources})
target_include_directories(Jamoma057AudioGraph PUBLIC "${A}/includes" PRIVATE "${A}/tests")
target_compile_definitions(Jamoma057AudioGraph PRIVATE TTAUDIOGRAPH_EXPORTS _DLL_EXPORT)
target_link_libraries(Jamoma057AudioGraph PUBLIC Jamoma057Graph)
jamoma057_old_code_options(Jamoma057AudioGraph)
jamoma057_strict_link(Jamoma057AudioGraph)
