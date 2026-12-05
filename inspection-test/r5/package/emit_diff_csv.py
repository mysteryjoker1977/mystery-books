#!/usr/bin/env python3
"""Regenerate diff-vs-v18.csv (r2 schema) from the v18 snapshot and the
public JSON files in this directory.

r2 schema adds two columns to the r1 layout:
  scope_match : whether the public scope matches v18 (after the
                documented public-text substitutions), or is one of the
                documented public-side exceptions.
  notes       : per-claim notes (e.g. the edition-label correction for
                the Kokushi Taikei source entries).

Run: python3 emit_diff_csv.py
The verifier (verify_public_package_v2.py, section K) recomputes the
same rows independently and compares them cell by cell with the CSV.
"""
import csv
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
SNAPSHOT = os.path.join(HERE, "..", "..", "hidden_files", "snapshots",
                        "phase0-snapshot-v18-2026-12-05")
THEMES = ["seoritsuhime", "haraedo", "amanoiwato"]
OHARAE_SOURCE = {"seoritsuhime": "SRC-000003", "haraedo": "SRC-000001"}

TEXT_SUBS = [
    ("確認に用いたコーパスのテキスト品質は", "確認に用いたテキストの品質は"),
    ("不在の主張は「現行コーパスで確認できる範囲」に限る", "不在の主張は「確認に用いた現行テキストで確認できる範囲」に限る"),
    ("根拠資料の特定は進んだが、プロジェクトHの総合評価（確信度C）を維持し、根拠評価は変更しない",
     "根拠資料の特定は進んだが、先行調査の総合評価（確信度C）を維持し、根拠評価は変更しない"),
    ("プロジェクトH（2026-11-29）が国史大系第7巻のOCR検索で該当句を直接確認した記録に基づく",
     "先行調査（2026-11-29）で国史大系第7巻のデジタルテキストを検索し、該当句を直接確認した記録に基づく"),
    ("プロジェクトHの公開記事（2026-11-30）", "先行調査の公開記事（2026-11-30）"),
    ("対象は古事記上巻・天の石屋戸の段（コーパス kojiki.txt 220〜221行、2026-12-03に通読して目視確認）",
     "対象は古事記上巻・天の石屋戸の段（2026-12-03に通読して目視確認）"),
    ("古事記上巻・天の石屋戸の段（kojiki.txt 220〜221行）を通読し",
     "古事記上巻・天の石屋戸の段を通読し"),
    ("上巻・天の石屋戸の段（コーパス kojiki.txt 220〜221行を通読）",
     "上巻・天の石屋戸の段（通読）"),
    ("いずれも古事記・日本書紀コーパスの全文検索で0件",
     "いずれも古事記・日本書紀の全文検索で0件"),
    ("（コーパス engishiki-v8-norito.txt 647〜649行）", ""),
    ("現代の一般的な通称・表記として広く用いられているため表示名に採用。内部の代表表記は最古の一次資料（大祓詞）の表記に従う。",
     "現代の一般的な通称・表記として広く用いられているため表示名に採用。"),
]


def apply_subs(text):
    if text is None:
        return None
    for old, new in TEXT_SUBS:
        text = text.replace(old, new)
    return text


STATEMENT_EXCEPTIONS = {
    ("seoritsuhime", "CLM-000007"):
        "大祓詞の『速開都咩』と古事記の『速秋津比賣』を同一神とする見方（事典類に同一の神として記述するものがある）については、根拠として確認できるのは神名の表記の一部（「速」）の共通と、水に関わる役割の類似（解釈）にとどまり、一次資料から同一性は導けない",
    ("haraedo", "CLM-000008"):
        "速開都咩の表記でも、この神の名は古事記・日本書紀の本文に現れない",
}
STATEMENT_EXCEPTION_LABEL = "相違（公開側文面の例外：検収指摘による未確認転写言及の除去）"
STATEMENT_EXCEPTION_LABELS = {
    ("seoritsuhime", "CLM-000007"): "相違（公開側文面の例外：r1で未確認転写言及を除去、r4で提示水準を見直し）",
    ("haraedo", "CLM-000008"): STATEMENT_EXCEPTION_LABEL,
}

