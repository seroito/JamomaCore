#!/bin/bash
# Did a change keep the sound? Every DSP class, every numeric attribute, 11 values each (port-tools/extreme_tests.cpp --sums), old build
# against new build:   port-tools/compare_builds.sh OLD_RUNNER NEW_RUNNER [CLASS...]
# The old runner runs twice: what differs between two runs of the same build (random numbers, start values) is left out and named.
# An old build: git worktree add --detach build/local/oldtree REV; cmake -S build/local/oldtree -B build/local/bold -DJAMOMA057_EXTERNALS=OFF
# (copy the new port-tools/extreme_tests.cpp into it and link max-sdk-base). Exit code 1 = differences: each must be a value that was wrong.
[ $# -ge 2 ] && [ -x "$1" ] && [ -x "$2" ] || { grep '^#  *\|^# ' "$0" | cut -c3-; exit 2; }
export LC_ALL=C; old=$1; new=$2; shift 2; t=$(mktemp -d); trap 'rm -rf "$t"' EXIT
run() { "$1" audiograph --extremes --sums "${@:3}" 2> /dev/null | tr -d '\r' | awk '$1=="SUM"{k=$2" "$3" "$4; $1=$2=$3=$4=""; v[k]=$0; next}
	$1=="CRASH"||$1=="HANGS"{v[$2" "$3" "$4]=" "$1} END{for(k in v) print k"|"v[k]}' | sort -t'|' -k1,1 > "$t/$2"; }
run "$old" a "$@" & run "$old" b "$@" & run "$new" c "$@" & wait
for f in b c; do join -t'|' -a1 -a2 -e missing -o 0,1.2,2.2 "$t/a" "$t/$f" | awk -F'|' '$2!=$3' > "$t/d$f"; done
cut -d'|' -f1 "$t/db" | sort > "$t/varies"
echo "$(wc -l < "$t/a") outputs compared; vary between two runs of the old build: $(cut -d' ' -f1 "$t/varies" | sort | uniq -c | awk '{print $2" ("$1")"}' | tr '\n' ' ')"
join -t'|' -v1 "$t/dc" "$t/varies" | tee "$t/result" | awk -F'|' '{print "DIFFERENT "$1": old"$2", new"$3}'
echo "$(wc -l < "$t/result") different"; [ ! -s "$t/result" ]
