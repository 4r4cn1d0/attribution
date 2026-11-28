#!/bin/bash
# VX-4's refusal as a real process exit code: budget.py check in a scratch copy of the kit, a sibling kit folder that
# records the same pod id. Arguments: S PY
S="$1"; PY="$2"; P="$S/probe-proc/tmp"; K="$S/C/runkit/stage1-78b"
rm -rf "$S/probe-proc"; mkdir -p "$P/stage1-olmo/hosts/h1" "$P/family-probe-s78-probe"
( cd "$K" && tar -cf - --exclude tests --exclude __pycache__ . ) | ( cd "$P/family-probe-s78-probe" && tar -xf - )
KIT="$P/family-probe-s78-probe"; mkdir -p "$KIT/hosts/h1"
GOOD='2099-01-01T00:00:00+00:00'
run() {  # label, status, cap here, cap in the sibling
  printf '{"id": "pod-twice", "name": "recorded-twice", "cap_stop_utc": "%s"}\n' "$3" > "$KIT/hosts/h1/pod.json"
  printf '{"id": "pod-twice", "name": "recorded-twice", "cap_stop_utc": "%s"}\n' "$4" > "$P/stage1-olmo/hosts/h1/pod.json"
  rm -f "$KIT/budget-checks.jsonl"
  out=$(RUNPOD_OPERATOR_API_KEY=synthetic-probe-key PYTHONDONTWRITEBYTECODE=1 "$PY" -B "$S/scripts/proc_driver.py" "$KIT" "$2" check 1 1.85 2>"$S/out/proc-err.txt"); code=$?
  last=$(tail -1 "$S/out/proc-err.txt" | cut -c1-70)
  lines=0; [ -f "$KIT/budget-checks.jsonl" ] && lines=$(wc -l < "$KIT/budget-checks.jsonl" | tr -d ' ')
  echo "$1 | status $2 | exit $code | stdout: ${out:0:110} | stderr last: $last | budget-checks lines: $lines"
}
for st in RUNNING EXITED; do
  run "control: two readable caps"        $st "$GOOD" '2099-01-02T00:00:00+00:00'
  run "no zone, bad cap in this kit"      $st '2099-01-01T00:00:00' "$GOOD"
  run "no zone, bad cap in the sibling"   $st "$GOOD" '2099-01-01T00:00:00'
  run "not a time, bad cap in this kit"   $st 'not a time' "$GOOD"
  run "not a time, bad cap in the sibling" $st "$GOOD" 'not a time'
  run "BOTH caps without a zone"          $st '2099-01-01T00:00:00' '2099-01-02T00:00:00'
done
rm -rf "$S/probe-proc"
