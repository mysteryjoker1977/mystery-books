#!/usr/bin/env python3
"""Independent verification for the v2 candidate public-data package.

Run: python3 verify_public_package_v2.py
Prints a log; exit code 0 only if every check passes.

Checks:
  A. Source-of-truth integrity: v18 snapshot files match MANIFEST.json.
  B. Public data vs v18: statement and both grades unchanged for every
     candidate claim; history entry counts unchanged; published count
     is 28 (seo 12 / haraedo 9 / amanoiwato 7) and the excluded set is
     exactly amanoiwato CLM-000008 + CLM-000009.
  C. IDs unique, typed references resolve, no forbidden internal
     strings, no excluded record IDs anywhere in the public data.
  D. Quotations: every public quotation <= 80 chars and in exact 1:1
     correspondence with quotation-review.json.
  E. Attribution: every Oharae claim source entry and source record
     carries the CC BY 4.0 attribution sentence.
  F. seoritsuhime CLM-000007: the Wikisource transcription source
     (SRC-000005) appears nowhere in the seoritsuhime public data.
  G. Rights ledger: its source_ref set equals all v18 source IDs.
  H. (r1) No string derived from the unverified Wikisource transcription
     remains anywhere in the public data (「Wikisource」「未再現転写」
     「速開都比咩」); the two documented public-side statement exceptions
     (seoritsuhime CLM-000007, haraedo CLM-000008) match the r1 wording
     approved in Sora's inspection exactly; source records carry the
     verified original-text reference `url` where assigned.
  I. (r2) History, full comparison: for every claim, the public history
     sequence matches the v18 sequence entry by entry (date, trigger,
     basis_grade, conclusion_grade, in order); and every row of
     history-mapping.csv matches both the v18 entry (incl. reason) and
     the public entry (incl. summary) it maps.
  J. (r2) Entity / Source / claim-record comparison against v18 using an
     explicit allowlist of permitted differences (internal fields
     dropped, display-name notes replaced for entities without a public
     basis, group-entity name notes kept, source records rebuilt with
     the documented edition labels — including the r2 correction of the
     Kokushi Taikei vol. 7 edition to the Keizai Zasshisha 1898 edition
     actually collated —, CC BY attribution added to the Oharae source,
     `url` fields added, the excluded Wikisource source record dropped,
     claim source entries rebuilt with cleaned locations and documented
     note additions, absence records rebuilt). Any difference outside
     the allowlist fails.
  K. (r2) diff-vs-v18.csv: every row is recomputed from v18 and the
     public JSON and compared cell by cell with the submitted CSV.
  L. (r3) Reading-basis consistency: no phrase that presupposes the
     unconfirmed reading of 「速開都咩」 (「名の音の近さ」「同音に近い」
     「読みの近い」) remains anywhere in the public data; the public
     name_variants of the two 速開都咩 entities (seoritsuhime
     ENT-000003, haraedo ENT-000002) no longer contain ハヤアキツヒメ
     while the legitimate variant on the Kojiki goddess (seoritsuhime
     ENT-000002) is untouched; seoritsuhime CLM-000007's public scope
     enumerates the remaining verifiable basis (a)/(b)/(c) and states
     the hypothesis is weak; haraedo CLM-000008 keeps ハヤアキツヒメ
     in search_terms (record of the search performed) with the
     explicit note that this does not establish the reading.
  M. (r4) No deity-classification phrase (「水の女神」「水門の女神」)
     remains; CLM-000007's scope separates the primary texts' own
     statements from interpretation, and its statement separates the
     existence of the identification view from primary-source support.
  N. (r5) Secondary-source traceability: the two secondary sources
     backing CLM-000007's statements about later literature
     (Kodansha 日本人名大辞典+Plus entry and Kokugakuin 神名DB entry)
     are registered as public sources SRC-000006 / SRC-000007 with the
     exact registered content, linked from CLM-000007 with the exact
     registered entries, and their URLs are fetched live (HTTP 200 and
     the key descriptions present in the page text). Aoki Kigen is not
     mentioned anywhere in the public data (his work was not read
     first-hand, so it is not used as a basis). CLM-000006 carries the
     added continuation quotation that covers the second half of
     CLM-000007's scope item (c). The string 「速開都比咩」 may occur
     ONLY inside the notes of the added SRC-000006 record/entry, where
     it is the dictionary's own wording being described (section H).
"""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SNAPSHOT = os.path.join(HERE, "..", "..", "hidden_files", "snapshots",
                        "phase0-snapshot-v18-2026-12-05")
THEMES = ["seoritsuhime", "haraedo", "amanoiwato"]
EXPECTED_CLAIMS = {"seoritsuhime": 12, "haraedo": 9, "amanoiwato": 7}
EXPECTED_EXCLUDED = {("amanoiwato", "CLM-000008"), ("amanoiwato", "CLM-000009")}
ATTRIBUTION = ("出典：デジタル延喜式（国立歴史民俗博物館 khirin）"
               "『延喜式』巻八「祝詞」六月晦大祓、校訂本文。"
               "CC BY 4.0（https://creativecommons.org/licenses/by/4.0/）")
FORBIDDEN = ["コーパス", ".txt", "プロジェクトH", "試作", "corpus",
             "workspace", "MANIFEST", "changed_by"]
OHARAE_SOURCE = {"seoritsuhime": "SRC-000003", "haraedo": "SRC-000001"}
# r1: statements that intentionally differ from v18 (Sora inspection fix:
# remove mentions derived from the unverified Wikisource transcription).
STATEMENT_EXCEPTIONS = {
    ("seoritsuhime", "CLM-000007"):
        "大祓詞の『速開都咩』と古事記の『速秋津比賣』を同一神とする見方（事典類に同一の神として記述するものがある）については、根拠として確認できるのは神名の表記の一部（「速」）の共通と、水に関わる役割の類似（解釈）にとどまり、一次資料から同一性は導けない",
    ("haraedo", "CLM-000008"):
        "速開都咩の表記でも、この神の名は古事記・日本書紀の本文に現れない",
}
TRANSCRIPTION_STRINGS = ["Wikisource", "未再現転写", "速開都比咩"]
SOURCE_URLS = {
    "seoritsuhime:SRC-000003": "https://khirin-t.rekihaku.ac.jp/engishiki/viewer/8/",
    "seoritsuhime:SRC-000004": "https://dl.ndl.go.jp/info:ndljp/pid/991097",
    "seoritsuhime:SRC-000006": ("https://kotobank.jp/word/"
                                "%E9%80%9F%E7%A7%8B%E6%B4%A5%E6%AF%94%E5%A3%B2%E7%A5%9E-1102037"),
    "seoritsuhime:SRC-000007": "https://kojiki.kokugakuin.ac.jp/shinmei/hayaakitsuhimenokami/",
    "haraedo:SRC-000001": "https://khirin-t.rekihaku.ac.jp/engishiki/viewer/8/",
}

