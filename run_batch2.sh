#!/bin/zsh
# Like run_batch.sh, with a per-candidate lock (mkdir) so several workers can share one list.
cd "$(dirname "$0")"
mkdir -p locks logs
for c in "$@"; do
  [ -f "results/cand/$c.json" ] && continue
  [ -f "locks/$c.inbatch1" ] && continue
  mkdir "locks/$c" 2>/dev/null || continue
  for attempt in 1 2 3 4; do
    [ -f "results/cand/$c.json" ] && break
    nice -n 10 /usr/bin/time -l .venv/bin/python -W ignore src/score.py "$c" >> "logs/$c.log" 2>&1
    sleep 5
  done
  [ -f "results/cand/$c.json" ] && echo "$c done" || echo "$c FAILED"
done