SCOPE_EXCEPTIONS = {
    ("seoritsuhime", "CLM-000005"): (
        "対象は古事記（全3巻）と日本書紀（全30巻）の本文。確認に用いたテキストの品質は、古事記がA（校註本ベース）、日本書紀がB（OCR由来）であり、不在の判定はこの品質区分を前提とする。特に日本書紀側はOCRの認識漏れの可能性を排除できないため、不在の主張は「確認に用いた現行テキストで確認できる範囲」に限る。速開都咩の別表記については、古事記に「速」で始まる神名の速秋津比売が現れるため本Claimの対象に含めない（同一視は別途CLM-000007で扱う）。",
        "相違（公開側文面の例外：検収指摘による未確認転写言及の除去。r3で「同音に近い」を表記上の比較へ統一）"),
    ("haraedo", "CLM-000004"): (
        "対象は大祓詞の本文の直接の記述（所在・神名・動作）に限る。表記は本文の「速開都咩」に限る。前段に列挙される罪（天津罪・国津罪）と「呑み込む」動作との対応づけは本文の直接記述ではなく、解釈Claim（CLM-000009）で扱う。",
        "相違（公開側文面の例外：検収指摘による未確認転写言及の除去）"),
    ("seoritsuhime", "CLM-000007"): (
        "根拠として確認できるのは次の範囲に限る。(a) 両名とも「速」で始まる神名であること。(b) 大祓詞の速開都咩は、海へ持ち出された罪を呑む神として記されること（根拠CLM-000008）。(c) 古事記の速秋津比賣は、速秋津日子とともに「水戸の神」とされ、河海を持ち分けて水分の神々を生んだと記されること（根拠CLM-000006）。なお、(b)(c)の記述から両者を水に関わる神とみなし、その役割に類似を認めるのは解釈であり、根拠は神名の表記の一部（「速」）の共通と、その解釈上の類似にとどまる。仮説としては弱い。「速開都咩」の読みは、確認した資料（歴博TEI校訂本文・研究資料）では明記されておらず、読みの一致は根拠として確定できない。同一視は後世の事典類の記述などに見られるが、別の神と考える見方もあり、二次資料の扱いも割れている。一次資料に同一と明示する記述はない。同一視の可否は未確定のまま扱う。",
        "相違（公開側文面の例外：読みの根拠の限定、検収指摘4。r3で「音の近さ」を排し残る根拠を具体化、r4で本文記述と解釈を分離）"),
    ("haraedo", "CLM-000008"): (
        "対象は古事記（全3巻）と日本書紀（全30巻）の本文。確認に用いたテキストの品質は、古事記がA（校註本ベース）、日本書紀がB（OCR由来）であり、不在の判定はこの品質区分を前提とする。特に日本書紀側はOCRの認識漏れの可能性を排除できないため、不在の主張は「確認に用いた現行テキストで確認できる範囲」に限る。古事記には「速」で始まる神名で表記の近い「速秋津比売」が現れるが、表記が異なる別の神名として扱い、同一視はしない。",
        "相違（公開側文面の例外：r3で「読みの近い」を表記上の比較へ統一）"),
}

NOTES = {
    ("seoritsuhime", "CLM-000005"):
        "scopeは公開側文面の例外（未確認転写言及の除去＝r1。「同音に近い」の表現はr3で表記上の比較へ統一）",
    ("seoritsuhime", "CLM-000006"):
        "根拠（SRC-000001）に、直後の段落の抜粋引用を公開側で追加（r5・検収指摘2：CLM-000007 scope (c) の後半の引用射程を裏付けるため）。statement・scope・評価値は正本どおり",
    ("seoritsuhime", "CLM-000007"):
        "statement・scopeとも公開側文面の例外（statementはr1で未確認転写言及を除去し、r4で仮説の存在と資料による裏付けを分ける文面に変更。scopeは読みの根拠の限定＝検収指摘4、r3で残る根拠を具体化、r4で本文記述と解釈（「水の女神」等の神格分類）を分離）。評価値は正本どおり。r5で二次資料2件（SRC-000006 講談社『デジタル版 日本人名大辞典+Plus』／SRC-000007 國學院大學 神名データベース）を公開側で出典登録し本Claimに紐付け（statement・scopeの「事典類に同一視がある」「別神説もあり二次資料の扱いが割れている」の追跡可能性のため。正本への登録は別判断として保留）",
    ("seoritsuhime", "CLM-000008"):
        "土台実体ENT-000003（速開都咩）のname_variantsから「ハヤアキツヒメ」を公開側で除去（読みの根拠未確認のため、r3・検収指摘2）。name_noteにその旨を明示。正本側の登録見直しは正本側の判断事項として保留",
    ("haraedo", "CLM-000001"):
        "土台実体ENT-000002（速開都咩）のname_variantsから「ハヤアキツヒメ」を公開側で除去（読みの根拠未確認のため、r3・検収指摘2）。name_noteにその旨を明示。正本側の登録見直しは正本側の判断事項として保留",
    ("haraedo", "CLM-000008"):
        "statementは公開側文面の例外（未確認転写言及の除去＝r1）。scopeは公開側文面の例外（r3：「読みの近い」を表記上の比較へ統一）。search_termsの「ハヤアキツヒメ」は実施した検索の記録として保持し、search_terms_noteに読みの確定を意味しない旨を明示した（r3の判断）",
    ("seoritsuhime", "CLM-000009"):
        "根拠エントリ（SRC-000004）のedition表記を、実際に照合した版（経済雑誌社、明治31年）の表記に訂正（公開側の版表記訂正、検収指摘2）。出典レコードのeditionも同一文に訂正",
    ("seoritsuhime", "CLM-000010"):
        "根拠エントリ（SRC-000004）のedition表記を、実際に照合した版（経済雑誌社、明治31年）の表記に訂正（公開側の版表記訂正、検収指摘2）。出典レコードのeditionも同一文に訂正",
}

