#!/bin/bash
# Serie 3: Team mit Lead/Integrator gegen Solo, je 3 Laeufe paarweise parallel, gleiche max_tokens, Budget pro Rolle/Sitzung.
cd .
set -a; . <env-file>; set +a
P=<path>
for i in 1 2 3; do
  echo "$(date -u +%T) Paar $i startet"
  $P -u orchestrate3.py solo s3-solo-$i > ./s3-solo-$i.out 2>&1 &
  $P -u orchestrate3.py team s3-team-$i > ./s3-team-$i.out 2>&1 &
  wait
  for n in s3-solo-$i s3-team-$i; do
    tail -1 ./$n.out
    $P -u score.py ./runs/$n/repo ./hidden ./runs/$n/score.json 2>&1 | tail -1 | sed "s/^/$n /"
  done
done
echo "$(date -u +%T) ALLE FERTIG"
