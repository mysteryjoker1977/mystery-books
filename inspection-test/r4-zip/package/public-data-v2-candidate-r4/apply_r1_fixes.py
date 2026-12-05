#!/usr/bin/env python3
"""Apply the r1 fixes to the v2 candidate public data (in this directory).

Context: Sora's independent inspection (2026-12-05) returned
"要修正・保留" for the v2 candidate package. The required fixes are
implemented here as an explicit, auditable patch step on top of the
v2 generator output, instead of editing the generated JSON by hand.

Run AFTER `generate_public_data_v2.py` (which regenerates the three
*.public.json files from the v18 snapshot) and BEFORE verification:

    python3 generate_public_data_v2.py
    python3 apply_r1_fixes.py
    python3 verify_public_package_v2.py

Every replacement is asserted against the exact v2 text; the script
aborts if a target string is not found, so a silent no-op is impossible.

Fixes:
  1. Remove every public mention derived from the unverified Wikisource
     transcription (the notation 「速開都比咩」 and the words
     「Wikisource」 / 「未再現転写」) from the three public JSON files:
       - seoritsuhime CLM-000007 statement -> Sora's proposed wording
         (documented public-side exception vs v18).
       - seoritsuhime CLM-000007 history summary (2026-12-04,
         inspection_correction, 3rd entry): transcription mention
         removed from the public summary (recorded in the report).
       - seoritsuhime CLM-000005 scope: the transcription-derived name
         is no longer spelled out.
       - seoritsuhime ENT-000003 name_note / display_name_note:
         reduced to the notation confirmed in the adopted text (TEI).
       - haraedo ENT-000002 name_note / display_name_note: same.
       - haraedo CLM-000004 scope: reduced to the adopted notation.
       - haraedo CLM-000008 statement + absence_record.search_terms:
         public scope limited to 「速開都咩」 (documented public-side
         exception vs v18).
  2. Add a `url` field (original-text reference URL, distinct from the
     licence URL inside the attribution text) to source records where a
     stable official/public URL was verified over HTTP on 2026-12-05:
       - Oharae (Engishiki vol. 8): Rekihaku digital Engishiki viewer
         https://khirin-t.rekihaku.ac.jp/engishiki/viewer/8/
       - Yamatohime no Mikoto Seiki (Kokushi Taikei vol. 7): National
         Diet Library Digital Collections persistent ID
         https://dl.ndl.go.jp/info:ndljp/pid/991097
     Kojiki and Nihon Shoki source records intentionally get NO url:
     no official/public reference URL for the actual editions used was
     confirmed (see generation-report.md for the reasons).
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
THEMES = ["seoritsuhime", "haraedo", "amanoiwato"]

ENGISHIKI_VIEWER_URL = "https://khirin-t.rekihaku.ac.jp/engishiki/viewer/8/"
KOKUSHI_TAIKEI_URL = "https://dl.ndl.go.jp/info:ndljp/pid/991097"
SOURCE_URLS = {
    "seoritsuhime:SRC-000003": ENGISHIKI_VIEWER_URL,   # 大祓詞（延喜式巻八）
    "seoritsuhime:SRC-000004": KOKUSHI_TAIKEI_URL,     # 倭姫命世記（国史大系第7巻）
    "haraedo:SRC-000001": ENGISHIKI_VIEWER_URL,        # 大祓詞（延喜式巻八）
}

FORBIDDEN = ["Wikisource", "未再現転写", "速開都比咩"]


def replace_exact(text, old, new, label):
    if old not in text:
        raise SystemExit(f"ABORT: target not found for {label}")
    if text.count(old) != 1:
        raise SystemExit(f"ABORT: target not unique for {label} ({text.count(old)} hits)")
    return text.replace(old, new)


def main():
    for theme in THEMES:
        path = os.path.join(HERE, f"{theme}.public.json")
        data = json.load(open(path))
        claims = {c["id"]: c for c in data["claims"]}
        entities = {e["id"]: e for e in data["entities"]}

        if theme == "seoritsuhime":
            c7 = claims["seoritsuhime:CLM-000007"]
            c7["statement"] = replace_exact(
                c7["statement"],
                "大祓詞の速開都咩（Wikisource日本語版の未再現転写に見られる表記では「速開都比咩」）と古事記の速秋津比賣（通用表記：速秋津比売）については、同一神とみる仮説を立てることはできるが、同一性は資料だけでは確定できない",
                "大祓詞の『速開都咩』と古事記の『速秋津比賣』については、同一神とみる仮説を立てることはできるが、同一性は資料だけでは確定できない",
                "seoritsuhime CLM-000007 statement")
            hist = c7["evaluation"]["history"]
            target = next(h for h in hist
                          if h["date"] == "2026-12-04"
                          and h["trigger"] == "inspection_correction"
                          and "転写" in h["summary"])
            target["summary"] = replace_exact(
                target["summary"],
                "検収時の見直し：転写に見られる表記であることを明示する形に改め、確立した別名とは読めない文面にした。あわせて転写の出典を、識別のためにのみ参照する条件で根拠に追加。根拠C・未解決は維持",
                "検収時の見直し：表記の位置づけを明示する形に改め、確立した別名とは読めない文面にした。根拠C・未解決は維持",
                "seoritsuhime CLM-000007 history summary")
            c5 = claims["seoritsuhime:CLM-000005"]
            c5["scope"] = replace_exact(
                c5["scope"],
                "速開都比咩については、古事記に同音に近い速秋津比売が現れるため本Claimの対象に含めない（同一視は別途CLM-000007で扱う）。",
                "速開都咩の別表記については、古事記に同音に近い速秋津比売が現れるため本Claimの対象に含めない（同一視は別途CLM-000007で扱う）。",
                "seoritsuhime CLM-000005 scope")
            e3 = entities["seoritsuhime:ENT-000003"]
            e3["name_note"] = replace_exact(
                e3["name_note"],
                "代表表記は延喜式巻八TEI本文の表記「速開都咩」。「速開都比咩」はWikisource日本語版の転写に見られる表記で、研究ノートとしてのみ記録する（根拠未確認・公開保留。再現性のある根拠が確保されるまで、代表表記・表示名・別名には用いない）。",
                "代表表記は延喜式巻八TEI本文の表記「速開都咩」。",
                "seoritsuhime ENT-000003 name_note")
            e3["display_name_note"] = replace_exact(
                e3["display_name_note"],
                "表示名もTEI本文で確認できる表記「速開都咩」に従う。「速開都比咩」は一般に用いられる表記だが、その根拠として確認できるのはWikisource日本語版の転写のみで再現性のある根拠が未確認のため公開保留とし、表示名には採用しない。",
                "表示名も延喜式巻八TEI本文で確認できる表記「速開都咩」に従う。",
                "seoritsuhime ENT-000003 display_name_note")

        if theme == "haraedo":
            e2 = entities["haraedo:ENT-000002"]
            e2["name_note"] = replace_exact(
                e2["name_note"],
                "代表表記は延喜式巻八TEI本文の表記「速開都咩」。「速開都比咩」はWikisource日本語版の転写に見られる表記で、研究ノートとしてのみ記録する（根拠未確認・公開保留。再現性のある根拠が確保されるまで、代表表記・表示名・別名には用いない）。",
                "代表表記は延喜式巻八TEI本文の表記「速開都咩」。",
                "haraedo ENT-000002 name_note")
            e2["display_name_note"] = replace_exact(
                e2["display_name_note"],
                "表示名もTEI本文で確認できる表記「速開都咩」に従う。「速開都比咩」は一般に用いられる表記だが、その根拠として確認できるのはWikisource日本語版の転写のみで再現性のある根拠が未確認のため公開保留とし、表示名には採用しない。",
                "表示名も延喜式巻八TEI本文で確認できる表記「速開都咩」に従う。",
                "haraedo ENT-000002 display_name_note")
            c4 = claims["haraedo:CLM-000004"]
            c4["scope"] = replace_exact(
                c4["scope"],
                "表記は本文の「速開都咩」に限り、通用表記「速開都比咩」は再現性のある根拠が確保されるまで用いない。",
                "表記は本文の「速開都咩」に限る。",
                "haraedo CLM-000004 scope")
            c8 = claims["haraedo:CLM-000008"]
            c8["statement"] = replace_exact(
                c8["statement"],
                "速開都比咩・速開都咩のいずれの表記でも、この神の名は古事記・日本書紀の本文に現れない",
                "速開都咩の表記でも、この神の名は古事記・日本書紀の本文に現れない",
                "haraedo CLM-000008 statement")
            terms = c8["absence_record"]["search_terms"]
            if "速開都比咩" not in terms:
                raise SystemExit("ABORT: haraedo CLM-000008 search_terms lacks the target term")
            c8["absence_record"]["search_terms"] = [t for t in terms if t != "速開都比咩"]

        for s in data["sources"]:
            url = SOURCE_URLS.get(s["id"])
            if url:
                s["url"] = url

        blob = json.dumps(data, ensure_ascii=False)
        found = [w for w in FORBIDDEN if w in blob]
        if found:
            raise SystemExit(f"ABORT: forbidden strings remain in {theme}: {found}")
        with open(path, "w") as f:
            json.dump(data, f, ensure_ascii=False, indent=1)
        print(f"{theme}: r1 fixes applied, forbidden strings absent")

    print("apply_r1_fixes: done")


if __name__ == "__main__":
    main()