HEADER = ["theme", "claim_id", "statement_match", "scope_match", "basis_grade",
          "conclusion_grade", "public_quotations", "source_refs", "attribution",
          "publication_scope", "notes"]


def build_rows():
    rows = []
    for theme in THEMES:
        orig = json.load(open(os.path.join(SNAPSHOT, f"{theme}-prototype.json")))
        pub = json.load(open(os.path.join(HERE, f"{theme}.public.json")))
        orig_claims = {c["id"]: c for c in orig["claims"]}
        for p in pub["claims"]:
            cid = p["id"].split(":")[1]
            o = orig_claims[cid]
            exc = STATEMENT_EXCEPTIONS.get((theme, cid))
            if exc is not None:
                stmt = STATEMENT_EXCEPTION_LABELS.get((theme, cid), STATEMENT_EXCEPTION_LABEL) if p["statement"] == exc else "相違（要確認）"
            else:
                stmt = "一致" if p["statement"] == o["statement"] else "相違（要確認）"
            sexc = SCOPE_EXCEPTIONS.get((theme, cid))
            if sexc is not None:
                scope = sexc[1] if p.get("scope") == sexc[0] else "相違（要確認）"
            else:
                scope = "一致" if p.get("scope") == apply_subs(o.get("scope")) else "相違（要確認）"
            basis = f"正本={o['evaluation'].get('basis_grade')}／公開={p['evaluation'].get('basis_grade')}"
            concl = f"正本={o['evaluation'].get('conclusion_grade')}／公開={p['evaluation'].get('conclusion_grade')}"
            quotes = [f"{s['source_id']}：「{s['original_text']}」（{len(s['original_text'])}字）"
                      for s in p["sources"] if s.get("original_text")]
            if quotes:
                quotations = " ／ ".join(quotes)
            elif p.get("absence_record"):
                quotations = "（引用なし：不在確認Claim）"
            else:
                quotations = "（引用なし）"
            if p["sources"]:
                refs = "、".join(s["source_id"] for s in p["sources"])
                attrs = " ／ ".join(
                    f"{s['source_id']}=あり" if s["source_id"].split(":")[1] == OHARAE_SOURCE.get(theme)
                    else f"{s['source_id']}=対象外（大祓詞根拠ではない）"
                    for s in p["sources"])
            else:
                refs = "、".join(f"{cs['source_id']}（不在確認の対象）"
                                 for cs in p["absence_record"]["checked_sources"])
                attrs = "（根拠引用なし）"
            rows.append([theme, cid, stmt, scope, basis, concl, quotations,
                         refs, attrs, "含む", NOTES.get((theme, cid), "")])
    return rows


def main():
    rows = build_rows()
    with open(os.path.join(HERE, "diff-vs-v18.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(HEADER)
        w.writerows(rows)
    bad = [r for r in rows if "要確認" in r[2] or "要確認" in r[3]]
    print(f"wrote diff-vs-v18.csv: {len(rows)} rows; rows needing review: {bad}")


if __name__ == "__main__":
    main()
