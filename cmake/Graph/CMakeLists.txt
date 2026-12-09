# Jamoma057Graph: Graph/library (sources from JamomaGraph.yml).
set(G "${PROJECT_SOURCE_DIR}/Graph/library")
jamoma057_yml_sources("${G}/JamomaGraph.yml" graph_sources)

add_library(Jamoma057Graph SHARED ${graph_sources})
target_include_directories(Jamoma057Graph PUBLIC "${G}/includes")
target_compile_definitions(Jamoma057Graph PRIVATE TTGRAPH_EXPORTS _DLL_EXPORT)
target_link_libraries(Jamoma057Graph PUBLIC Jamoma057DSP)
jamoma057_old_code_options(Jamoma057Graph)
jamoma057_strict_link(Jamoma057Graph)
