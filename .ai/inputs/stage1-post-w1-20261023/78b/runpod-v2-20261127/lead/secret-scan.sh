#!/bin/zsh
# Scan the given folders/files for the account's real secrets (by value, never printed) and common token shapes.
# Exit 1 if anything is found. Usage: secret-scan.sh PATH...
. ~/.config/attribution/secrets.env
HF="$(grep '^HF_TOKEN=' ~/.config/attribution/secrets.env | cut -d= -f2- | tr -d '"' | tr -d "'")"
found=0
for v in "$RUNPOD_OPERATOR_API_KEY" "$HF"; do
  [ -n "$v" ] || continue
  hits=$(grep -rlF -- "$v" "$@" 2>/dev/null)
  if [ -n "$hits" ]; then echo "REAL SECRET VALUE FOUND in:"; echo "$hits"; found=1; fi
done
shape=$(grep -rnoE 'rpa_[A-Za-z0-9]{20,}|hf_[A-Za-z0-9]{30,}|ghp_[A-Za-z0-9]{30,}|sk-ant-[A-Za-z0-9_-]{20,}|AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY-----' "$@" 2>/dev/null | cut -c1-160)
if [ -n "$shape" ]; then echo "TOKEN-SHAPED STRINGS:"; echo "$shape"; found=1; fi
mail=$(grep -rnoE '[A-Za-z0-9._%+-]+@(gmail|yahoo|outlook|hotmail|proton)\.[a-z]+' "$@" 2>/dev/null | sort -u | head -20)
if [ -n "$mail" ]; then echo "EMAIL ADDRESSES:"; echo "$mail"; found=1; fi
[ $found = 0 ] && echo "scan clean"
exit $found
