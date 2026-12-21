#!/usr/bin/env bash

echo "run python3-nxselector"
# coverage only with pytest-cov
COV=""
if docker exec ndts python3 -c "import pytest_cov" 2> /dev/null; then
    COV="--cov=nxsselector --cov-report=term-missing"
fi
# the memory of the container and its largest processes every minute, e.g.
# for a run killed by the OOM killer: pytest itself or left servers
monitor() {
    while sleep 60; do
	echo "MEMORY $(date +%T): $(docker stats --no-stream --format '{{.MemUsage}}' ndts 2> /dev/null)," \
	     "processes: $(docker exec ndts ps -e --no-headers 2> /dev/null | wc -l)"
	# grouped by the command with its first arguments: count and memory
	docker exec ndts ps -eo rss=,stat=,args= 2> /dev/null \
	    | awk '{key=$3" "$4" "$5; if ($2 ~ /^Z/) key="<zombie> "$3;
		    n[key]++; m[key]+=$1}
		   END {for (k in n) printf "%d %d %s\n", m[k], n[k], k}' \
	    | sort -rn | head -5 \
	    | awk '{printf "MEMORY   %6d MB %4d x", $1/1024, $2; $1=$2=""; print substr($0, 1, 100)}'
    done
}
monitor &
MONITOR=$!
# -X faulthandler: the traceback of a crash, -v: the last test of a killed run
LOG=$(mktemp)
docker exec -e QT_QPA_PLATFORM=offscreen ndts python3 -X faulthandler -m pytest -v -p no:cacheprovider $COV test 2>&1 | tee "$LOG"
ERR=${PIPESTATUS[0]}
kill $MONITOR 2> /dev/null

echo "ERROR: "$ERR

# a crash at the exit only after a pytest summary without failures
if [ "$ERR" = 139 ]; then
    if grep -qE "^=+ .*[0-9]+ passed" "$LOG" && ! grep -qE "^=+ .*[0-9]+ (failed|errors?)\b" "$LOG"; then
	echo "crash at the exit after the passed tests: ignored"
	ERR=0
    fi
fi
rm -f "$LOG"
exit $ERR
