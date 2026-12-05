#!/usr/bin/env python3
"""Generic ZIP handoff verification for TEAM JOKER inspection packages.

Reads job.json next to this script:
  name              - label for the results folder
  b64_path          - repo-relative path of the base64-encoded ZIP
  expected_size     - expected decoded size in bytes
  expected_sha256   - expected SHA-256 of the decoded ZIP
  files_sha256_path - optional repo-relative path of a per-file SHA-256 list
                      (lines: "<sha256>  <path>", paths as stored inside the ZIP)

Writes results/<name>/result.txt and exits 0 only if every check passes.
"""
import base64, hashlib, json, os, sys, zipfile
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]  # repo root (inspection-test/ is at root)
HERE = Path(__file__).resolve().parent

def main() -> int:
    job = json.loads((HERE / "job.json").read_text(encoding="utf-8"))
    name = job["name"]
    out_dir = HERE / "results" / name
    out_dir.mkdir(parents=True, exist_ok=True)
    lines, ok = [], True
    lines.append(f"job: {name}")
    lines.append(f"verified_at_utc: {datetime.now(timezone.utc).isoformat()}")
    lines.append(f"commit: {os.environ.get('GITHUB_SHA', 'local')}")
    lines.append(f"run_id: {os.environ.get('GITHUB_RUN_ID', 'local')}")
    def check(label, cond, detail=""):
        nonlocal ok
        lines.append(f"{'PASS' if cond else 'FAIL'}: {label}" + (f" ({detail})" if detail else ""))
        ok = ok and cond

    b64_file = ROOT / job["b64_path"]
    raw = base64.b64decode(b64_file.read_text(encoding="utf-8"))
    check("decoded size", len(raw) == int(job["expected_size"]), f"{len(raw)} bytes")
    digest = hashlib.sha256(raw).hexdigest()
    check("sha256", digest == job["expected_sha256"], digest)

    tmp_zip = Path("/tmp/pkg.zip")
    tmp_zip.write_bytes(raw)
    extract_dir = Path("/tmp/unzipped")
    with zipfile.ZipFile(tmp_zip) as z:
        bad = z.testzip()
        names = [n for n in z.namelist() if not n.endswith("/")]
        unsafe = [n for n in names if n.startswith("/") or ".." in Path(n).parts]
        check("no path traversal entries", not unsafe, ", ".join(unsafe) if unsafe else "all safe")
        if unsafe:
            lines.append("RESULT: FAIL")
            (out_dir / "result.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
            print("\n".join(lines))
            return 1
        z.extractall(extract_dir)
    check("zip integrity", bad is None, f"{len(names)} files")

    if job.get("files_sha256_path"):
        listed = {}
        for line in (ROOT / job["files_sha256_path"]).read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            h, p = line.split(None, 1)
            listed[p.strip()] = h.strip()
        actual = {}
        for n in names:
            actual[n] = hashlib.sha256((extract_dir / n).read_bytes()).hexdigest()
        check("file set matches list", set(actual) == set(listed),
              f"listed {len(listed)} / actual {len(actual)}")
        mismatched = [p for p in listed if p in actual and actual[p] != listed[p]]
        check("per-file sha256", not mismatched, ", ".join(mismatched) if mismatched else "all match")

    lines.append(f"RESULT: {'PASS' if ok else 'FAIL'}")
    (out_dir / "result.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    return 0 if ok else 1

if __name__ == "__main__":
    sys.exit(main())
