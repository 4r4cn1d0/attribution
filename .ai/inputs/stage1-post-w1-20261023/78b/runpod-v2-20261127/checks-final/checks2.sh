#!/bin/zsh
# The final check run of the RunPod REST v2 change (GI XII, 28 Nov 2026): the four suites one after another, then,
# only if all four pass, the nine mutation specs in three lanes at the same time (the kit's rules, runner and scorer
# specs; the gated spec; the five scale specs). Every runner copies the sources to its own scratch under $L.
M=/Users/spiderishi/Coding/attribution; L=$1
PY=$M/tmp/minimal-experiment-20261002/venv/bin/python
SB='(version 1)(allow default)(deny network-outbound (remote ip "*:*"))'
cd $M; export PYTHONDONTWRITEBYTECODE=1
echo "start $(date -u +%H:%M:%S) $(git rev-parse --short HEAD) (+ the R-91 to R-95 working-tree copies)" > $L/summary.txt
sandbox-exec -p "$SB" $PY -B -m pytest -p no:cacheprovider -q runkit/stage1-78b/tests > $L/suite-78b.log 2>&1; echo "suite-78b exit $? : $(tail -1 $L/suite-78b.log)" >> $L/summary.txt
$PY -B -m pytest -p no:cacheprovider -q runkit/stage1-olmo/tests > $L/suite-olmo.log 2>&1; echo "suite-olmo exit $? : $(tail -1 $L/suite-olmo.log)" >> $L/summary.txt
sandbox-exec -p "$SB" $PY -B -m pytest -p no:cacheprovider -q scripts/scale78b/tests > $L/suite-scale78b.log 2>&1; echo "suite-scale78b exit $? : $(tail -1 $L/suite-scale78b.log)" >> $L/summary.txt
sandbox-exec -p "$SB" $PY -B -m pytest -p no:cacheprovider -q experiments/safety_selection/tests/test_ss_family_codec.py experiments/safety_selection/tests/test_ss_family_recipes.py > $L/suite-engine-family.log 2>&1; echo "suite-engine-family exit $? : $(tail -1 $L/suite-engine-family.log)" >> $L/summary.txt
if grep -q ' exit [1-9]' $L/summary.txt; then echo "a suite failed: no mutation run" >> $L/summary.txt; exit 1; fi
echo "suites done $(date -u +%H:%M:%S); mutation lanes start" >> $L/summary.txt
kit() { sandbox-exec -p "$SB" $PY -B runkit/stage1-78b/tests/$1.py $M $L/$1 $L/$1.json ALL > $L/$1.log 2>&1; echo "$1 exit $? : $(tail -1 $L/$1.log | cut -c1-150) (end $(date -u +%H:%M:%S))" >> $L/$2; rm -rf $L/$1; }
scale() { n=$1; s=$2; shift 2; sandbox-exec -p "$SB" $PY -B $s $M $L/$n $L/$n.json ALL "$@" > $L/$n.log 2>&1; echo "$n exit $? : $(tail -1 $L/$n.log | cut -c1-150) (end $(date -u +%H:%M:%S))" >> $L/lane-c.txt; rm -rf $L/$n; }
( kit run_mutants_78b lane-a.txt; kit run_mutants_runner_78b lane-a.txt; kit run_mutants_scorer_78b lane-a.txt ) &
( kit run_mutants_gated_78b lane-b.txt ) &
( scale mut-c scripts/scale78b/tests/run_mutants_c_78b.py; scale mut-p scripts/scale78b/tests/run_mutants_p_78b.py
  scale mut-oext scripts/scale78b/tests/oext/run_mutants_oext_78b.py --timeout 600
  scale mut-refs scripts/scale78b/tests/refs/run_mutants_refs_78b.py; scale mut-sr2 scripts/scale78b/tests/run_mutants_sr2.py --timeout 300 ) &
wait
cat $L/lane-a.txt $L/lane-b.txt $L/lane-c.txt >> $L/summary.txt
git -C $M status --porcelain -- experiments scripts/stage1 scripts/stage1_s1 runkit/stage1-olmo >> $L/summary.txt
find $M/runkit $M/scripts -name __pycache__ >> $L/summary.txt
echo "end $(date -u +%H:%M:%S)" >> $L/summary.txt