# ---- r5 additions (section N) ----
# Secondary sources registered on the PUBLIC side only (v18 has no
# such records; registering them in v18 is a separate v18-side
# decision). Exact expected public content; any deviation fails.
ADDED_SOURCE_RECORDS = {
    "seoritsuhime": {
        "SRC-000006": {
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
            "url": ("https://kotobank.jp/word/"
                    "%E9%80%9F%E7%A7%8B%E6%B4%A5%E6%AF%94%E5%A3%B2%E7%A5%9E-1102037"),
        },
        "SRC-000007": {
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
            "url": "https://kojiki.kokugakuin.ac.jp/shinmei/hayaakitsuhimenokami/",
        },
    },
}
# Exact expected public source entries added on the public side:
# CLM-000007 gains the two secondary-source entries; CLM-000006 gains
# the continuation quotation (Kojiki, Kami-musubi passage, next
# paragraph) so that CLM-000007 scope (c) is fully covered.
ADDED_SOURCE_ENTRIES = {
    ("seoritsuhime", "CLM-000007"): [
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
    ],
    ("seoritsuhime", "CLM-000006"): [
        {
            "source_id": "seoritsuhime:SRC-000001",
            "evidence_type": "literature",
            "text_quality": "A",
            "edition": "『校註 古事記』（角川文庫、武田祐吉 注釈校訂、親本：眞福寺本）",
            "location": "古事記上巻・神生みの段（直後の段落）",
            "original_text": ("この速秋津日子、速秋津比賣の二神、河海によりて持ち別けて生みたまふ神の名は、沫那藝の神。"
                              "…次に天の水分の神。次に國の水分の神。…"),
            "source_note": ("CLM-000007のscope (c) の後半（河海を持ち分けて水分の神々を生んだこと）の根拠として、"
                            "r5で追加した抜粋引用。この引用は原文の連続箇所ではなく、間を「…」でつないだ再抜粋である。"
                            "省略した箇所の原文：①「次に沫那美の神。次に頬那藝の神。次に頬那美の神。」"
                            "②「次に天の久比奢母智の神、次に國の久比奢母智の神。沫那藝の神より國の久比奢母智の神まで并はせて八神。」"),
        },
    ],
}

# ---- r2 additions (sections I / J / K) ----
# Documented public-text substitutions applied by the generator
# (same list as generate_public_data_v2.py TEXT_SUBS).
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


def clean_location(loc):
    import re as _re
    if not loc:
        return loc
    return _re.sub(r"（コーパス[^）]*）", "", loc).strip()


# r2: the Kokushi Taikei vol. 7 edition actually collated was the
# Keizai Zasshisha edition (Meiji 31 / 1898) via the NDL Digital
# Collections (pid/991097), NOT the Yoshikawa Kobunkan revised edition.
NEW_SEIKI_EDITION = "『国史大系』第7巻（経済雑誌社、明治31年）国立国会図書館デジタルコレクション"
EDITION_BY_WORK = {
    "古事記": "『校註 古事記』（角川文庫、武田祐吉 注釈校訂、親本：眞福寺本）",
    "日本書紀": "『訓読日本書紀』（岩波文庫、黒板勝美編）を底本とする全文テキスト（雲居の文庫がCC0で配布するOCRテキスト）",
    "倭姫命世記": NEW_SEIKI_EDITION,
    "大祓詞": ATTRIBUTION,
}
QUALITY_NOTE_NS = "OCR由来テキストのため品質B。重要な引用は校訂本との照合を前提とする。"


def work_of(title):
    for key in EDITION_BY_WORK:
        if (title or "").startswith(key):
            return key
    return None


