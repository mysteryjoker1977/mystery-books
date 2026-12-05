#!/usr/bin/env bash
# TEAM JOKER — r5 public-data package verifier runner.
# Reproduces the local layout the verifier expects, runs it in this
# clean checkout, and writes results under inspection-test/r5/run/results/.
set -uo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)"
cd "$ROOT"

PKG_SRC="inspection-test/r5/package"
SNAP_SRC="inspection-test/r5/prototype-v18"
PKG_DST="files/pkg"
SNAP_DST="hidden_files/snapshots/phase0-snapshot-v18-2026-12-05"
RESULTS="inspection-test/r5/run/results"

mkdir -p "$PKG_DST" "$SNAP_DST" "$RESULTS"
cp -a "$PKG_SRC/." "$PKG_DST/"
cp -a "$SNAP_SRC/." "$SNAP_DST/"

LOG="$RESULTS/run-log.txt"
{
  echo "=== TEAM JOKER r5 verifier run (GitHub Actions clean environment) ==="
  echo "date_utc: $(date -u '+%Y-%m-%dT%H:%M:%SZ')"
  echo "runner_os: $(uname -srm)"
  echo "python: $(python3 --version 2>&1)"
  echo "layout: $PKG_SRC -> $PKG_DST ; $SNAP_SRC -> $SNAP_DST"
  echo "--- verifier output (stdout+stderr) ---"
} > "$LOG"

( cd "$PKG_DST" && python3 verify_public_package_v2.py ) >> "$LOG" 2>&1
VCODE=$?

{
  echo "--- end of verifier output ---"
  echo "verifier_exit_code: $VCODE"
} >> "$LOG"

python3 - "$PKG_SRC" "$RESULTS/per-file-hashes.txt" <<'PYEOF'
import hashlib, json, os, sys
pkg, out = sys.argv[1], sys.argv[2]
manifest = json.load(open(os.path.join(pkg, "MANIFEST.json"), encoding="utf-8"))
listed = manifest.get("files", {})
names = sorted(n for n in os.listdir(pkg) if os.path.isfile(os.path.join(pkg, n)))
lines = []
lines.append("# r5 package per-file SHA-256 (computed in the clean runner) vs package MANIFEST.json")
lines.append("# columns: filename<TAB>bytes<TAB>actual_sha256<TAB>manifest_sha256<TAB>verdict")
n_match = n_mismatch = n_not_listed = 0
for name in names:
    path = os.path.join(pkg, name)
    data = open(path, "rb").read()
    h = hashlib.sha256(data).hexdigest()
    if name == "MANIFEST.json":
        lines.append(f"{name}\t{len(data)}\t{h}\t-\tSELF (MANIFEST.json is not listed in its own files table)")
    elif name in listed:
        exp = listed[name]
        ok = (h == exp["sha256"] and len(data) == exp["bytes"])
        if ok:
            n_match += 1
        else:
            n_mismatch += 1
        lines.append(f"{name}\t{len(data)}\t{h}\t{exp['sha256']}\t{'MATCH' if ok else 'MISMATCH'}")
    else:
        n_not_listed += 1
        lines.append(f"{name}\t{len(data)}\t{h}\t-\tNOT LISTED IN MANIFEST")
missing = [n for n in listed if not os.path.isfile(os.path.join(pkg, n))]
for n in missing:
    lines.append(f"{n}\t-\t-\t{listed[n]['sha256']}\tMISSING IN PACKAGE")
lines.append(f"# summary: files_in_package={len(names)} manifest_listed={len(listed)} match={n_match} mismatch={n_mismatch} missing={len(missing)} not_listed={n_not_listed}")
open(out, "w", encoding="utf-8").write("\n".join(lines) + "\n")
print("\n".join(lines))
bad = n_mismatch + len(missing) + n_not_listed
if bad:
    print(f"# per-file check FAILED: mismatch={n_mismatch} missing={len(missing)} not_listed={n_not_listed}", file=sys.stderr)
    sys.exit(1)
PYEOF
HCODE=$?
echo "per_file_hashes_exit_code: $HCODE" >> "$LOG"
if [ "$VCODE" -ne 0 ] || [ "$HCODE" -ne 0 ]; then
  RCODE=1
else
  RCODE=0
fi
echo "runner_exit_code: $RCODE" >> "$LOG"
echo "runner finished: verifier_exit_code=$VCODE per_file_hashes_exit_code=$HCODE runner_exit_code=$RCODE"
# Exit non-zero on any failure so the workflow job is marked failed.
# Both result files are already written above, and the workflow's
# commit step runs with if: always(), so results are committed either way.
exit $RCODE
