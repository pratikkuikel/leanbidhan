#!/usr/bin/env bash
# Nothing assumed: no sorry, no native code in proofs, no new axioms, in any Lean file;
# every Part has its replay theorem; and the main theorems rest only on Lean's standard axioms.
# Works with BSD (macOS) and GNU grep alike.
set -euo pipefail
cd "$(dirname "$0")/.."
files=$(find Leanbidhan Leanbidhan.lean Audit.lean -name '*.lean')
if grep -nE '\bsorry\b|native_decide|^[[:space:]]*axiom[[:space:]]|@\[extern|skipKernelTC|ofReduceBool' $files; then
  echo "FAIL: a forbidden construct"; exit 1
fi
# implemented_by in one place only: the elaborator behind `cite`, whose answer the kernel checks again
impl=$(grep -ln 'implemented_by' $files | sort | tr '\n' ' ')
[ "$impl" = "Leanbidhan/Kernel/Cite.lean " ] || { echo "FAIL: unexpected implemented_by in: $impl"; exit 1; }
for f in Leanbidhan/Const/*.lean; do
  grep -qE '_ok : .*\.all Article\.ok = true := by decide \+kernel' "$f" || { echo "FAIL: no replay theorem in $f"; exit 1; }
done
out=$(lake env lean Audit.lean)
echo "$out"
# every axiom named in the output must be one of Lean's three standard ones
extra=$(echo "$out" | grep -oE '\[[^]]*\]' | tr -d '[] ' | tr ',' '\n' | grep -v '^$' | grep -vxE 'propext|Classical\.choice|Quot\.sound' || true)
[ -z "$extra" ] || { echo "FAIL: unexpected axioms: $extra"; exit 1; }
echo "audit passed: $(echo "$files" | wc -l | tr -d ' ') Lean files"