# Public-side scope exceptions (exact expected public strings):
# - seoritsuhime CLM-000005 / haraedo CLM-000004: r1 transcription purge
#   (CLM-000005 reworded again in r3: 「同音に近い」 presupposed the
#   unconfirmed reading of 速開都咩, restated as a notation comparison)
# - seoritsuhime CLM-000007: r2 reading-basis limitation (point 4),
#   restated in r3 with the remaining verifiable basis enumerated
# - haraedo CLM-000008: r3 rewording (「読みの近い」 -> notation)
SCOPE_EXCEPTIONS = {
    ("seoritsuhime", "CLM-000005"):
        "対象は古事記（全3巻）と日本書紀（全30巻）の本文。確認に用いたテキストの品質は、古事記がA（校註本ベース）、日本書紀がB（OCR由来）であり、不在の判定はこの品質区分を前提とする。特に日本書紀側はOCRの認識漏れの可能性を排除できないため、不在の主張は「確認に用いた現行テキストで確認できる範囲」に限る。速開都咩の別表記については、古事記に「速」で始まる神名の速秋津比売が現れるため本Claimの対象に含めない（同一視は別途CLM-000007で扱う）。",
    ("haraedo", "CLM-000004"):
        "対象は大祓詞の本文の直接の記述（所在・神名・動作）に限る。表記は本文の「速開都咩」に限る。前段に列挙される罪（天津罪・国津罪）と「呑み込む」動作との対応づけは本文の直接記述ではなく、解釈Claim（CLM-000009）で扱う。",
    ("seoritsuhime", "CLM-000007"):
        "根拠として確認できるのは次の範囲に限る。(a) 両名とも「速」で始まる神名であること。(b) 大祓詞の速開都咩は、海へ持ち出された罪を呑む神として記されること（根拠CLM-000008）。(c) 古事記の速秋津比賣は、速秋津日子とともに「水戸の神」とされ、河海を持ち分けて水分の神々を生んだと記されること（根拠CLM-000006）。なお、(b)(c)の記述から両者を水に関わる神とみなし、その役割に類似を認めるのは解釈であり、根拠は神名の表記の一部（「速」）の共通と、その解釈上の類似にとどまる。仮説としては弱い。「速開都咩」の読みは、確認した資料（歴博TEI校訂本文・研究資料）では明記されておらず、読みの一致は根拠として確定できない。同一視は後世の事典類の記述などに見られるが、別の神と考える見方もあり、二次資料の扱いも割れている。一次資料に同一と明示する記述はない。同一視の可否は未確定のまま扱う。",
    ("haraedo", "CLM-000008"):
        "対象は古事記（全3巻）と日本書紀（全30巻）の本文。確認に用いたテキストの品質は、古事記がA（校註本ベース）、日本書紀がB（OCR由来）であり、不在の判定はこの品質区分を前提とする。特に日本書紀側はOCRの認識漏れの可能性を排除できないため、不在の主張は「確認に用いた現行テキストで確認できる範囲」に限る。古事記には「速」で始まる神名で表記の近い「速秋津比売」が現れるが、表記が異なる別の神名として扱い、同一視はしない。",
}
GENERIC_DISPLAY_NOTE = "本ページ内の表示上の名称です。"
DISPLAY_NOTE_REPLACED = {
    ("seoritsuhime", "ENT-000001"), ("seoritsuhime", "ENT-000006"),
    ("haraedo", "ENT-000001"), ("haraedo", "ENT-000005"),
    ("amanoiwato", "ENT-000005"),
}
ENTITY_NOTE_FIXES = {
    ("seoritsuhime", "ENT-000003"): {
        "name_note": "代表表記は延喜式巻八TEI本文の表記「速開都咩」。読み「ハヤアキツヒメ」は根拠が確認できていないため、別名（name_variants）には含めていない。",
        "display_name_note": "表示名も延喜式巻八TEI本文で確認できる表記「速開都咩」に従う。"},
    ("haraedo", "ENT-000002"): {
        "name_note": "代表表記は延喜式巻八TEI本文の表記「速開都咩」。読み「ハヤアキツヒメ」は根拠が確認できていないため、別名（name_variants）には含めていない。",
        "display_name_note": "表示名も延喜式巻八TEI本文で確認できる表記「速開都咩」に従う。"},
}
# r3: public name_variants exceptions. The reading ハヤアキツヒメ of
# 速開都咩 is unconfirmed, so it is removed from the public variants of
# the two 速開都咩 entities (v18 itself is unchanged; revising the v18
# registration is a separate v18-side decision item). The variant on
# seoritsuhime ENT-000002 (速秋津比賣, the Kojiki goddess) is the
# standard reading of that goddess and is NOT an exception.
ENTITY_VARIANT_EXCEPTIONS = {
    ("seoritsuhime", "ENT-000003"): [],
    ("haraedo", "ENT-000002"): [],
}
DROPPED_SOURCE_RECORDS = {
    "seoritsuhime": {"SRC-000005"},
    "haraedo": {"SRC-000004"},
    "amanoiwato": {"SRC-000003", "SRC-000004"},
}
DROPPED_SOURCE_ENTRIES = {("seoritsuhime", "CLM-000007", "SRC-000005")}
COMPOSITE_NOTE = (
    "この引用は原文の連続箇所ではなく、4柱の名を示す部分だけを「…」でつないだ再抜粋である。"
    "省略した箇所の原文：①「、大海原〈尓〉持出〈奈武〉、如此持出往〈波〉、荒塩之塩〈乃〉八百道〈乃〉八塩道之塩〈乃〉八百会〈尓〉」"
    "②「、持可可呑〈弖牟〉、如此〈久〉可可呑〈弖波〉、気吹戸坐〈須〉」"
    "③「、根国・底之国〈尓〉気吹放〈弖牟〉、如此〈久〉気吹放〈弖波〉、根国・底之国〈尓〉坐」。"
    "各柱の役割の原文は、個別の Claim の引用で別途示される。")
COMPOSITE_NOTE_KEYS = {
    ("seoritsuhime", "CLM-000012", "SRC-000003"),
    ("haraedo", "CLM-000007", "SRC-000001"),
    ("haraedo", "CLM-000009", "SRC-000001"),
}
EXTRA_SOURCE_NOTES = {
    ("seoritsuhime", "CLM-000011", "SRC-000003"):
        "引用は、土台の記述 Claim（CLM-000002）と同一の箇所・文節を採った（対応表v3の扱いを採用）。",
}
METHOD_PUBLIC = {
    "corpus_full_text_search_and_visual": "全文検索と目視照合",
    "visual": "目視による通読",
}
SEARCH_TERMS_EXCEPTIONS = {
    ("haraedo", "CLM-000008"): ["速開都咩", "ハヤアキツヒメ"],
}
# r3: haraedo CLM-000008 keeps ハヤアキツヒメ in search_terms (it is
# the record of the search actually performed; removing it would
# falsify the record), and instead the public search_terms_note
# explicitly states that the term does not establish the reading.
SEARCH_TERMS_NOTE_EXCEPTIONS = {
    ("haraedo", "CLM-000008"):
        "いずれも古事記・日本書紀の全文検索で0件（2026-12-03実施。「速開都咩」は検収対応時に追加で検索し0件を確認）。陽性対照：速秋津比賣は古事記2件。なお、検索語「ハヤアキツヒメ」は検索範囲を広げるために用いた語であり、「速開都咩」の読みの確定を意味しない（同名の読み自体は根拠未確認）。",
}
# r3: phrases that presuppose the unconfirmed reading of 速開都咩 and
# must not remain anywhere in the public data.
READING_PRESUPPOSING_PHRASES = ["名の音の近さ", "同音に近い", "読みの近い"]
DIFF_HEADER = ["theme", "claim_id", "statement_match", "scope_match", "basis_grade",
               "conclusion_grade", "public_quotations", "source_refs", "attribution",
               "publication_scope", "notes"]
