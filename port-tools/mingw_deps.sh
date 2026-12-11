#!/bin/sh
# Build the Windows dependencies of Jamoma057 with MinGW-w64 for the local Windows test build
# (port-tools/mingw-w64.cmake), in the versions CI's vcpkg uses: libxml2 2.15.4 and PortMidi 2.0.8 static,
# libsndfile 1.2.2 as a DLL (no codecs: only the link matters here).
# Usage: port-tools/mingw_deps.sh DIR   (e.g. build/local/mingw; sources in DIR/src, result in DIR/install)
set -eu
dir=$(realpath -m "${1:?usage: mingw_deps.sh DIR}")
tc=$(realpath "$(dirname "$0")/mingw-w64.cmake")
mkdir -p "$dir/src" "$dir/build"
get() {	# name url tag
	[ -d "$dir/src/$1" ] || git clone -q --depth 1 --branch "$3" "$2" "$dir/src/$1"
}
get libxml2 https://github.com/GNOME/libxml2.git v2.15.4
get portmidi https://github.com/PortMidi/portmidi.git v2.0.8
get libsndfile https://github.com/libsndfile/libsndfile.git 1.2.2
build() {	# name cmake-options...
	n=$1; shift
	cmake -S "$dir/src/$n" -B "$dir/build/$n" -DCMAKE_TOOLCHAIN_FILE="$tc" -DCMAKE_BUILD_TYPE=Release \
		-DCMAKE_INSTALL_PREFIX="$dir/install" "$@" >"$dir/build/$n.log" 2>&1
	cmake --build "$dir/build/$n" -j8 >>"$dir/build/$n.log" 2>&1
	cmake --install "$dir/build/$n" >>"$dir/build/$n.log" 2>&1
	echo "built $n"
}
build libxml2 -DBUILD_SHARED_LIBS=OFF -DLIBXML2_WITH_ICONV=OFF -DLIBXML2_WITH_ZLIB=OFF -DLIBXML2_WITH_LZMA=OFF \
	-DLIBXML2_WITH_PYTHON=OFF -DLIBXML2_WITH_PROGRAMS=OFF -DLIBXML2_WITH_TESTS=OFF
build portmidi -DBUILD_SHARED_LIBS=OFF
build libsndfile -DBUILD_SHARED_LIBS=ON -DENABLE_EXTERNAL_LIBS=OFF -DENABLE_MPEG=OFF -DBUILD_PROGRAMS=OFF \
	-DBUILD_EXAMPLES=OFF -DBUILD_TESTING=OFF -DENABLE_CPACK=OFF
# licences where vcpkg puts them (cmake/extensions copies share/<name>/copyright into the package's licenses/)
for n in libxml2:Copyright portmidi:license.txt libsndfile:COPYING; do
	mkdir -p "$dir/install/share/${n%%:*}"
	cp "$dir/src/${n%%:*}/${n#*:}" "$dir/install/share/${n%%:*}/copyright"
done
