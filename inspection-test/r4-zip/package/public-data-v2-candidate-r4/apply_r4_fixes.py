#!/usr/bin/env python3
"""Apply the r4 fixes to the r3 public data (in this directory).

Context: Sora's r3 re-inspection (2026-12-05, additional points 1-2)
asked for two more refinements of seoritsuhime CLM-000007, both about
separating what the primary texts actually say from interpretation:

  1. The r3 scope called 速開都咩 a 「水の女神」 ("water goddess") and
     速秋津比賣 a 「水門の女神」 ("goddess of the water gate"). The
     Oharae quotation itself only records the ACT: 速開都咩 swallows
     the sins carried out to the sea. Classifying her as a "water
     goddess" is interpretation. Likewise the Kojiki calls the pair
     「水戸の神」; calling 速秋津比賣 a "water goddess" goes beyond
     the text. The r4 scope therefore restates (b) as the act itself
     and (c) as what the Kojiki passage actually records (the pair are
     「水戸の神」 who divide the rivers and seas and give birth to the
     water-dividing deities -- Kojiki, Kami-musubi passage, corpus
     kojiki.txt lines 100-101), and states explicitly that treating
     (b)/(c) as a "similarity of water-related roles" is itself an
     interpretation.
  2. The r1 statement ("a hypothesis of identity can be maintained,
     but identity cannot be established from the sources alone") can
     read as positively endorsing the hypothesis relative to its weak
     basis. The r4 statement separates the EXISTENCE of the
     identification view from primary-source SUPPORT: the view exists
     in later reference works (the Kodansha 日本人名大辞典 describes
     速秋津比売神 as appearing in the Oharae under the name 速開都比咩
     -- i.e. as the same deity; Aoki Kigen's norito research also
     presupposes the correspondence), while the Kokugakuin shinmei
     database takes the opposite view (a different deity). Project H
     research (research2-hayakitsu-2026-11-29.md, article-final
     section 4-3) confirms this distribution of sources, so the
     statement is worded to carry the confirmable range inside
     itself. The grades (C / unresolved) are unchanged. This is a
     further public-side statement exception (v18 is NOT changed).

This patch is applied AFTER `apply_r3_fixes.py`:

    python3 generate_public_data_v2.py
    python3 emit_rights_ledger_v2.py
    python3 apply_r1_fixes.py
    python3 apply_r2_fixes.py
    python3 apply_r3_fixes.py
    python3 apply_r4_fixes.py
    python3 emit_diff_csv.py
    python3 verify_public_package_v2.py

Every replacement is asserted against the exact r3 text; the script
aborts if a target is not found, so a silent no-op is impossible.

Scope of the 「水の女神」 scan (recorded judgment): the classification
phrases 「水の女神」 / 「水門の女神」 occurred in the public JSONs
only inside this scope. Entity summaries were checked and kept
unchanged: seoritsuhime ENT-000002's summary 「古事記に現れる水門の神」
tracks the Kojiki's own designation 「水戸の神」 (and is identical to
v18), and the 女神 in the amanoiwato entity summaries is a plain
gender descriptor for Amaterasu / Ama-no-Uzume, not a classification
of the two deities at issue.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))

OLD_STATEMENT7 = ("大祓詞の『速開都咩』と古事記の『速秋津比賣』については、"
                  "同一神とみる仮説を立てることはできるが、同一性は資料だけでは確定できない")
NEW_STATEMENT7 = ("大祓詞の『速開都咩』と古事記の『速秋津比賣』を同一神とする見方"
                  "（事典類に同一の神として記述するものがある）については、"
                  "根拠として確認できるのは神名の表記の一部（「速」）の共通と、"
                  "水に関わる役割の類似（解釈）にとどまり、一次資料から同一性は導けない")

OLD_SCOPE7 = ("根拠として確認できるのは次の範囲に限る。"
              "(a) 両名とも「速」で始まる神名であること。"
              "(b) 大祓詞の速開都咩は、海へ持ち出された罪を呑む水の女神として記されること（根拠CLM-000008）。"
              "(c) 古事記の速秋津比賣は水門の女神であること（根拠CLM-000006）。"
              "すなわち、神名の表記の一部（「速」）の共通と、水に関わる役割の近さが根拠であり、仮説としては弱い。"
              "「速開都咩」の読みは、確認した資料（歴博TEI校訂本文・研究資料）では明記されておらず、"
              "読みの一致は根拠として確定できない。"
              "一次資料に同一と明示する記述はない。同一視の可否は未確定のまま扱う。")
NEW_SCOPE7 = ("根拠として確認できるのは次の範囲に限る。"
              "(a) 両名とも「速」で始まる神名であること。"
              "(b) 大祓詞の速開都咩は、海へ持ち出された罪を呑む神として記されること（根拠CLM-000008）。"
              "(c) 古事記の速秋津比賣は、速秋津日子とともに「水戸の神」とされ、河海を持ち分けて水分の神々を生んだと記されること（根拠CLM-000006）。"
              "なお、(b)(c)の記述から両者を水に関わる神とみなし、その役割に類似を認めるのは解釈であり、"
              "根拠は神名の表記の一部（「速」）の共通と、その解釈上の類似にとどまる。仮説としては弱い。"
              "「速開都咩」の読みは、確認した資料（歴博TEI校訂本文・研究資料）では明記されておらず、"
              "読みの一致は根拠として確定できない。"
              "同一視は後世の事典類の記述などに見られるが、別の神と考える見方もあり、二次資料の扱いも割れている。"
              "一次資料に同一と明示する記述はない。同一視の可否は未確定のまま扱う。")


def load(theme):
    path = os.path.join(HERE, f"{theme}.public.json")
    return path, json.load(open(path, encoding="utf-8"))


def save(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)


def main():
    # ---- seoritsuhime: CLM-000007 statement + scope ----
    path, seo = load("seoritsuhime")
    claims = {c["id"].split(":")[1]: c for c in seo["claims"]}
    c7 = claims["CLM-000007"]
    if c7["statement"] != OLD_STATEMENT7:
        raise SystemExit("ABORT: seoritsuhime CLM-000007 statement target not found")
    c7["statement"] = NEW_STATEMENT7
    if c7["scope"] != OLD_SCOPE7:
        raise SystemExit("ABORT: seoritsuhime CLM-000007 scope target not found")
    c7["scope"] = NEW_SCOPE7
    if (c7["evaluation"]["basis_grade"], c7["evaluation"]["conclusion_grade"]) != ("C", "unresolved"):
        raise SystemExit("ABORT: seoritsuhime CLM-000007 grades unexpected")
    save(path, seo)
    print("seoritsuhime: r4 fixes applied (CLM-000007 statement + scope)")

    # ---- other themes: no r4 targets, and the classification phrases
    # must not survive anywhere in the public data ----
    for theme in ("seoritsuhime", "haraedo", "amanoiwato"):
        blob = open(os.path.join(HERE, f"{theme}.public.json"), encoding="utf-8").read()
        for phrase in ("水の女神", "水門の女神"):
            if phrase in blob:
                raise SystemExit(f"ABORT: '{phrase}' still present in {theme}.public.json")
    print("all themes: no 「水の女神」/「水門の女神」 classification phrases remain")
    print("apply_r4_fixes: done")


if __name__ == "__main__":
    main()