DIFF_NOTES = {
    ("seoritsuhime", "CLM-000005"):
        "scopeは公開側文面の例外（未確認転写言及の除去＝r1。「同音に近い」の表現はr3で表記上の比較へ統一）",
    ("seoritsuhime", "CLM-000006"):
        "根拠（SRC-000001）に、直後の段落の抜粋引用を公開側で追加（r5・検収指摘2：CLM-000007 scope (c) の後半の引用射程を裏付けるため）。statement・scope・評価値は正本どおり",
    ("seoritsuhime", "CLM-000007"):
        "statement・scopeとも公開側文面の例外（statementはr1で未確認転写言及を除去し、r4で仮説の存在と資料による裏付けを分ける文面に変更。scopeは読みの根拠の限定＝検収指摘4、r3で残る根拠を具体化、r4で本文記述と解釈（「水の女神」等の神格分類）を分離）。評価値は正本どおり。r5で二次資料2件（SRC-000006 講談社『デジタル版 日本人名大辞典+Plus』／SRC-000007 國學院大學 神名データベース）を公開側で出典登録し本Claimに紐付け（statement・scopeの「事典類に同一視がある」「別神説もあり二次資料の扱いが割れている」の追跡可能性のため。正本への登録は別判断として保留）",
    ("seoritsuhime", "CLM-000008"):
        "土台実体ENT-000003（速開都咩）のname_variantsから「ハヤアキツヒメ」を公開側で除去（読みの根拠未確認のため、r3・検収指摘2）。name_noteにその旨を明示。正本側の登録見直しは正本側の判断事項として保留",
    ("seoritsuhime", "CLM-000009"):
        "根拠エントリ（SRC-000004）のedition表記を、実際に照合した版（経済雑誌社、明治31年）の表記に訂正（公開側の版表記訂正、検収指摘2）。出典レコードのeditionも同一文に訂正",
    ("seoritsuhime", "CLM-000010"):
        "根拠エントリ（SRC-000004）のedition表記を、実際に照合した版（経済雑誌社、明治31年）の表記に訂正（公開側の版表記訂正、検収指摘2）。出典レコードのeditionも同一文に訂正",
    ("haraedo", "CLM-000001"):
        "土台実体ENT-000002（速開都咩）のname_variantsから「ハヤアキツヒメ」を公開側で除去（読みの根拠未確認のため、r3・検収指摘2）。name_noteにその旨を明示。正本側の登録見直しは正本側の判断事項として保留",
    ("haraedo", "CLM-000008"):
        "statementは公開側文面の例外（未確認転写言及の除去＝r1）。scopeは公開側文面の例外（r3：「読みの近い」を表記上の比較へ統一）。search_termsの「ハヤアキツヒメ」は実施した検索の記録として保持し、search_terms_noteに読みの確定を意味しない旨を明示した（r3の判断）",
}
STATEMENT_EXCEPTION_LABEL = "相違（公開側文面の例外：検収指摘による未確認転写言及の除去）"
STATEMENT_EXCEPTION_LABELS = {
    ("seoritsuhime", "CLM-000007"): "相違（公開側文面の例外：r1で未確認転写言及を除去、r4で提示水準を見直し）",
    ("haraedo", "CLM-000008"): STATEMENT_EXCEPTION_LABEL,
}
SCOPE_EXCEPTION_LABELS = {
    ("seoritsuhime", "CLM-000005"): "相違（公開側文面の例外：検収指摘による未確認転写言及の除去。r3で「同音に近い」を表記上の比較へ統一）",
    ("haraedo", "CLM-000004"): STATEMENT_EXCEPTION_LABEL,
    ("seoritsuhime", "CLM-000007"): "相違（公開側文面の例外：読みの根拠の限定、検収指摘4。r3で「音の近さ」を排し残る根拠を具体化、r4で本文記述と解釈を分離）",
    ("haraedo", "CLM-000008"): "相違（公開側文面の例外：r3で「読みの近い」を表記上の比較へ統一）",
}


def build_diff_rows(snapshot_dir, here):
    rows = []
    for theme in THEMES:
        orig = json.load(open(os.path.join(snapshot_dir, f"{theme}-prototype.json")))
        pub = json.load(open(os.path.join(here, f"{theme}.public.json")))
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
                scope = SCOPE_EXCEPTION_LABELS[(theme, cid)] if p.get("scope") == sexc else "相違（要確認）"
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
                         refs, attrs, "含む", DIFF_NOTES.get((theme, cid), "")])
    return rows

failures = []


