#!/usr/bin/env bash
# Feasibility probe for porting Jamoma 0.5.7 to 64-bit (research of 2026-12-09, port-notes/research.md).
#
#   port-tools/probe_linux.sh WORKDIR [MAX_SDK_C74SUPPORT]
#
# Read-only towards this repo: checks out the 0.5.7.rc3 Core (a3a4e3a2) and Modular (99c36245) as worktrees in
# WORKDIR, copies Foundation, applies the two small fixes found (CLOCKS_PER_SEC test, std::hash<TTString>),
# then on Linux x86_64 with the system g++:
#   1. builds JamomaFoundation (+ its unit tests + bundled boost 1.46 regex/filesystem/system) as a shared
#      library, linked in the source order of JamomaFoundation.yml (static-init order matters, see notes),
#   2. runs the built-in unit tests with port-tools/unit_tests.cpp,
#   3. syntax-checks the Modular library and the Max externals the suite needs against a current Max SDK
#      (default: ../ag.granular.suite-fork/externals/max-sdk-base/c74support), and DSP/Graph/AudioGraph.
# Results: WORKDIR/probe/{tests.log,maxerr/,dsperr/,summary.txt}. Nothing here is a Max binary.
set -uo pipefail
REPO=$(cd "$(dirname "$0")/.." && pwd)
W=$(mkdir -p "$1" && cd "$1" && pwd)
SDK=${2:-$REPO/../ag.granular.suite-fork/externals/max-sdk-base/c74support}
STUB=$REPO/port-tools/stubs
cd "$W"
[ -d core057 ] || git -C "$REPO" worktree add -q --detach "$W/core057" a3a4e3a2
[ -d mod057 ]  || git -C "$REPO" worktree add -q --detach "$W/mod057" 99c36245
rm -rf probe && mkdir -p probe/obj probe/maxerr probe/dsperr
cp -r core057/Foundation/library probe/F
cd probe/F
# fix 1: glibc's CLOCKS_PER_SEC is a cast, not usable in #if
sed -i 's/^#if\tCLOCKS_PER_SEC == 1000000/#if 0/' includes/TTBase.h
# fix 2: std::hash<TTString> used compiler internals (__do_string_hash, std::_Hash_impl)
python3 -I - <<'EOF'
p='includes/TTString.h'
s=open(p).read()
a=s.index('#ifdef __clang__\n\n// GCC and Clang')
b=s.index('#endif // ifdef clang etc...')
s=s[:a]+('#include <functional>\n#include <string>\nnamespace std {\ntemplate <> struct hash<TTString> {\n'
 ' size_t operator()(const TTString& s) const noexcept { return std::hash<std::string>()(std::string(s.c_str(), s.size())); }\n'
 '};\n}\n')+s[b+len('#endif // ifdef clang etc...'):]
open(p,'w').write(s)
EOF
CXX="g++ -std=c++11 -w"
DEF="-DTT_PLATFORM_LINUX -DTTFOUNDATION_EXPORTS -DBOOST_REGEX -DBOOST_REGEX_USE_C_LOCALE -DBOOST_ALL_NO_LIB"
fail=0
for f in source/*.cpp tests/*.cpp boost/libs/regex/src/*.cpp boost/libs/filesystem/src/*.cpp boost/libs/system/src/*.cpp; do
  case $f in *windows*|*w32*|*icu.cpp) continue;; esac
  $CXX -fPIC -O1 -c $DEF -Iincludes -IMersenne-1.1 -Iboost -Itests "$f" -o "../obj/$(echo $f | tr '/' '_').o" 2>>../compile.err || fail=$((fail+1))
done
echo "Foundation compile failures: $fail" > ../summary.txt
cd ..
python3 -I - > order.txt <<'EOF'
import re,os
yml=open('F/JamomaFoundation.yml').read()
order=[]
for s in re.findall(r'^\s*-\s*((?:source|tests)/[\w.]+\.cpp)', yml, re.M):
    o='obj/'+s.replace('/','_')+'.o'
    if os.path.exists(o) and o not in order: order.append(o)
for o in sorted(os.listdir('obj')):
    o='obj/'+o
    if o.endswith('.o') and o not in order: order.append(o)
print('\n'.join(order))
EOF
g++ -shared -o libJamomaFoundation.so $(cat order.txt) -lpthread -ldl && echo "link: ok" >> summary.txt
$CXX -DTT_PLATFORM_LINUX -IF/includes -IF/tests -IF/boost "$REPO/port-tools/unit_tests.cpp" "$REPO/port-tools/foundation_tests.cpp" -L. -lJamomaFoundation -Wl,-rpath,'$ORIGIN' -o foundation_tests
timeout 120 ./foundation_tests foundation string.test symbol.test value.test interpolate.test nodelib.test > tests.log 2>&1; echo "unit tests exit: $?" >> summary.txt
grep -E '^===|TEST CLASSES' tests.log >> summary.txt
echo "assertions: $(grep -c 'PASS --' tests.log) pass, $(grep -c 'FAIL --' tests.log) fail" >> summary.txt

# Max side: syntax only, against a current Max SDK
C=$W/core057; M=$W/mod057; F=$W/probe/F
INC="-I$STUB -I$F/includes -I$F/boost -I$C/DSP/library/includes -I$C/Graph/library/includes -I$C/AudioGraph/library/includes -I$M/library/includes -I$M/library/FunctionLib -I$M/library/RampLib -I$C/Shared/max -I$C/AudioGraph/implementations/MaxMSP -I$SDK -I$SDK/max-includes -I$SDK/msp-includes -I$SDK/jit-includes"
check() {  # check ERRDIR DEFINES FILES...
  local dir=$1 defs=$2; shift 2
  for f in "$@"; do b=$(basename "$f")
    if g++ -std=c++11 -fsyntax-only -w -fmax-errors=200 -DTT_PLATFORM_LINUX -DC74_NO_DEPRECATION $defs $INC "$f" 2>"$dir/$b.err"; then echo "OK   $b"; else echo "FAIL $b ($(grep -c 'error' "$dir/$b.err"))"; fi
  done
}
{ echo "--- Max side (Modular library + externals)"
  check maxerr "" $M/library/source/*.cpp $M/library/RampLib/*.cpp $M/library/FunctionLib/*.cpp $M/library/Internals/*.cpp \
    $M/implementations/MaxMSP/jcom.{hub,parameter,return,oscroute,in,init,remote,ui,meter~,cuemanager,textslider,out,route,pass,stats,loader}/*.cpp | sort
  echo "--- DSP / Graph / AudioGraph"
  check dsperr "-DTTDSP_EXPORTS" $(ls $C/DSP/library/source/*.cpp | grep -v TTAudioEngine) $C/Graph/library/source/*.cpp $C/AudioGraph/library/source/*.cpp \
    $C/Shared/max/TTClassWrapperMax.cpp $C/DSP/implementations/MaxMSP/jcom.limiter~/*.cpp $C/AudioGraph/implementations/MaxMSP/MaxAudioGraph.cpp \
    $C/AudioGraph/implementations/MaxMSP/jcom.{gain,info,limiter,offset,pack,unpack}≈/*.cpp | sort
} >> summary.txt
cat summary.txt
