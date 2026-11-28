#!/bin/zsh
# The lead's read-only live calls through the merged code (GI XII, 28 Nov 2026). They run in a copy of the merged kit
# (no tests), so account-latest.json and budget-checks.jsonl stay out of the main checkout. GET and GraphQL reads only:
# no create, stop or write call. Only RUNPOD_OPERATOR_API_KEY reaches Python; the secrets file is read in a subshell.
# Usage: zsh live-final.sh B   (B = the lead's scratch root; outputs in B/lead/live-final/)
set -u
M=/Users/spiderishi/Coding/attribution; B=$1; O=$B/lead/live-final
PY=$M/tmp/minimal-experiment-20261002/venv/bin/python
mkdir -p $O/kit/runkit; rm -rf $O/kit/runkit/stage1-78b
rsync -a --exclude tests --exclude __pycache__ --exclude account-latest.json --exclude budget-checks.jsonl \
  $M/runkit/stage1-78b/ $O/kit/runkit/stage1-78b/
K=$O/kit/runkit/stage1-78b
{ diff -rq -x tests -x __pycache__ -x account-latest.json -x budget-checks.jsonl $M/runkit/stage1-78b $K; echo "copy diff exit $?"; } > $O/copy-diff.txt 2>&1
run() { local name=$1; shift
  ( . ~/.config/attribution/secrets.env; RUNPOD_OPERATOR_API_KEY="$RUNPOD_OPERATOR_API_KEY" PYTHONDONTWRITEBYTECODE=1 \
    $PY -B "$@" ) > $O/$name.out 2>&1
  echo "exit $?" >> $O/$name.out; }
touch $O/.start; date -u +%Y-%m-%dT%H:%M:%SZ > $O/when.txt
run live-read-v2 $B/lead/live-read-v2.py $K
run live-billing-v2 $B/lead/live-billing-v2.py $K
run live-catalog-v2 $B/lead/live-catalog-v2.py $K
cd $K
run account $K/account.py
run budget-projection $K/budget.py
run budget-check-1h $K/budget.py check 1 2.19
run budget-check-4.5h $K/budget.py check 4.5 2.19
cd $O
date -u +%Y-%m-%dT%H:%M:%SZ >> $O/when.txt
{ git -C $M status --porcelain -- runkit/stage1-78b | grep -v '^ M ' | grep -v 'runpod_v2_pods_openapi_extract.json$'
  find $M/runkit -newer $O/.start -type f
  echo "main checkout: files new or written during the calls are listed above (none expected)"; } > $O/main-after.txt 2>&1
rm -f $O/.start
grep -h '^exit' $O/*.out | sort | uniq -c
