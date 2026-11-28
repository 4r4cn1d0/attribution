#!/bin/zsh
# R-93/R-94 merge (GI XII, 28 Nov 2026): copy the final bytes of the RunPod REST v2 change from the build worktree into
# MAIN by explicit path, over the round-3 merge. Refuse when MAIN's file is neither the round-3 merge's bytes (the
# first merge's list) nor, for a file that merge did not touch, the worktree base's bytes; refuse a file that the
# worktree no longer changes (a revert needs a hand step). cmp each copy; list each with SHA-256.
set -e
M=/Users/spiderishi/Coding/attribution; W=$1; FIRST=$2; L=$3; BASE=5469c6a; : > $L/merge-list-2.txt
cut -d' ' -f3 $FIRST | sort > $L/.first-paths
git -C $W status --porcelain --untracked-files=all | grep -v ' tmp/' | grep -v '__pycache__' \
  | grep -v 'account-latest.json$' | grep -v 'budget-checks.jsonl$' > $L/.now
awk '{print $2}' $L/.now | sort > $L/.now-paths
gone=$(comm -23 $L/.first-paths $L/.now-paths)
[ -z "$gone" ] || { echo "NO LONGER CHANGED IN THE WORKTREE: $gone"; exit 1; }
while read -r st p; do
  first=$(awk -v p="$p" '$3 == p {print $2}' $FIRST)
  if [ -n "$first" ]; then
    [ "$(shasum -a 256 "$M/$p" | cut -c1-64)" = "$first" ] || { echo "MAIN CHANGED SINCE THE FIRST MERGE $p"; exit 1; }
  else
    case "$st" in
      M) git -C $M diff --quiet $BASE -- "$p" || { echo "MAIN CHANGED $p"; exit 1; } ;;
      "??") if [ -e "$M/$p" ] && ! cmp -s "$W/$p" "$M/$p"; then echo "CLASH $p"; exit 1; fi ;;
      *) echo "UNHANDLED STATUS $st $p"; exit 1 ;;
    esac
  fi
  mkdir -p "$(dirname "$M/$p")"; cp -p "$W/$p" "$M/$p"; cmp "$W/$p" "$M/$p"
  same=$([ "$(shasum -a 256 "$M/$p" | cut -c1-64)" = "$first" ] && echo same-as-first || echo new-bytes)
  echo "$st $(shasum -a 256 "$M/$p" | cut -c1-64) $p $same" >> $L/merge-list-2.txt
done < $L/.now
rm -f $L/.first-paths $L/.now-paths $L/.now
wc -l < $L/merge-list-2.txt
