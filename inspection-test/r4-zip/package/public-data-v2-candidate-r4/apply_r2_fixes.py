#!/usr/bin/env python3
"""Apply the r2 fixes to the r1 public data (in this directory).

Context: Sora's r1 re-inspection (2026-12-05) raised four additional
points. Two of them require changes to the public JSON data; both are
implemented here as an explicit, auditable patch step, applied AFTER
`apply_r1_fixes.py`:

    python3 generate_public_data_v2.py
    python3 emit_rights_ledger_v2.py
    python3 apply_r1_fixes.py
    python3 apply_r2_fixes.py
    python3 verify_public_package_v2.py

Every replacement is asserted against the exact r1 text; the script
aborts if a target string is not found, so a silent no-op is impossible.

Fixes:
  1. (Inspection point 2) seoritsuhime SRC-000004 (倭姫命世記): the
     edition label said 『国史大系』第7巻（吉川弘文館）, but the text
     actually collated in the underlying research was the Keizai
     Zasshisha edition of Kokushi Taikei vol. 7 (Meiji 31 / 1898),
     consulted through the National Diet Library Digital Collections
     (pid/991097, DOI 10.11501/991097; IIIF frames 229 and 263 visually
     confirmed). The Yoshikawa Kobunkan revised edition was NOT used
     (it is restricted to on-site access at the NDL). Correct the
     edition label in the source record and in the two claim source
     entries (CLM-000009, CLM-000010) to match the edition actually
     used; the `url` (pid/991097) is unchanged and now consistent.
     Evidence: ~/workspace/seoritsuhime/evidence-access-index-2026-12-02.md
     (sections 2 and 3), collation-lineage2-2026-11-29.md,
     research3-supplement-2026-11-29.md.
  2. (Inspection point 4) seoritsuhime CLM-000007 scope: the v18 scope
     names "agreement of the reading (ハヤアキツヒメ)" as part of the
     basis, but no source confirming that reading for 「速開都咩」 could
     be found (the Rekihaku TEI critical text gives the notation only;
     the Kokugakuin Jinmei database reads it はやあきつめ). Limit the
     public scope so it no longer asserts the reading agreement as an
     established basis (documented public-side exception vs v18).
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))

OLD_EDITION = "『国史大系』第7巻（吉川弘文館）"
NEW_EDITION = "『国史大系』第7巻（経済雑誌社、明治31年）国立国会図書館デジタルコレクション"

OLD_SCOPE = ("名前の読み（ハヤアキツヒメ）の一致と水に関わる役割の近さが根拠であり、"
             "一次資料に同一と明示する記述はない。同一視の可否は未確定のまま扱う。")
NEW_SCOPE = ("名の音の近さ（速開都咩と速秋津比賣）と水に関わる役割の近さが根拠である。"
             "ただし『速開都咩』の読みは、確認した資料（歴博TEI校訂本文・研究資料）では"
             "明記されておらず、読みの一致自体は根拠として確定できない。"
             "一次資料に同一と明示する記述はない。同一視の可否は未確定のまま扱う。")


def main():
    path = os.path.join(HERE, "seoritsuhime.public.json")
    raw = open(path, encoding="utf-8").read()
    n = raw.count(OLD_EDITION)
    if n != 3:
        raise SystemExit(f"ABORT: expected 3 occurrences of the old edition "
                         f"label in seoritsuhime.public.json, found {n}")
    raw = raw.replace(OLD_EDITION, NEW_EDITION)
    if OLD_SCOPE not in raw:
        raise SystemExit("ABORT: CLM-000007 scope target not found")
    raw = raw.replace(OLD_SCOPE, NEW_SCOPE)
    data = json.loads(raw)
    with open(path, "w") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    print("seoritsuhime: r2 fixes applied (edition x3, CLM-000007 scope)")

    for theme in ("haraedo", "amanoiwato"):
        blob = open(os.path.join(HERE, f"{theme}.public.json"), encoding="utf-8").read()
        if OLD_EDITION in blob or OLD_SCOPE in blob:
            raise SystemExit(f"ABORT: unexpected r2 target found in {theme}")
        print(f"{theme}: no r2 targets (unchanged)")

    print("apply_r2_fixes: done")


if __name__ == "__main__":
    main()