def check(name, ok, detail=""):
    print(f"[{'PASS' if ok else 'FAIL'}] {name} {detail}")
    if not ok:
        failures.append(name)


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def main():
    import platform
    print("== run header ==")
    print(f"script: {os.path.abspath(__file__)}")
    print(f"script sha256: {sha256(os.path.abspath(__file__))}")
    print(f"python: {platform.python_version()} / {platform.system()} {platform.machine()}")

    print("== A. v18 snapshot integrity vs MANIFEST ==")
    manifest = json.load(open(os.path.join(SNAPSHOT, "MANIFEST.json")))
    for theme in THEMES:
        fname = f"{theme}-prototype.json"
        check(f"{theme}: sha256 matches v18 MANIFEST",
              sha256(os.path.join(SNAPSHOT, fname)) == manifest["sha256"][fname])

    print("== B/C/D/E/F. public data checks ==")
    review = json.load(open(os.path.join(HERE, "quotation-review.json")))
    reviewed_list = review["entries"]

    def find_review(theme_, claim_id_, source_id_, text_):
        # r5: a claim may carry two quotations from the same source
        # (seoritsuhime CLM-000006), so reviews are matched by text.
        for e in reviewed_list:
            if (e["theme"], e["claim_id"], e["source_id"]) == (theme_, claim_id_, source_id_) \
                    and e["quoted_text"] == text_:
                return e
        return None

    limit = review["quotation_limit_chars"]
    published = 0
    excluded_seen = set()
    for theme in THEMES:
        orig = json.load(open(os.path.join(SNAPSHOT, f"{theme}-prototype.json")))
        pub = json.load(open(os.path.join(HERE, f"{theme}.public.json")))
        check(f"{theme}: derived_from is v18", pub.get("derived_from") == "phase0-snapshot-v18-2026-12-05")
        check(f"{theme}: top-level structure",
              set(pub) == {"theme", "derived_from", "entities", "sources", "claims", "relations"})
        pub_claims = {c["id"].split(":")[1]: c for c in pub["claims"]}
        published += len(pub_claims)
        check(f"{theme}: claim count", len(pub_claims) == EXPECTED_CLAIMS[theme],
              f"({len(pub_claims)})")
        for c in orig["claims"]:
            if c["id"] not in pub_claims:
                excluded_seen.add((theme, c["id"]))
        orig_claims = {c["id"]: c for c in orig["claims"]}
        for cid, p in pub_claims.items():
            o = orig_claims[cid]
            if (theme, cid) in STATEMENT_EXCEPTIONS:
                check(f"{theme}:{cid} statement matches documented exception wording",
                      p["statement"] == STATEMENT_EXCEPTIONS[(theme, cid)])
            else:
                check(f"{theme}:{cid} statement unchanged", p["statement"] == o["statement"])
            check(f"{theme}:{cid} basis_grade unchanged",
                  p["evaluation"]["basis_grade"] == o["evaluation"].get("basis_grade"))
            check(f"{theme}:{cid} conclusion_grade unchanged",
                  p["evaluation"]["conclusion_grade"] == o["evaluation"].get("conclusion_grade"))
            check(f"{theme}:{cid} history count unchanged",
                  len(p["evaluation"]["history"]) == len(o["evaluation"]["history"]),
                  f"({len(p['evaluation']['history'])})")
            ev = p["evaluation"]
            check(f"{theme}:{cid} allowed values",
                  p["type"] in ("description", "interpretation", "absence")
                  and ev["basis_grade"] in ("A", "B", "C", "D")
                  and ev["conclusion_grade"] in ("confirmed", "likely", "possible", "unresolved", None))
            for h in ev["history"]:
                check(f"{theme}:{cid} history entry schema",
                      set(h) == {"date", "trigger", "basis_grade", "conclusion_grade", "summary"})
            for s in p["sources"]:
                ot = s.get("original_text")
                if ot:
                    rev = find_review(theme, p["id"], s["source_id"], ot)
                    check(f"{theme}:{cid} quotation within limit and reviewed",
                          len(ot) <= limit and rev is not None
                          and rev["public_length"] == len(ot),
                          f"({len(ot)} chars, limit {limit})")
                if s["source_id"].split(":")[1] == OHARAE_SOURCE.get(theme):
                    check(f"{theme}:{cid} Oharae attribution present",
                          s.get("edition") == ATTRIBUTION)
        ids = ([c["id"] for c in pub["claims"]] + [e["id"] for e in pub["entities"]]
               + [s["id"] for s in pub["sources"]] + [r["id"] for r in pub["relations"]])
        check(f"{theme}: IDs unique", len(ids) == len(set(ids)), f"({len(ids)} ids)")
        ent_ids = {e["id"] for e in pub["entities"]}
        clm_ids = {c["id"] for c in pub["claims"]}
        src_ids = {s["id"] for s in pub["sources"]}
        bad = []
        for c in pub["claims"]:
            bad += [r for r in c["subject_entity_ids"] if r not in ent_ids]
            bad += [r for r in c["basis_claim_ids"] if r not in clm_ids]
            bad += [s["source_id"] for s in c["sources"] if s["source_id"] not in src_ids]
            if c["absence_record"]:
                bad += [cs["source_id"] for cs in c["absence_record"]["checked_sources"]
                        if cs["source_id"] not in src_ids]
        for e in pub["entities"]:
            for key in ("name_basis_claim_ids", "display_name_basis_claim_ids",
                        "summary_basis_claim_ids"):
                bad += [r for r in (e.get(key) or []) if r not in clm_ids]
        for r in pub["relations"]:
            bad += [x for x in (r["from_entity_id"], r["to_entity_id"]) if x not in ent_ids]
            bad += [b for b in (r.get("basis_claim_ids") or []) if b not in clm_ids]
        check(f"{theme}: typed references resolve", not bad, str(bad[:3]))
        blob = json.dumps(pub, ensure_ascii=False)
        found = [w for w in FORBIDDEN if w in blob]
        check(f"{theme}: no internal strings", not found, str(found))
        excluded_ids = ({f"{theme}:{s['id']}" for s in orig["sources"]} - src_ids) \
            | ({f"{theme}:{c['id']}" for c in orig["claims"]} - clm_ids) \
            | ({f"{theme}:{e['id']}" for e in orig["entities"]} - ent_ids) \
            | ({f"{theme}:{r['id']}" for r in orig.get("relations") or []}
               - {r["id"] for r in pub["relations"]})
        leaked = [x for x in excluded_ids if x in blob]
        check(f"{theme}: no excluded record IDs in public data", not leaked, str(leaked[:3]))
        for s in pub["sources"]:
            if s["id"].split(":")[1] == OHARAE_SOURCE.get(theme):
                check(f"{theme}: Oharae source record attribution",
                      s.get("attribution") == ATTRIBUTION and s.get("edition") == ATTRIBUTION)
        from collections import Counter
        pub_quotes = Counter((c["id"], s["source_id"], s["original_text"])
                             for c in pub["claims"] for s in c["sources"]
                             if s.get("original_text"))
        rev_quotes = Counter((e["claim_id"], e["source_id"], e["quoted_text"])
                             for e in reviewed_list if e["theme"] == theme)
        check(f"{theme}: quotation review is exactly 1:1 with public quotations",
              pub_quotes == rev_quotes,
              f"unreviewed={list((pub_quotes - rev_quotes).elements())} "
              f"extra={list((rev_quotes - pub_quotes).elements())}")
    check("published count is 28", published == 28, f"({published})")
    check("excluded set is exactly amanoiwato CLM-000008/000009",
          excluded_seen == EXPECTED_EXCLUDED, str(excluded_seen))

    print("== F. Wikisource source excluded from seoritsuhime public data ==")
    pub = json.load(open(os.path.join(HERE, "seoritsuhime.public.json")))
    blob = json.dumps(pub, ensure_ascii=False)
    check("seoritsuhime:SRC-000005 appears nowhere", "seoritsuhime:SRC-000005" not in blob)
    c7 = next(c for c in pub["claims"] if c["id"] == "seoritsuhime:CLM-000007")
    check("seoritsuhime:CLM-000007 keeps 2 primary sources + 2 r5 secondary sources",
          [s["source_id"] for s in c7["sources"]] ==
          ["seoritsuhime:SRC-000003", "seoritsuhime:SRC-000001",
           "seoritsuhime:SRC-000006", "seoritsuhime:SRC-000007"],
          str([s["source_id"] for s in c7["sources"]]))

    print("== G. rights ledger correspondence ==")
    ledger = json.load(open(os.path.join(HERE, "rights-ledger.json")))
    ledger_ref_ids = set()
    for w in ledger["sources"]:
        for part in w.get("source_ref", "").split("/"):
            part = part.strip()
            if part:
                ledger_ref_ids.add(part)
    all_src_ids = set()
    for theme in THEMES:
        orig = json.load(open(os.path.join(SNAPSHOT, f"{theme}-prototype.json")))
        all_src_ids |= {f"{theme}:{s['id']}" for s in orig["sources"]}
    check("ledger source_ref set == all v18 source IDs (13)",
          ledger_ref_ids == all_src_ids,
          f"ledger-only={ledger_ref_ids - all_src_ids} missing={all_src_ids - ledger_ref_ids}")
    oharae_work = next(w for w in ledger["sources"] if w["work"].startswith("大祓詞"))
    collated = next(l for l in oharae_work["layers"] if l["layer"] == "collated_text")
    check("ledger Oharae collated_text is cc_by_4.0",
          collated["rights_status"] == "cc_by_4.0")

    print("== H. r1 transcription-string purge and source URLs ==")
    import copy as _copy
    for theme in THEMES:
        pub = json.load(open(os.path.join(HERE, f"{theme}.public.json")))
        blob = json.dumps(pub, ensure_ascii=False)
        for w in TRANSCRIPTION_STRINGS:
            if w == "速開都比咩" and theme == "seoritsuhime":
                # r5 exception: the string may occur ONLY inside the
                # notes of the added SRC-000006 record/entry, where it
                # is the dictionary's own wording being described.
                stripped = _copy.deepcopy(pub)
                allowed_notes = []
                for s in stripped["sources"]:
                    if s["id"] == "seoritsuhime:SRC-000006":
                        allowed_notes.append(s.get("quality_note") or "")
                        s["quality_note"] = ""
                for c in stripped["claims"]:
                    for s in c["sources"]:
                        if s["source_id"] == "seoritsuhime:SRC-000006":
                            allowed_notes.append(s.get("source_note") or "")
                            s["source_note"] = ""
                check("seoritsuhime: '速開都比咩' confined to SRC-000006 notes (r5)",
                      w not in json.dumps(stripped, ensure_ascii=False)
                      and blob.count(w) == sum(n.count(w) for n in allowed_notes)
                      and blob.count(w) > 0,
                      f"(occurrences {blob.count(w)})")
                continue
            check(f"{theme}: no transcription-derived string '{w}'", w not in blob)
        for s in pub["sources"]:
            expected = SOURCE_URLS.get(s["id"])
            if expected:
                check(f"{s['id']}: source url present", s.get("url") == expected)
            else:
                check(f"{s['id']}: source url intentionally absent", "url" not in s)

    print("== I. history full comparison + history-mapping.csv (r2) ==")
    import csv as _csv
    mapping_rows = list(_csv.DictReader(open(os.path.join(HERE, "history-mapping.csv"))))
    mapping_by_claim = {}
    for r in mapping_rows:
        mapping_by_claim.setdefault((r["theme"], r["claim_id"]), []).append(r)
    total_hist = 0
    for theme in THEMES:
        orig = json.load(open(os.path.join(SNAPSHOT, f"{theme}-prototype.json")))
        pub = json.load(open(os.path.join(HERE, f"{theme}.public.json")))
        orig_claims = {c["id"]: c for c in orig["claims"]}
        for p in pub["claims"]:
            cid = p["id"].split(":")[1]
            o = orig_claims[cid]
            oh, ph = o["evaluation"]["history"], p["evaluation"]["history"]
            for i, (oe, pe) in enumerate(zip(oh, ph)):
                total_hist += 1
                check(f"{theme}:{cid} history[{i}] full tuple match",
                      (oe["date"], oe["trigger"], oe.get("basis_grade"), oe.get("conclusion_grade"))
                      == (pe["date"], pe["trigger"], pe.get("basis_grade"), pe.get("conclusion_grade")))
            rows = mapping_by_claim.get((theme, cid), [])
            check(f"{theme}:{cid} history-mapping rows == history entries",
                  len(rows) == len(oh), f"({len(rows)} vs {len(oh)})")
            for i, r in enumerate(rows):
                oe, pe = oh[i], ph[i]
                check(f"{theme}:{cid} history-mapping[{i}] matches v18 and public",
                      r["proto_date"] == oe["date"] and r["proto_trigger"] == oe["trigger"]
                      and r["proto_basis_grade"] == (oe.get("basis_grade") or "")
                      and r["proto_conclusion_grade"] == (oe.get("conclusion_grade") or "")
                      and r["proto_reason"] == oe["reason"]
                      and r["public_date"] == pe["date"] and r["public_trigger"] == pe["trigger"]
                      and r["public_summary"] == pe["summary"])
    check("history-mapping total rows is 74", len(mapping_rows) == 74 and total_hist == 74,
          f"({len(mapping_rows)})")

    print("== J. entity/source/claim-record allowlist diff vs v18 (r2) ==")
    def norm_ids(v, theme):
        if isinstance(v, str):
            return v[len(theme) + 1:] if v.startswith(theme + ":") else v
        if isinstance(v, list):
            return [norm_ids(x, theme) for x in v]
        return v

    for theme in THEMES:
        orig = json.load(open(os.path.join(SNAPSHOT, f"{theme}-prototype.json")))
        pub = json.load(open(os.path.join(HERE, f"{theme}.public.json")))
        titles = {s["id"]: s["title"] for s in orig["sources"]}
        # --- entities ---
        orig_ents = {e["id"]: e for e in orig["entities"]}
        pub_ents = {e["id"].split(":")[1]: e for e in pub["entities"]}
        check(f"{theme}: entity set matches v18 subjects", set(pub_ents) <= set(orig_ents)
              and len(pub_ents) == len(pub["entities"]))
        for eid, p in pub_ents.items():
            o = orig_ents[eid]
            problems = []
            expected_keys = {k for k, v in o.items()
                             if k not in ("created_at", "updated_at", "status") and v is not None}
            if set(p) != expected_keys:
                problems.append(f"keys {sorted(set(p) ^ expected_keys)}")
            for k in ("name", "display_name", "kind", "summary"):
                if p.get(k) != o.get(k):
                    problems.append(k)
            exp_variants = ENTITY_VARIANT_EXCEPTIONS.get((theme, eid), o.get("name_variants"))
            if p.get("name_variants") != exp_variants:
                problems.append("name_variants")
            for k in ("name_basis_claim_ids", "display_name_basis_claim_ids", "summary_basis_claim_ids"):
                if norm_ids(p.get(k), theme) != (o.get(k) or []):
                    problems.append(k)
            for k in ("name_note", "display_name_note"):
                allowed = {o.get(k)}
                fix = ENTITY_NOTE_FIXES.get((theme, eid), {})
                if k in fix:
                    allowed.add(fix[k])
                if k == "display_name_note" and (theme, eid) in DISPLAY_NOTE_REPLACED:
                    allowed.add(GENERIC_DISPLAY_NOTE)
                if p.get(k) not in allowed:
                    problems.append(k)
            check(f"{theme}:{eid} entity within allowlist", not problems, str(problems))
        # --- sources ---
        orig_srcs = {s["id"]: s for s in orig["sources"]}
        pub_srcs = {s["id"].split(":")[1]: s for s in pub["sources"]}
        check(f"{theme}: dropped source records == allowlist",
              set(orig_srcs) - set(pub_srcs) == DROPPED_SOURCE_RECORDS[theme],
              str(set(orig_srcs) - set(pub_srcs)))
        added_srcs = ADDED_SOURCE_RECORDS.get(theme, {})
        check(f"{theme}: added source records == r5 allowlist",
              set(pub_srcs) - set(orig_srcs) == set(added_srcs),
              str(set(pub_srcs) - set(orig_srcs)))
        for sid, p in pub_srcs.items():
            if sid in added_srcs:
                check(f"{theme}:{sid} added source record matches registered content",
                      p == added_srcs[sid],
                      "" if p == added_srcs[sid] else f"got {sorted(set(p.items()) ^ set(added_srcs[sid].items()))[:2]}")
                continue
            o = orig_srcs[sid]
            problems = []
            allowed_keys = {"id", "title", "kind", "established", "edition",
                            "text_quality_default", "quality_note", "attribution", "url"}
            if not set(p) <= allowed_keys:
                problems.append(f"keys {sorted(set(p) - allowed_keys)}")
            for k in ("title", "kind", "established", "text_quality_default"):
                if p.get(k) != o.get(k):
                    problems.append(k)
            if p.get("edition") != EDITION_BY_WORK.get(work_of(o["title"])):
                problems.append("edition")
            is_ns = (o["title"] or "").startswith("日本書紀")
            if is_ns and p.get("quality_note") != QUALITY_NOTE_NS:
                problems.append("quality_note")
            if not is_ns and "quality_note" in p:
                problems.append("quality_note-unexpected")
            is_oharae = sid == OHARAE_SOURCE.get(theme)
            if is_oharae and p.get("attribution") != ATTRIBUTION:
                problems.append("attribution")
            if not is_oharae and "attribution" in p:
                problems.append("attribution-unexpected")
            check(f"{theme}:{sid} source within allowlist", not problems, str(problems))
        # --- claims: records, scope, source entries, absence records ---
        orig_claims = {c["id"]: c for c in orig["claims"]}
        for p in pub["claims"]:
            cid = p["id"].split(":")[1]
            o = orig_claims[cid]
            problems = []
            for k in ("type", "evidence_types"):
                if p.get(k) != o.get(k):
                    problems.append(k)
            for k in ("subject_entity_ids", "basis_claim_ids"):
                if norm_ids(p.get(k), theme) != (o.get(k) or []):
                    problems.append(k)
            sexc = SCOPE_EXCEPTIONS.get((theme, cid))
            expected_scope = sexc if sexc is not None else apply_subs(o.get("scope"))
            if p.get("scope") != expected_scope:
                problems.append("scope")
            check(f"{theme}:{cid} claim record within allowlist", not problems, str(problems))
            # source entries (list-based matching since r5: a claim
            # may carry two entries for the same source, and entries
            # added on the public side are matched exactly)
            o_entries = [s for s in o["sources"]
                         if (theme, cid, s["source_id"]) not in DROPPED_SOURCE_ENTRIES]
            p_list = list(p["sources"])
            used = [False] * len(p_list)
            eproblems = []

            def take(pred):
                for i, pe in enumerate(p_list):
                    if not used[i] and pred(pe):
                        used[i] = True
                        return pe
                return None

            for oe in o_entries:
                sid = oe["source_id"]
                exp = {}
                exp["source_id"] = f"{theme}:{sid}"
                for k in ("evidence_type", "text_quality", "original_notation",
                          "transcription", "translation_modern"):
                    if oe.get(k) is not None:
                        exp[k] = oe.get(k)
                exp["edition"] = EDITION_BY_WORK.get(work_of(titles.get(sid, "")))
                exp["location"] = clean_location(oe.get("location"))
                note = apply_subs(oe.get("source_note"))
                if (theme, cid, sid) in COMPOSITE_NOTE_KEYS:
                    note = (note + " " + COMPOSITE_NOTE) if note else COMPOSITE_NOTE
                if (theme, cid, sid) in EXTRA_SOURCE_NOTES:
                    note = EXTRA_SOURCE_NOTES[(theme, cid, sid)]
                if note is not None:
                    exp["source_note"] = note

                def pred(pe, exp=exp):
                    if any(pe.get(k) != v for k, v in exp.items()):
                        return False
                    return not (set(pe) - set(exp) - {"original_text"})

                pe = take(pred)
                if pe is None:
                    eproblems.append(f"{sid} no matching public entry")
                elif oe.get("original_text") is None and pe.get("original_text") is not None:
                    eproblems.append(f"{sid}.original_text unexpected")
            for ae in ADDED_SOURCE_ENTRIES.get((theme, cid), []):
                if take(lambda pe, ae=ae: pe == ae) is None:
                    eproblems.append(f"added entry {ae['source_id']} not found exact")
            if not all(used):
                eproblems.append("unmatched public entries remain")
            check(f"{theme}:{cid} source entries within allowlist", not eproblems,
                  str(eproblems[:4]))
            # absence record
            if o.get("absence_record") is None:
                if p.get("absence_record") is not None:
                    check(f"{theme}:{cid} absence record within allowlist", False,
                          "unexpected absence_record")
                continue
            oa, pa = o["absence_record"], p.get("absence_record") or {}
            exp = {"method": METHOD_PUBLIC.get(oa.get("method")),
                   "search_terms": SEARCH_TERMS_EXCEPTIONS.get((theme, cid), oa.get("search_terms")),
                   "checked_at": oa.get("checked_at"),
                   "checked_sources": [
                       {"source_id": f"{theme}:{cs['source_id']}",
                        "edition": EDITION_BY_WORK.get(work_of(titles.get(cs["source_id"], ""))),
                        "range": apply_subs(cs.get("range")),
                        "evidence_type": cs.get("evidence_type"),
                        "text_quality": cs.get("text_quality")}
                       for cs in oa["checked_sources"]]}
            for k in ("search_terms_note", "result"):
                if oa.get(k) is not None:
                    exc = SEARCH_TERMS_NOTE_EXCEPTIONS.get((theme, cid)) if k == "search_terms_note" else None
                    exp[k] = exc if exc is not None else apply_subs(oa[k])
            check(f"{theme}:{cid} absence record within allowlist", pa == exp,
                  "" if pa == exp else f"keys {sorted(set(pa) ^ set(exp))}")
        # --- relations ---
        orig_rels = {r["id"]: r for r in orig.get("relations") or []}
        pub_rels = {r["id"].split(":")[1]: r for r in pub["relations"]}
        check(f"{theme}: relation set matches", set(pub_rels) == set(orig_rels),
              str(set(pub_rels) ^ set(orig_rels)))
        for rid, p in pub_rels.items():
            o = orig_rels[rid]
            problems = []
            if set(p) != set(o) - {"approved_at", "approved_by", "created_at", "status", "updated_at"}:
                problems.append("keys")
            for k in ("basis_type", "editorial_reason", "kind", "note"):
                if p.get(k) != o.get(k):
                    problems.append(k)
            for k in ("from_entity_id", "to_entity_id"):
                if norm_ids(p.get(k), theme) != o.get(k):
                    problems.append(k)
            if norm_ids(p.get("basis_claim_ids"), theme) != (o.get("basis_claim_ids") or []):
                problems.append("basis_claim_ids")
            check(f"{theme}:{rid} relation within allowlist", not problems, str(problems))

    print("== K. diff-vs-v18.csv recompute (r2) ==")
    expected_rows = build_diff_rows(SNAPSHOT, HERE)
    with open(os.path.join(HERE, "diff-vs-v18.csv"), newline="") as f:
        actual = list(_csv.reader(f))
    check("diff CSV header matches r2 schema", actual[0] == DIFF_HEADER, str(actual[0]))
    check("diff CSV row count is 28", len(actual) - 1 == 28, f"({len(actual) - 1})")
    for i, exp in enumerate(expected_rows):
        got = actual[i + 1] if i + 1 < len(actual) else []
        check(f"diff CSV row {exp[0]}:{exp[1]} matches recompute", got == exp,
              "" if got == exp else f"csv={got} recomputed={exp}")

    print("== L. r3 reading-basis consistency ==")
    for theme in THEMES:
        pub = json.load(open(os.path.join(HERE, f"{theme}.public.json")))
        blob = json.dumps(pub, ensure_ascii=False)
        for w in READING_PRESUPPOSING_PHRASES:
            check(f"{theme}: no reading-presupposing phrase '{w}'", w not in blob)
    seo = json.load(open(os.path.join(HERE, "seoritsuhime.public.json")))
    har = json.load(open(os.path.join(HERE, "haraedo.public.json")))
    seo_ents = {e["id"]: e for e in seo["entities"]}
    har_ents = {e["id"]: e for e in har["entities"]}
    check("seoritsuhime:ENT-000003 variants exclude unconfirmed reading",
          seo_ents["seoritsuhime:ENT-000003"]["name_variants"] == [])
    check("haraedo:ENT-000002 variants exclude unconfirmed reading",
          har_ents["haraedo:ENT-000002"]["name_variants"] == [])
    check("seoritsuhime:ENT-000002 keeps legitimate variant (Kojiki goddess)",
          "ハヤアキツヒメ" in seo_ents["seoritsuhime:ENT-000002"]["name_variants"])
    c7 = next(c for c in seo["claims"] if c["id"] == "seoritsuhime:CLM-000007")
    check("seoritsuhime:CLM-000007 scope enumerates basis (a)/(b)/(c) and weakness",
          all(s in c7["scope"] for s in ("(a)", "(b)", "(c)", "仮説としては弱い",
                                         "読みの一致は根拠として確定できない")))
    c8 = next(c for c in har["claims"] if c["id"] == "haraedo:CLM-000008")
    check("haraedo:CLM-000008 search_terms kept as search record",
          c8["absence_record"]["search_terms"] == ["速開都咩", "ハヤアキツヒメ"])
    check("haraedo:CLM-000008 note states term does not establish reading",
          "読みの確定を意味しない" in c8["absence_record"]["search_terms_note"])

    print("== M. r4 text/interpretation separation (CLM-000007) ==")
    for theme in THEMES:
        pub = json.load(open(os.path.join(HERE, f"{theme}.public.json")))
        blob = json.dumps(pub, ensure_ascii=False)
        for phrase in ("水の女神", "水門の女神"):
            check(f"{theme}: no deity-classification phrase '{phrase}'", phrase not in blob)
    check("seoritsuhime:CLM-000007 scope states role-similarity is interpretation",
          "認めるのは解釈であり" in c7["scope"]
          and "海へ持ち出された罪を呑む神として記される" in c7["scope"]
          and "「水戸の神」とされ" in c7["scope"])
    check("seoritsuhime:CLM-000007 statement separates view existence from primary-source support",
          "事典類に同一の神として記述するものがある" in c7["statement"]
          and "一次資料から同一性は導けない" in c7["statement"]
          and "仮説を立てることはできる" not in c7["statement"])

    print("== N. r5 secondary-source traceability ==")
    for theme in THEMES:
        pub = json.load(open(os.path.join(HERE, f"{theme}.public.json")))
        blob = json.dumps(pub, ensure_ascii=False)
        check(f"{theme}: Aoki Kigen not mentioned in public data", "青木" not in blob)
    seo = json.load(open(os.path.join(HERE, "seoritsuhime.public.json")))
    c6 = next(c for c in seo["claims"] if c["id"] == "seoritsuhime:CLM-000006")
    check("seoritsuhime:CLM-000006 carries 2 source entries (r5 continuation added)",
          len(c6["sources"]) == 2, f"({len(c6['sources'])})")
    cont = [s for s in c6["sources"]
            if s.get("location") == "古事記上巻・神生みの段（直後の段落）"]
    check("seoritsuhime:CLM-000006 continuation quotation covers scope (c) second half",
          len(cont) == 1 and len(cont[0]["original_text"]) <= 80
          and all(s in cont[0]["original_text"] for s in
                  ("河海によりて持ち別けて", "天の水分の神", "國の水分の神")),
          f"({len(cont[0]['original_text']) if cont else 0} chars)")
    # live reachability of the two added secondary sources: the pages
    # must be fetchable and must contain the descriptions the public
    # notes attribute to them. (Network-dependent by design, r5.)
    import urllib.request as _urlreq
    url_expectations = [
        ("seoritsuhime:SRC-000006", SOURCE_URLS["seoritsuhime:SRC-000006"],
         ("速開都比咩神の神名でみえる", "日本人名大辞典+Plus")),
        ("seoritsuhime:SRC-000007", SOURCE_URLS["seoritsuhime:SRC-000007"],
         ("別の神と考えられる", "はやあきつめ")),
    ]
    for label, url, phrases in url_expectations:
        try:
            req = _urlreq.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with _urlreq.urlopen(req, timeout=20) as resp:
                body = resp.read().decode("utf-8", errors="ignore")
                status = resp.status
            ok = status == 200 and all(ph in body for ph in phrases)
            detail = f"(HTTP {status})"
        except Exception as e:  # noqa: BLE001 - reported as FAIL detail
            ok, detail = False, f"({type(e).__name__}: {e})"
        check(f"{label}: URL reachable with expected description", ok, detail)

    print("== generated JSON SHA-256 (record) ==")
    for theme in THEMES:
        print(f"  {sha256(os.path.join(HERE, f'{theme}.public.json'))}  {theme}.public.json")

    print(f"== result: {'ALL PASS' if not failures else 'FAILURES: ' + str(failures)} ==")
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
