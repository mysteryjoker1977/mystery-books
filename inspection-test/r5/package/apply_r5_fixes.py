#!/usr/bin/env python3
"""Apply the r5 fixes to the r4 public data (in this directory).

Context: Sora's r4 re-inspection (2026-12-05, additional points 1-2)
found that seoritsuhime CLM-000007's statement/scope speak of later
secondary literature ("dictionaries describe them as the same deity",
"other sources treat them as different deities; the secondary
literature is divided") but no secondary source was registered as a
Source or linked to the claim, so readers could not trace those
propositions; and that scope item (c) ("they divided the rivers and
seas and gave birth to the water-dividing deities") goes beyond the
quotation actually presented for its basis claim CLM-000006.

Fix A (secondary sources registered and linked):
  Two secondary sources verified in Project H research
  (research2-hayakitsu-2026-11-29.md) are registered in the PUBLIC
  data only, as seoritsuhime SRC-000006 / SRC-000007, and linked to
  CLM-000007:
    - SRC-000006: Kodansha, Digital版 日本人名大辞典+Plus, entry
      「速秋津比売神」 (Kotobank). The entry describes the Kojiki
      goddess as appearing in the Oharae "under the name 速開都比咩神",
      i.e. as the same deity. URL fetched 2026-12-05 (HTTP 200, the
      description confirmed in the page text).
    - SRC-000007: Kokugakuin University, 神名データベース, entry
      「速秋津比売神」. The entry states that the Oharae's 速開都咩
      (read はやあきつめ) is "considered a different deity" from the
      Kojiki river-mouth goddess. URL fetched 2026-12-05 (HTTP 200,
      the description confirmed in the page text). This entry is also
      the source for the reading はやあきつめ of 速開都咩.
  Both are secondary literature (grade C). Registering them in the
  v18 prototype itself is a separate v18-side decision and is NOT
  done here; each record and entry carries a note saying so.
  Aoki Kigen's norito research is NOT registered and NOT used as a
  basis for the public claim: the original text has not been read
  (known only through secondary quotation, graded C in the research
  record). No public text mentions Aoki.
  NOTE on the string 「速開都比咩」: it re-enters the public data ONLY
  inside the notes of SRC-000006 (record + CLM-000007 entry), as the
  dictionary's own wording being described. This is a deliberate,
  documented exception to the r1 purge (which removed the string
  where it derived from the unverified Wikisource transcription);
  the verifier (section H/N) confines the string to those two notes.

Fix B (quotation range of CLM-000006):
  A second source entry is added to CLM-000006 quoting the
  immediately following Kojiki passage (Kami-musubi passage, corpus
  kojiki.txt line 101): the two deities divide the rivers and seas
  and give birth to the water-dividing deities. The excerpt (64
  chars, limit 80) joins non-contiguous parts with "…" in the
  established manner (cf. CLM-000012), and the source_note records
  the full text of both omitted parts. With this addition, scope
  item (c) of CLM-000007 is fully covered by presented quotations
  (the 「水戸の神」 designation by CLM-000006's first quotation, the
  dividing/birth by the added one). CLM-000006's statement, scope
  and grades are unchanged; the difference from v18 (an added
  quotation on the public side) is recorded in the diff CSV notes.
  quotation-review.json gains the corresponding entry (27 entries),
  and its totals are updated (680 -> 744 chars overall; the Kojiki
  text layer 208 -> 272 chars).

This patch is applied AFTER `apply_r4_fixes.py`:

    python3 generate_public_data_v2.py
    python3 emit_rights_ledger_v2.py
    python3 apply_r1_fixes.py
    python3 apply_r2_fixes.py
    python3 apply_r3_fixes.py
    python3 apply_r4_fixes.py
    python3 apply_r5_fixes.py
    python3 emit_diff_csv.py
    python3 verify_public_package_v2.py

Every step is asserted against the exact r4 state; the script aborts
if a target is not found, so a silent no-op is impossible.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))

KOTOBANK_URL = ("https://kotobank.jp/word/"
                "%E9%80%9F%E7%A7%8B%E6%B4%A5%E6%AF%94%E5%A3%B2%E7%A5%9E-1102037")
KOKUGAKUIN_URL = "https://kojiki.kokugakuin.ac.jp/shinmei/hayaakitsuhimenokami/"

NEW_SOURCE_RECORDS = [
    {
        "id": "seoritsuhime:SRC-000006",
        "title": "デジタル版 日本人名大辞典+Plus「速秋津比売神」の項",
        "kind": "literature",
        "established": "講談社の人名事典のデジタル版（コトバンクで公開）",
        "edition": "講談社『デジタル版 日本人名大辞典+Plus』（コトバンク掲載）",
        "text_quality_default": "C",
        "quality_note": ("公開側で追加した二次資料（正本v18には未登録であり、正本への登録は別判断として保留中）。"
                         "CLM-000007の「事典類に同一の神として記述するものがある」の根拠で、同項は速秋津比売神について"
                         "「『大祓詞』には速開都比咩神の神名でみえる」と同一の神として記述する。"
                         "2026-12-05にURLへの到達と記述内容を確認した。"),
        "url": KOTOBANK_URL,
    },
    {
        "id": "seoritsuhime:SRC-000007",
        "title": "神名データベース「速秋津比売神」の項",
        "kind": "literature",
        "established": "國學院大學「古典文化学」事業のウェブデータベース",
        "edition": "國學院大學 神名データベース",
        "text_quality_default": "C",
        "quality_note": ("公開側で追加した二次資料（正本v18には未登録であり、正本への登録は別判断として保留中）。"
                         "CLM-000007の「別の神と考える見方もある」の根拠で、同項は六月晦大祓の「速開都咩（はやあきつめ）」について"
                         "『古事記』の河口にいる神とは「別の神と考えられる」と明記する。"
                         "あわせて「速開都咩」の読み「はやあきつめ」の根拠資料でもある。"
                         "2026-12-05にURLへの到達と記述内容を確認した。"),
        "url": KOKUGAKUIN_URL,
    },
]

NEW_CLM7_ENTRIES = [
    {
        "source_id": "seoritsuhime:SRC-000006",
        "evidence_type": "literature",
        "text_quality": "C",
        "edition": "講談社『デジタル版 日本人名大辞典+Plus』（コトバンク掲載）",
        "location": "「速秋津比売神」の項",
        "source_note": ("同一視の記述の根拠（二次資料）。同項は速秋津比売神について"
                        "「『大祓詞』には速開都比咩神の神名でみえる」とし、同一の神として記述する。"
                        "二次資料の記述であり、一次資料による同一性の裏付けではない。"
                        "公開側で追加した出典（正本v18への登録は別判断として保留中）。"),
    },
    {
        "source_id": "seoritsuhime:SRC-000007",
        "evidence_type": "literature",
        "text_quality": "C",
        "edition": "國學院大學 神名データベース",
        "location": "「速秋津比売神」の項（諸説）",
        "source_note": ("別神説と読みの根拠（二次資料）。同項は六月晦大祓の「速開都咩（はやあきつめ）」について、"
                        "『古事記』の河口にいる神とは「別の神と考えられる」と明記する。"
                        "あわせて「速開都咩」の読みを「はやあきつめ」とする根拠でもある。"
                        "公開側で追加した出典（正本v18への登録は別判断として保留中）。"),
    },
]

CONTINUATION_QUOTE = ("この速秋津日子、速秋津比賣の二神、河海によりて持ち別けて生みたまふ神の名は、沫那藝の神。"
                      "…次に天の水分の神。次に國の水分の神。…")
CONTINUATION_FULL_LENGTH = 135  # the full line-101 passage, footnote markers stripped
NEW_CLM6_ENTRY = {
    "source_id": "seoritsuhime:SRC-000001",
    "evidence_type": "literature",
    "text_quality": "A",
    "edition": "『校註 古事記』（角川文庫、武田祐吉 注釈校訂、親本：眞福寺本）",
    "location": "古事記上巻・神生みの段（直後の段落）",
    "original_text": CONTINUATION_QUOTE,
    "source_note": ("CLM-000007のscope (c) の後半（河海を持ち分けて水分の神々を生んだこと）の根拠として、"
                    "r5で追加した抜粋引用。この引用は原文の連続箇所ではなく、間を「…」でつないだ再抜粋である。"
                    "省略した箇所の原文：①「次に沫那美の神。次に頬那藝の神。次に頬那美の神。」"
                    "②「次に天の久比奢母智の神、次に國の久比奢母智の神。沫那藝の神より國の久比奢母智の神まで并はせて八神。」"),
}

NEW_REVIEW_ENTRY = {
    "theme": "seoritsuhime",
    "claim_id": "seoritsuhime:CLM-000006",
    "source_id": "seoritsuhime:SRC-000001",
    "quoted_text": CONTINUATION_QUOTE,
    "original_length": CONTINUATION_FULL_LENGTH,
    "public_length": len(CONTINUATION_QUOTE),
    "trimmed": True,
    "necessity": ("CLM-000007のscope (c) の後半（河海を持ち分けて水分の神々を生んだこと）を裏付ける直接の証拠として必要"
                  "（r5で追加。CLM-000006の従来の引用は「水戸の神」の位置づけまでで、後半は未引用だった）"),
    "role": "従（引用はClaimの説明文に従属し、本文の主部ではない）",
    "text_layer": "青空文庫『校註 古事記』（角川文庫、武田祐吉注釈校訂、親本：眞福寺本）のテキスト",
    "attribution": "『校註 古事記』（角川文庫、武田祐吉 注釈校訂、親本：眞福寺本）",
    "human_review": ("クマが引用単位で人手確認（2026-12-05）：古事記本文（神生みの段、CLM-000006の従来引用の直後の段落）から、"
                     "二神が河海を持ち分けて水分の神々（天の水分の神・國の水分の神）を生んだことを示す範囲を抜粋した。"
                     "中間の神名の列挙は「…」で省略し、省略箇所の原文は根拠の注記に全て記載した。135字から64字にした"),
}
KOJIKI_LAYER = "青空文庫『校註 古事記』（角川文庫、武田祐吉注釈校訂、親本：眞福寺本）のテキスト"


def load(name):
    path = os.path.join(HERE, name)
    return path, json.load(open(path, encoding="utf-8"))


def save(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)


def main():
    path, seo = load("seoritsuhime.public.json")
    claims = {c["id"].split(":")[1]: c for c in seo["claims"]}

    # ---- Fix A: register the two secondary sources and link them ----
    src_ids = [s["id"] for s in seo["sources"]]
    if src_ids != ["seoritsuhime:SRC-000001", "seoritsuhime:SRC-000002",
                   "seoritsuhime:SRC-000003", "seoritsuhime:SRC-000004"]:
        raise SystemExit(f"ABORT: unexpected seoritsuhime source records: {src_ids}")
    seo["sources"].extend(NEW_SOURCE_RECORDS)

    c7 = claims["CLM-000007"]
    if [s["source_id"] for s in c7["sources"]] != ["seoritsuhime:SRC-000003",
                                                   "seoritsuhime:SRC-000001"]:
        raise SystemExit("ABORT: CLM-000007 source entries target not found")
    if (c7["evaluation"]["basis_grade"], c7["evaluation"]["conclusion_grade"]) != ("C", "unresolved"):
        raise SystemExit("ABORT: CLM-000007 grades unexpected")
    c7["sources"].extend(NEW_CLM7_ENTRIES)

    # ---- Fix B: add the continuation quotation to CLM-000006 ----
    c6 = claims["CLM-000006"]
    if len(c6["sources"]) != 1 or c6["sources"][0].get("original_text") != \
            "水戸の神、名は速秋津日子の神、次に妹速秋津比賣の神を生みたまひき":
        raise SystemExit("ABORT: CLM-000006 source entry target not found")
    c6["sources"].append(NEW_CLM6_ENTRY)
    if len(CONTINUATION_QUOTE) > 80:
        raise SystemExit("ABORT: continuation quote exceeds 80 chars")
    save(path, seo)
    print("seoritsuhime: r5 fixes applied (SRC-000006/000007 registered + linked; "
          "CLM-000006 continuation quotation added)")

    # ---- quotation-review.json: add the entry and update totals ----
    rpath, review = load("quotation-review.json")
    keys = {(e["theme"], e["claim_id"], e["source_id"], e["quoted_text"])
            for e in review["entries"]}
    new_key = ("seoritsuhime", "seoritsuhime:CLM-000006",
               "seoritsuhime:SRC-000001", CONTINUATION_QUOTE)
    if new_key in keys or len(review["entries"]) != 26:
        raise SystemExit("ABORT: quotation-review target state unexpected")
    # insert right after the existing CLM-000006 entry
    idx = next(i for i, e in enumerate(review["entries"])
               if e["claim_id"] == "seoritsuhime:CLM-000006")
    review["entries"].insert(idx + 1, NEW_REVIEW_ENTRY)
    review["total_public_chars"] += len(CONTINUATION_QUOTE)
    review["per_source_text_totals"][KOJIKI_LAYER] += len(CONTINUATION_QUOTE)
    save(rpath, review)
    print(f"quotation-review: entry added (27 entries, total {review['total_public_chars']} chars)")

    # ---- final scan: Aoki must not be mentioned in the public data ----
    blob = open(path, encoding="utf-8").read()
    if "青木" in blob:
        raise SystemExit("ABORT: '青木' present in seoritsuhime.public.json")
    print("apply_r5_fixes: done")


if __name__ == "__main__":
    main()
