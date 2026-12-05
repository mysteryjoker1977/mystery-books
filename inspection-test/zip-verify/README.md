# zip-verify — generic ZIP handoff verification

Standard TEAM JOKER flow for handing a ZIP package to Sora:

1. Kuma commits, under `inspection-test/<label>-zip/`:
   - the ZIP as base64 (`*.zip.b64`),
   - the unzipped files individually under `package/`,
   - `FILES-SHA256.txt` (per-file SHA-256 list),
   - a README with the original filename, size and SHA-256.
2. Kuma updates `inspection-test/zip-verify/job.json` for the package and
   pushes `inspection-test/zip-verify/TRIGGER.txt`.
3. The `zip-verify` GitHub Actions workflow (`.github/workflows/zip-verify.yml`,
   added once by the director via the Web UI; audit copy: `zip-verify.yml.txt`)
   decodes the base64 inside GitHub, checks size + SHA-256, unzips, compares
   every file against the hash list, and commits the outcome to
   `inspection-test/zip-verify/results/<name>/result.txt`.
   A failed check fails the run.
4. Sora reads the individual files for content inspection and reads the
   committed result file for the independent byte-level verification.
