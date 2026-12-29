#!/bin/bash
# Gezaehlte Laeufe: je 3x solo und team, paarweise parallel, danach Bewertung. Push jedes Laufs auf run/<prefix><name>.
# Aufruf: bash run_all.sh [prefix]   (Serie 1 ohne Prefix, Serie 2: s2-)
PX=${1:-}
cd ./harness
set -a; . .env; set +a
P=python3
for i in 1 2 3; do
  echo "$(date -u +%T) Paar $i startet"
  $P -u orchestrate.py solo ${PX}solo-$i > ./work/${PX}solo-$i.out 2>&1 &
  $P -u orchestrate.py team ${PX}team-$i > ./work/${PX}team-$i.out 2>&1 &
  wait
  for n in ${PX}solo-$i ${PX}team-$i; do
    tail -1 ./work/$n.out
    $P -u score.py ./work/runs/$n/repo ./work/hidden ./work/runs/$n/score.json 2>&1 | tail -1 | sed "s/^/$n /"
  done
done
echo "$(date -u +%T) ALLE FERTIG"
