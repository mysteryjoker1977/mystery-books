#!/usr/bin/env python3
"""Apply the r3 fixes to the r2 public data (in this directory).

Context: Sora's r2 re-inspection (2026-12-05) raised three further
points, all circling on the same issue: the reading ハヤアキツヒメ of
「速開都咩」 could not be confirmed in any source (see apply_r2_fixes.py
and generation-report.md), yet r2 still (1) described the identity
hypothesis of seoritsuhime CLM-000007 as resting on "closeness of the
sound of the names" (名の音の近さ), (2) kept ハヤアキツヒメ in the
name_variants of the two 速開都咩 entities, and (3) did not spell out
what verifiable basis remains for the hypothesis once the reading
agreement is removed. This patch is applied AFTER `apply_r2_fixes.py`:

    python3 generate_public_data_v2.py
    python3 emit_rights_ledger_v2.py
    python3 apply_r1_fixes.py
    python3 apply_r2_fixes.py
    python3 apply_r3_fixes.py
    python3 emit_diff_csv.py
    python3 verify_public_package_v2.py

Every replacement is asserted against the exact r2 text; the script
aborts if a target is not found, so a silent no-op is impossible.

Fixes:
  1. seoritsuhime CLM-000007 scope: drop "名の音の近さ" and restate the
     remaining, verifiable basis concretely: (a) both names begin with
     「速」; (b) the Oharae's 速開都咩 is recorded as the water goddess
     who swallows the sins carried out to the sea (basis CLM-000008);
     (c) the Kojiki's 速秋津比賣 is the goddess of the water gate
     (basis CLM-000006). State explicitly that the hypothesis is weak,
     that the reading agreement cannot be established as a basis, and
     that no primary source states the identity. The statement (the
     inspection-approved wording) and the grades (C / unresolved) are
     unchanged.
  2. seoritsuhime CLM-000005 scope and haraedo CLM-000008 scope: the
     phrases 「同音に近い」 / 「読みの近い」 (about 速秋津比売 as seen
     from 速開都咩) presuppose the unconfirmed reading of 速開都咩.
     Restate them in terms of the verifiable notation (a name beginning
     with 「速」, close in written form). Scopes only; statements,
     grades and absence judgements are unchanged.
  3. name_variants: remove 「ハヤアキツヒメ」 from the public
     name_variants of seoritsuhime ENT-000003 and haraedo ENT-000002
     (both 速開都咩), and append one sentence to each entity's public
     name_note stating that the reading is unconfirmed and therefore
     not listed as a variant. v18 itself is NOT changed; whether the
     v18 registration should be revised is left as a v18-side decision
     item (documented public-side exception). The ハヤアキツヒメ in
     seoritsuhime ENT-000002 (速秋津比賣, the Kojiki goddess whose
     standard reading it is) is legitimate and untouched.
  4. haraedo CLM-000008 absence_record: KEEP 「ハヤアキツヒメ」 in
     search_terms, because the list is the record of the search that
     was actually performed (2026-12-03) and removing it would falsify
     that record; instead, append an explicit note to
     search_terms_note stating that the term was used only to widen
     the search scope and does not establish the reading of 速開都咩.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))

# --- 1. seoritsuhime CLM-000007 scope ---
OLD_SCOPE7 = ("名の音の近さ（速開都咩と速秋津比賣）と水に関わる役割の近さが根拠である。"
              "ただし『速開都咩』の読みは、確認した資料（歴博TEI校訂本文・研究資料）では"
              "明記されておらず、読みの一致自体は根拠として確定できない。"
              "一次資料に同一と明示する記述はない。同一視の可否は未確定のまま扱う。")
NEW_SCOPE7 = ("根拠として確認できるのは次の範囲に限る。"
              "(a) 両名とも「速」で始まる神名であること。"
              "(b) 大祓詞の速開都咩は、海へ持ち出された罪を呑む水の女神として記されること（根拠CLM-000008）。"
              "(c) 古事記の速秋津比賣は水門の女神であること（根拠CLM-000006）。"
              "すなわち、神名の表記の一部（「速」）の共通と、水に関わる役割の近さが根拠であり、仮説としては弱い。"
              "「速開都咩」の読みは、確認した資料（歴博TEI校訂本文・研究資料）では明記されておらず、"
              "読みの一致は根拠として確定できない。"
              "一次資料に同一と明示する記述はない。同一視の可否は未確定のまま扱う。")

# --- 2a. seoritsuhime CLM-000005 scope phrase ---
OLD_PHRASE5 = "古事記に同音に近い速秋津比売が現れるため"
NEW_PHRASE5 = "古事記に「速」で始まる神名の速秋津比売が現れるため"

# --- 2b. haraedo CLM-000008 scope phrase ---
OLD_PHRASE8 = "古事記には読みの近い「速秋津比売」が現れるが、表記が異なる別名として扱い、同一視はしない。"
NEW_PHRASE8 = "古事記には「速」で始まる神名で表記の近い「速秋津比売」が現れるが、表記が異なる別の神名として扱い、同一視はしない。"

# --- 3. entity name_note (both 速開都咩 entities share the r1/r2 note) ---
OLD_NAME_NOTE = "代表表記は延喜式巻八TEI本文の表記「速開都咩」。"
NEW_NAME_NOTE = ("代表表記は延喜式巻八TEI本文の表記「速開都咩」。"
                 "読み「ハヤアキツヒメ」は根拠が確認できていないため、別名（name_variants）には含めていない。")

# --- 4. haraedo CLM-000008 search_terms_note appendix ---
OLD_ST_NOTE_TAIL = "陽性対照：速秋津比賣は古事記2件"
NEW_ST_NOTE_TAIL = ("陽性対照：速秋津比賣は古事記2件。"
                    "なお、検索語「ハヤアキツヒメ」は検索範囲を広げるために用いた語であり、"
                    "「速開都咩」の読みの確定を意味しない（同名の読み自体は根拠未確認）。")


def load(theme):
    path = os.path.join(HERE, f"{theme}.public.json")
    return path, json.load(open(path, encoding="utf-8"))


def save(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)


def fix_entity_variants(data, theme, ent_local_id):
    ent = next(e for e in data["entities"] if e["id"] == f"{theme}:{ent_local_id}")
    if ent["name_variants"] != ["ハヤアキツヒメ"]:
        raise SystemExit(f"ABORT: {theme}:{ent_local_id} name_variants unexpected: "
                         f"{ent['name_variants']}")
    ent["name_variants"] = []
    if ent.get("name_note") != OLD_NAME_NOTE:
        raise SystemExit(f"ABORT: {theme}:{ent_local_id} name_note target not found")
    ent["name_note"] = NEW_NAME_NOTE


def main():
    # ---- seoritsuhime ----
    path, seo = load("seoritsuhime")
    claims = {c["id"].split(":")[1]: c for c in seo["claims"]}
    c7 = claims["CLM-000007"]
    if c7["scope"] != OLD_SCOPE7:
        raise SystemExit("ABORT: seoritsuhime CLM-000007 scope target not found")
    c7["scope"] = NEW_SCOPE7
    c5 = claims["CLM-000005"]
    if OLD_PHRASE5 not in (c5.get("scope") or ""):
        raise SystemExit("ABORT: seoritsuhime CLM-000005 scope phrase not found")
    c5["scope"] = c5["scope"].replace(OLD_PHRASE5, NEW_PHRASE5)
    fix_entity_variants(seo, "seoritsuhime", "ENT-000003")
    # the legitimate variant on the Kojiki goddess must survive
    ent2 = next(e for e in seo["entities"] if e["id"] == "seoritsuhime:ENT-000002")
    if "ハヤアキツヒメ" not in ent2["name_variants"]:
        raise SystemExit("ABORT: seoritsuhime ENT-000002 lost its legitimate variant")
    save(path, seo)
    print("seoritsuhime: r3 fixes applied (CLM-000007 scope, CLM-000005 scope phrase, "
          "ENT-000003 variants+name_note)")

    # ---- haraedo ----
    path, har = load("haraedo")
    claims = {c["id"].split(":")[1]: c for c in har["claims"]}
    c8 = claims["CLM-000008"]
    if OLD_PHRASE8 not in (c8.get("scope") or ""):
        raise SystemExit("ABORT: haraedo CLM-000008 scope phrase not found")
    c8["scope"] = c8["scope"].replace(OLD_PHRASE8, NEW_PHRASE8)
    ar = c8["absence_record"]
    if ar["search_terms"] != ["速開都咩", "ハヤアキツヒメ"]:
        raise SystemExit(f"ABORT: haraedo CLM-000008 search_terms unexpected: {ar['search_terms']}")
    # search_terms intentionally kept (record of the search performed);
    # only the explanatory note is extended.
    if not ar["search_terms_note"].endswith(OLD_ST_NOTE_TAIL):
        raise SystemExit("ABORT: haraedo CLM-000008 search_terms_note tail not found")
    ar["search_terms_note"] = ar["search_terms_note"][: -len(OLD_ST_NOTE_TAIL)] + NEW_ST_NOTE_TAIL
    fix_entity_variants(har, "haraedo", "ENT-000002")
    save(path, har)
    print("haraedo: r3 fixes applied (CLM-000008 scope phrase + search_terms_note, "
          "ENT-000002 variants+name_note)")

    # ---- amanoiwato: no r3 targets ----
    blob = open(os.path.join(HERE, "amanoiwato.public.json"), encoding="utf-8").read()
    for target in (OLD_SCOPE7, OLD_PHRASE5, OLD_PHRASE8):
        if target in blob:
            raise SystemExit("ABORT: unexpected r3 target found in amanoiwato")
    print("amanoiwato: no r3 targets (unchanged)")

    print("apply_r3_fixes: done")


if __name__ == "__main__":
    main()
