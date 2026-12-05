# ERRATA — r4 candidate package (noted 2026-12-05)

Director's decision (2026-12-05): the r4 artifacts are NOT modified.
This package was verified as-is (zip-verify: all PASS, see
`inspection-test/zip-verify/results/r4-candidate/result.txt`); rewriting
verified artifacts would break the correspondence between the record and
the files. The items below are recorded as errata instead.

## Known inconsistencies (internal layers only)

1. **倭姫命世記 edition notation.** The public JSON source record
   (seoritsuhime:SRC-000004) registers the 経済雑誌社・明治31年 edition
   (国立国会図書館デジタルコレクション), while `quotation-review.json`
   (CLM-000009 / CLM-000010) and the rights-ledger generator code cite
   『国史大系』第7巻（吉川弘文館）pp.498-499 as the text layer.
   The collation was performed against the 国史大系 digital text; the
   registered source is the NDL edition of the same work.
2. **Stale Wikisource notes.** `rights-ledger.json` and generator
   comments retain an older note about a Wikisource transcription in
   connection with CLM-000007's statement; the r4 public JSON statement
   itself does not match that old description.

## Scope

- The published r5 data and the live site are unaffected: public-facing
  source attribution follows the public JSON (経済雑誌社／NDL) consistently.
- The same notation pattern also remains in r5's internal review layer
  (quotation-review / rights-ledger); it is not an r4-only defect.

## Deferred decision

Which edition the quotation attribution should be unified to is a
source-registration decision. It is recorded as a **prerequisite task
for the next package (r6)**: before generation, unify the edition
notation across source registration, quotation review, and rights
ledger, with Sora's confirmation.
