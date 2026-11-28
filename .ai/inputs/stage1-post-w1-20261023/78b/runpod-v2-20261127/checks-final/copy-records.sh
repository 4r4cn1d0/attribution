#!/bin/zsh
# Copy the records of the RunPod REST v2 change (GI XII, 28 Nov 2026) into the main checkout's records folder, by
# explicit lists. Left out on purpose: RunPod's OpenAPI file (rp-v2-openapi.json), the copies of the kit used for the
# live calls (acct-copy, live-final/kit), round 3's snapshot, the stray bytecode folder moved out on 24 Nov, and every
# mutation runner's scratch folder. Refuses to overwrite a file that is already in the records folder with other bytes.
set -e
B=$1; WFS=$2; TASKS=$3
R=/Users/spiderishi/Coding/attribution/.ai/inputs/stage1-post-w1-20261023/78b/runpod-v2-20261127
put() { # put SOURCE DEST: copy one file, refusing a clash
  mkdir -p "$(dirname "$2")"
  if [ -e "$2" ] && ! cmp -s "$1" "$2"; then echo "CLASH $2"; exit 1; fi
  cp -p "$1" "$2"
}
# lead/: the briefs, the inventory, the live scripts and their outputs, the R-92 rules run, the workflow results
for f in rp-build-brief.md rp-fix3-brief.md inventory.md secret-scan.sh \
         live-billing-v2.py live-billing-v2.out live-catalog-v2.py live-catalog-v2.out live-read-v2.py \
         live-read-v2-ws.out live-read-v2-main.out live-cli-v2-main-copy.out; do
  put $B/lead/$f $R/lead/$f
done
for f in $B/lead/live-final/*.out(N) $B/lead/live-final/*.txt(N); do put $f $R/lead/live-final/${f:t}; done
for f in $B/lead/r92-rules/*(N.); do put $f $R/lead/r92-rules/${f:t}; done
for f in $B/lead/wf3/*(N.); do put $f $R/lead/wf3/${f:t}; done
put $TASKS/wvu94loe6.output $R/lead/wf5/round5-and-6-result.json
put $TASKS/w21o0mnyu.output $R/lead/wf7/round7-result.json
for f in runpod-v2-kit-fix-wf_b3eccfa4-541.js runpod-v2-round3-reverify-wf_adbac252-99a.js \
         runpod-v2-round5-fix-reverify-wf_266f0d70-38a.js runpod-v2-round7-fix-wf_ffcdf764-8a4.js; do
  put $WFS/$f $R/lead/workflows/$f
done
# reports/: every report and its scratch folder (no bytecode)
( cd $B/reports && find . -type f -not -path '*/__pycache__/*' -not -name '*.pyc' ) | while read -r f; do
  put "$B/reports/$f" "$R/reports/${f#./}"
done
# checks-merge/run-2-round3-stopped/: the run on round 3's bytes that the lead stopped (summary, logs, results only)
for f in $B/lead/checks-merge/summary.txt $B/lead/checks-merge/*.log(N) $B/lead/checks-merge/*.json(N); do
  put $f $R/checks-merge/run-2-round3-stopped/${f:t}
done
# checks-final/: the merge and check scripts, the merge list, the summary, logs, results and lanes
for f in $B/lead/checks-final/*.sh(N) $B/lead/checks-final/*.txt(N) $B/lead/checks-final/*.log(N) \
         $B/lead/checks-final/*.json(N); do
  put $f $R/checks-final/${f:t}
done
find $R -name __pycache__ -o -name '*.pyc' -o -name rp-v2-openapi.json -o -name account-latest.json \
  -o -name budget-checks.jsonl | sed 's/^/LEFT IN THE RECORDS (check): /'
du -sh $R; find $R -type f | wc -l
