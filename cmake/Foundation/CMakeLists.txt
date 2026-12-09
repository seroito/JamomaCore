# Jamoma057Foundation: Foundation/library (sources from JamomaFoundation.yml) with the bundled
# Boost 1.46 regex/filesystem/system sources compiled in (the old builds linked prebuilt 32-bit Boost libs).

set(F "${PROJECT_SOURCE_DIR}/Foundation/library")
jamoma057_yml_sources("${F}/JamomaFoundation.yml" foundation_sources)

file(GLOB boost_sources
	"${F}/boost/libs/regex/src/*.cpp"
	"${F}/boost/libs/filesystem/src/*.cpp"
	"${F}/boost/libs/system/src/*.cpp")
if(NOT WIN32)
	list(FILTER boost_sources EXCLUDE REGEX "(windows|w32_)[^/]*\\.cpp$")
endif()
list(FILTER boost_sources EXCLUDE REGEX "/icu\\.cpp$")

add_library(Jamoma057Foundation SHARED ${foundation_sources} ${boost_sources})
target_include_directories(Jamoma057Foundation
	PUBLIC "${F}/includes" "${F}/boost"
	PRIVATE "${F}/tests" "${F}/Mersenne-1.1")
target_compile_definitions(Jamoma057Foundation
	PRIVATE TTFOUNDATION_EXPORTS BOOST_REGEX BOOST_REGEX_USE_C_LOCALE
	PUBLIC BOOST_ALL_NO_LIB)
jamoma057_old_code_options(Jamoma057Foundation)
jamoma057_strict_link(Jamoma057Foundation)
if(WIN32)
	target_link_libraries(Jamoma057Foundation PRIVATE shell32)
elseif(NOT APPLE)
	target_link_libraries(Jamoma057Foundation PRIVATE dl pthread)
endif()
