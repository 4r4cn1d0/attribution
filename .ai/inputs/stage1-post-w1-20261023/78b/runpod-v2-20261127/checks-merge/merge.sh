#!/bin/zsh
# R-91/R-92 merge (GI XII, 28 Nov 2026): copy the RunPod REST v2 change from the build worktree into MAIN by explicit
# path; refuse a clash, a deletion or a MAIN change since the worktree's base; cmp each copy; list each with SHA-256.
set -e
M=/Users/spiderishi/Coding/attribution; W=$1; L=$2; BASE=5469c6a; : > $L/merge-list.txt
git -C $W status --porcelain --untracked-files=all | grep -v ' tmp/' | grep -v '__pycache__' \
  | grep -v 'account-latest.json$' | grep -v 'budget-checks.jsonl$' | while read -r st p; do
  case "$st" in
    M) git -C $M diff --quiet $BASE -- "$p" || { echo "MAIN CHANGED $p"; exit 1; } ;;
    "??") if [ -e "$M/$p" ] && ! cmp -s "$W/$p" "$M/$p"; then echo "CLASH $p"; exit 1; fi ;;
    *) echo "UNHANDLED STATUS $st $p"; exit 1 ;;
  esac
  mkdir -p "$(dirname "$M/$p")"; cp -p "$W/$p" "$M/$p"; cmp "$W/$p" "$M/$p"
  echo "$st $(shasum -a 256 "$M/$p" | cut -c1-64) $p" >> $L/merge-list.txt
done
wc -l < $L/merge-list.txt
