#!/bin/sh
set -eu
cd "$(dirname "$0")"
lean_bin=$(printenv LEAN || printf lean)
version=$(sed 's/.*:v//' lean-toolchain)
actual=$("$lean_bin" --version)
echo "$actual"
case "$actual" in
  "Lean (version $version,"*) ;;
  *) echo "Expected Lean $version" >&2; exit 1 ;;
esac
report=$(mktemp)
trap 'rm -f "$report"' EXIT
"$lean_bin" -DwarningAsError=true formal/ConvexIntersectionChecks.lean > "$report"
cat "$report"
diff -u AXIOMS.txt "$report"
# search.py imports verify.py, running the original suite before the new tests.
python3 -B audit/search.py
