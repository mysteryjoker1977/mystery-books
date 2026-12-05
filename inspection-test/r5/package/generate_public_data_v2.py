#!/usr/bin/env python3
"""Generate the v2 candidate public-data package from snapshot v18.

Source of truth (READ ONLY):
  hidden_files/snapshots/phase0-snapshot-v18-2026-12-05/*.json
  (Sora final inspection PASS, 2026-12-05)

Candidate scope (28 claims): seoritsuhime all 12, haraedo all 9,
amanoiwato CLM-000001..000007. Amanoiwato CLM-000008 (eclipse) and
CLM-000009 (kagura) stay excluded (secondary-source dependent, separate
matter). The two formerly withdrawn claims (seoritsuhime CLM-000005,
haraedo CLM-000008) are included as candidates because their return
condition (Rekihaku Engishiki TEI = CC BY 4.0, confirmed 2026-12-04)
is met; final publication still needs the director's separate approval.

Outputs (this directory only): <theme>.public.json, generation-report.md,
quotation-review.json. Nothing outside this directory is written.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SNAPSHOT = os.path.join(HERE, "..", "..", "hidden_files", "snapshots",
                        "phase0-snapshot-v18-2026-12-05")

PUBLISHABLE = {
    "seoritsuhime": ["CLM-000001", "CLM-000002", "CLM-000003", "CLM-000004",
                     "CLM-000005", "CLM-000006", "CLM-000007", "CLM-000008",
                     "CLM-000009", "CLM-000010", "CLM-000011", "CLM-000012"],
    "haraedo": ["CLM-000001", "CLM-000002", "CLM-000003", "CLM-000004",
                "CLM-000005", "CLM-000006", "CLM-000007", "CLM-000008",
                "CLM-000009"],
    "amanoiwato": ["CLM-000001", "CLM-000002", "CLM-000003", "CLM-000004",
                   "CLM-000005", "CLM-000006", "CLM-000007"],
}

ATTRIBUTION_OHARAE = ("出典：デジタル延喜式（国立歴史民俗博物館 khirin）"
                      "『延喜式』巻八「祝詞」六月晦大祓、校訂本文。"
                      "CC BY 4.0（https://creativecommons.org/licenses/by/4.0/）")

EDITION_BY_WORK = {
    "古事記": "『校註 古事記』（角川文庫、武田祐吉 注釈校訂、親本：眞福寺本）",
    "日本書紀": "『訓読日本書紀』（岩波文庫、黒板勝美編）を底本とする全文テキスト（雲居の文庫がCC0で配布するOCRテキスト）",
    "倭姫命世記": "『国史大系』第7巻（吉川弘文館）",
    "大祓詞": ATTRIBUTION_OHARAE,
}

# Source entries removed from the public data even though the claim is
# kept: the Wikisource transcription is, per the v17/v18 inspection
# settlement, referenced for identification only and is NOT a public
# basis. The statement of CLM-000007 is unchanged; only this source
# entry is dropped so no reference dangles.
DROPPED_SOURCE_ENTRIES = {("seoritsuhime", "CLM-000007", "SRC-000005")}

FORBIDDEN = ["コーパス", ".txt", "プロジェクトH", "試作", "changed_by",
             "corpus", "kuma", "workspace", "MANIFEST", "ソラ", "総監督"]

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


def apply_subs(value):
    if isinstance(value, str):
        for old, new in TEXT_SUBS:
            value = value.replace(old, new)
        return value
    if isinstance(value, dict):
        return {k: apply_subs(v) for k, v in value.items()}
    if isinstance(value, list):
        return [apply_subs(v) for v in value]
    return value
# History summaries for v18 candidate claims, keyed (theme, claim_id, index).
# Meaning-preserving public rewrites of the source-of-truth history
# reasons: dates, grade changes, reasons and triggers are kept in the
# structured fields; summaries avoid internal names and file names.
HISTORY_SUMMARIES = {
    # --- seoritsuhime ---
    ("seoritsuhime", "CLM-000001", 0): "先行調査において一次資料を直接照合して登録",
    ("seoritsuhime", "CLM-000002", 0): "先行調査において一次資料を直接照合して登録",
    ("seoritsuhime", "CLM-000002", 1): "検収時の見直し：本文の語と文脈に合わせて文面を整理（原文にない解釈語を外し、動詞を原文の表記に寄せた）",
    ("seoritsuhime", "CLM-000002", 2): "検収時の見直し：引用を直前の文脈まで広げ、箇所表記を訂正。罪の列挙との関係は注記で明示し、直接記述と解釈の境界を示した",
    ("seoritsuhime", "CLM-000002", 3): "検収時の見直し：文面を本文の直接記述（所在・神名・動作）に限定し、罪との対応づけは解釈の Claim で扱う形に整理。評価は変更なし",
    ("seoritsuhime", "CLM-000003", 0): "先行調査で確認して登録",
    ("seoritsuhime", "CLM-000003", 1): "検収時の見直し：底本本文から直接示せない成立年代の記述を文面から外し、収録の事実に絞った",
    ("seoritsuhime", "CLM-000004", 0): "先行調査において、原典テキストの全文検索と目視照合を実施して登録",
    ("seoritsuhime", "CLM-000004", 1): "検収時の見直し：根拠にOCR由来のテキスト（品質B）を含むため、評価ルールに基づき根拠評価をAからBへ変更",
    ("seoritsuhime", "CLM-000005", 0): "先行調査で確認して登録（不在は集団レベルの現象として記録）",
    ("seoritsuhime", "CLM-000005", 1): "検収時の見直し：根拠にOCR由来のテキスト（品質B）を含むため、評価ルールに基づき根拠評価をAからBへ変更",
    ("seoritsuhime", "CLM-000005", 2): "公開判断：根拠の権利確認が済むまで公開を見送り（2026-12-03）。Claim登録と評価は変更なし。権利確認ができれば公開対象に復帰する",
    ("seoritsuhime", "CLM-000006", 0): "先行調査で確認して登録",
    ("seoritsuhime", "CLM-000006", 1): "検収時の見直し：範囲の記述で神を指す表記を、採用本文の表記に統一。評価は変更なし",
    ("seoritsuhime", "CLM-000008", 0): "先行調査において一次資料を直接照合して登録",
    ("seoritsuhime", "CLM-000008", 1): "検収時の見直し：別版テキストの表記例を出典として追加した",
    ("seoritsuhime", "CLM-000008", 2): "検収時の見直し：別版の表記についての断定をやめ、特定の転写における表記に限定。出典の再現性が欠けるため、公開根拠としての採用は保留と明示した",
    ("seoritsuhime", "CLM-000008", 3): "検収時の見直し：根拠の注記についても同趣旨に整理（断定をやめ、転写における表記に限定し、公開根拠としての採用は保留と明示）",
    ("seoritsuhime", "CLM-000008", 4): "検収時の見直し：Claimは保留とせず、命題を採用本文での出現に限定する判断とした。転写の記録は公開されない研究記録に移し、評価は変更なし",
    ("seoritsuhime", "CLM-000007", 0): "先行調査の結論どおり、同一性は未確定として登録",
    ("seoritsuhime", "CLM-000007", 1): "検収時の見直し：類似名の存在は同一性の証明にならないため、断定文から仮説の提示へ書き換えた。根拠C・未解決は維持",
    ("seoritsuhime", "CLM-000007", 2): "検収時の見直し：転写に見られる表記であることを明示する形に改め、確立した別名とは読めない文面にした。あわせて転写の出典を、識別のためにのみ参照する条件で根拠に追加。根拠C・未解決は維持",
    ("seoritsuhime", "CLM-000010", 0): "先行調査の評価（確信度C）を引き継いで登録",
    ("seoritsuhime", "CLM-000010", 1): "検収時の見直し：根拠資料を『倭姫命世記』（国史大系第7巻）に特定し、照合記録に基づき根拠評価をCからBへ変更",
    ("seoritsuhime", "CLM-000009", 0): "先行調査の評価（確信度C）を引き継いで登録",
    ("seoritsuhime", "CLM-000009", 1): "検収指摘により、文の断定形を格付け（可能性）に合わせて修正。評価は変更なし",
    ("seoritsuhime", "CLM-000009", 2): "検収時の見直し：調査範囲を超える否定の断定を解消し、中世の文献で確認できることと成立時期は確定できないことを明示する文面に修正。評価は変更なし",
    ("seoritsuhime", "CLM-000011", 0): "先行調査の結論（最終承認を経て公開済みの読み）を引き継いで登録",
    ("seoritsuhime", "CLM-000011", 1): "検収時の見直し：前段を確認可能な記述に絞り、位置づけは解釈として、根拠をAからCへ引き下げた",
    ("seoritsuhime", "CLM-000011", 2): "検収時の見直し：文面を解釈部分だけに整理し、確認可能な記述部分は土台の記述 Claim に委ねる形にした。根拠C・結論は維持",
    ("seoritsuhime", "CLM-000011", 3): "検収時の見直し：土台の記述 Claim の限定に合わせ、範囲の参照表現を改め、罪との対応づけが本 Claim の解釈であることを明示。文面・評価は変更なし",
    ("seoritsuhime", "CLM-000012", 0): "先行調査において一次資料を直接照合して登録",
    ("seoritsuhime", "CLM-000012", 1): "検収時の見直し：記述 Claim として神名の列挙に絞り、箇所表記も訂正。役割と連鎖の解釈は解釈 Claim が担う形に整理",
    ("seoritsuhime", "CLM-000012", 2): "検収時の見直し：根拠の引用表記の誤記を、引用原文の表記に合わせて訂正。評価は変更なし",
    # --- haraedo ---
    ("haraedo", "CLM-000001", 0): "先行調査において一次資料を直接照合して登録",
    ("haraedo", "CLM-000001", 1): "検収時の見直し：別版テキストの表記例を出典として追加した",
    ("haraedo", "CLM-000001", 2): "検収時の見直し：別版の表記についての断定をやめ、特定の転写における表記に限定。出典の再現性が欠けるため、公開根拠としての採用は保留と明示した",
    ("haraedo", "CLM-000001", 3): "検収時の見直し：根拠の注記についても同趣旨に整理（断定をやめ、転写における表記に限定し、公開根拠としての採用は保留と明示）",
    ("haraedo", "CLM-000001", 4): "検収時の見直し：文面から転写の表記の文を削除し、採用本文における出現に限定。根拠からも転写の出典を外し、転写の記録は公開されない研究記録に移した。評価は変更なし",
    ("haraedo", "CLM-000002", 0): "先行調査において一次資料を直接照合して登録",
    ("haraedo", "CLM-000003", 0): "先行調査において一次資料を直接照合して登録",
    ("haraedo", "CLM-000003", 1): "検収時の見直し：箇所表記を原文照合に基づき訂正",
    ("haraedo", "CLM-000004", 0): "先行調査において一次資料を直接照合して登録",
    ("haraedo", "CLM-000004", 1): "検収時の見直し：本文の語と文脈に合わせて文面を整理（原文にない解釈語を外した）",
    ("haraedo", "CLM-000004", 2): "検収時の見直し：根拠の注記の断定を転写における表記に限定し、出典の再現性欠如と公開根拠採用の保留を明示。引用を直前の連鎖句まで広げ、直接記述と解釈の境界を注記で示した",
    ("haraedo", "CLM-000004", 3): "検収時の見直し：文面を本文の直接記述（所在・神名・動作）に限定し、表記も採用本文の表記に限った。評価は変更なし",
    ("haraedo", "CLM-000004", 4): "検収時の見直し：根拠の注記に残っていた転写の表記と保留説明を除去（採用本文の引用の根拠には不要なため）。転写の記録は公開されない研究記録に移した。評価は変更なし",
    ("haraedo", "CLM-000005", 0): "先行調査において一次資料を直接照合して登録",
    ("haraedo", "CLM-000005", 1): "検収時の見直し：本文の語の整理と、箇所表記を行をまたぐ範囲へ訂正",
    ("haraedo", "CLM-000005", 2): "検収時の見直し：箇所表記を訂正し、引用を直前の連鎖句まで広げた。罪の列挙との関係は注記で明示し、直接記述と解釈の境界を示した",
    ("haraedo", "CLM-000005", 3): "検収時の見直し：文面を本文の直接記述（所在・神名・動作）に限定。評価は変更なし",
    ("haraedo", "CLM-000006", 0): "先行調査において一次資料を直接照合して登録",
    ("haraedo", "CLM-000006", 1): "検収時の見直し：本文の語の整理と、箇所表記を訂正",
    ("haraedo", "CLM-000006", 2): "検収時の見直し：引用を直前の連鎖句まで広げ、罪の列挙との関係を注記で明示し、直接記述と解釈の境界を示した",
    ("haraedo", "CLM-000006", 3): "検収時の見直し：文面を本文の直接記述（所在・神名・動作）に限定。評価は変更なし",
    ("haraedo", "CLM-000007", 0): "先行調査において一次資料を直接照合して登録",
    ("haraedo", "CLM-000007", 1): "検収時の見直し：記述 Claim として神名の列挙に絞り、箇所表記も訂正。役割と連鎖の解釈は解釈 Claim が担う形に整理",
    ("haraedo", "CLM-000007", 2): "検収時の見直し：根拠の注記の断定を転写における表記に限定し、出典の再現性欠如と公開根拠採用の保留を明示した",
    ("haraedo", "CLM-000007", 3): "検収時の見直し：根拠の注記に残っていた転写の表記と保留説明を除去。転写の記録は公開されない研究記録に移した。評価は変更なし",
    ("haraedo", "CLM-000008", 0): "先行調査で確認して登録",
    ("haraedo", "CLM-000008", 1): "検収時の見直し：根拠にOCR由来のテキスト（品質B）を含むため、評価ルールに基づき根拠評価をAからBへ変更",
    ("haraedo", "CLM-000008", 2): "公開判断：根拠の権利確認が済むまで公開を見送り（2026-12-03）。Claim登録と評価は変更なし。権利確認ができれば公開対象に復帰する",
    ("haraedo", "CLM-000009", 0): "本文の連鎖構造に基づく読みとして登録",
    ("haraedo", "CLM-000009", 1): "検収時の見直し：「機能的な連鎖」は順序と各役割を統合した研究上の解釈のため、根拠をAからCへ引き下げた（結論は維持）。段階の語も原文の動詞に合わせた",
    ("haraedo", "CLM-000009", 2): "検収時の見直し：土台の記述 Claim から罪との対応づけが外れたことに合わせ、その対応づけが本 Claim の解釈であることを範囲に明示し、土台の Claim を追加。文面・評価は変更なし",
    # --- amanoiwato ---
    ("amanoiwato", "CLM-000001", 0): "原典テキスト（古事記）で本文を確認して登録",
    ("amanoiwato", "CLM-000002", 0): "原典テキスト（古事記）で本文を確認して登録",
    ("amanoiwato", "CLM-000003", 0): "原典テキスト（古事記）で本文を確認して登録",
    ("amanoiwato", "CLM-000004", 0): "原典テキスト（日本書紀）で本文を確認して登録",
    ("amanoiwato", "CLM-000004", 1): "検収時の見直し：根拠にOCR由来のテキスト（品質B）を含むため、評価ルールに基づき根拠評価をAからBへ変更",
    ("amanoiwato", "CLM-000005", 0): "古事記・日本書紀の両書の本文で表記を確認して登録",
    ("amanoiwato", "CLM-000005", 1): "検収時の見直し：根拠にOCR由来のテキスト（品質B）を含むため、評価ルールに基づき根拠評価をAからBへ変更",
    ("amanoiwato", "CLM-000006", 0): "原典テキスト（古事記）で本文を確認して登録",
    ("amanoiwato", "CLM-000007", 0): "原典テキスト（古事記）の当該段を確認して登録",
}
# Quotation policy for the v2 candidate package: limit 80 chars.
# Oharae quotations follow the mapping table v3 (2026-12-04) final
# forms (whitespace removed, lengths recounted there). Composite
# 116-char excerpts are replaced by the 47-char re-excerpt of the
# four deity names joined with "…".
COMPOSITE_47 = "坐瀬織津比咩〈止〉云神…座〈須〉速開都咩〈止〉云神…気吹戸主〈止〉云神…速佐須良比咩〈登〉云神"
COMPOSITE_NOTE = (
    "この引用は原文の連続箇所ではなく、4柱の名を示す部分だけを「…」でつないだ再抜粋である。"
    "省略した箇所の原文：①「、大海原〈尓〉持出〈奈武〉、如此持出往〈波〉、荒塩之塩〈乃〉八百道〈乃〉八塩道之塩〈乃〉八百会〈尓〉」"
    "②「、持可可呑〈弖牟〉、如此〈久〉可可呑〈弖波〉、気吹戸坐〈須〉」"
    "③「、根国・底之国〈尓〉気吹放〈弖牟〉、如此〈久〉気吹放〈弖波〉、根国・底之国〈尓〉坐」。"
    "各柱の役割の原文は、個別の Claim の引用で別途示される。")

QUOTATION_TRIMS = {
    # Oharae, mapping v3 final forms
    ("seoritsuhime", "CLM-000001", "SRC-000003"): "佐久那太理〈尓〉落〈多支川〉速川〈能〉瀬坐瀬織津比咩〈止〉云神",
    ("seoritsuhime", "CLM-000002", "SRC-000003"): "坐瀬織津比咩〈止〉云神、大海原〈尓〉持出〈奈武〉",
    ("seoritsuhime", "CLM-000003", "SRC-000003"): "六月晦大祓〈十二月准此、〉集侍親王・諸王・諸臣・百官人等、諸聞食〈止〉宣",
    ("seoritsuhime", "CLM-000008", "SRC-000003"): "座〈須〉速開都咩〈止〉云神、持可可呑〈弖牟〉",
    ("seoritsuhime", "CLM-000007", "SRC-000003"): "座〈須〉速開都咩〈止〉云神、持可可呑〈弖牟〉",
    ("seoritsuhime", "CLM-000011", "SRC-000003"): "坐瀬織津比咩〈止〉云神、大海原〈尓〉持出〈奈武〉",
    ("seoritsuhime", "CLM-000012", "SRC-000003"): COMPOSITE_47,
    ("haraedo", "CLM-000001", "SRC-000001"): "座〈須〉速開都咩〈止〉云神",
    ("haraedo", "CLM-000004", "SRC-000001"): "速開都咩〈止〉云神、持可可呑〈弖牟〉",
    ("haraedo", "CLM-000005", "SRC-000001"): "気吹戸主〈止〉云神、根国・底之国〈尓〉気吹放〈弖牟〉",
    ("haraedo", "CLM-000006", "SRC-000001"): "速佐須良比咩〈登〉云神、持佐須良比失〈弖牟〉",
    ("haraedo", "CLM-000007", "SRC-000001"): COMPOSITE_47,
    ("haraedo", "CLM-000009", "SRC-000001"): COMPOSITE_47,
    # Amanoiwato, carried over from the v1 package trims
    ("amanoiwato", "CLM-000001", "SRC-000001"): "天照らす大御神見畏みて、天の石屋戸を開きてさし隠りましき",
    ("amanoiwato", "CLM-000004", "SRC-000002"): "乃ち天石窟に入りまして磐戶を門着しつ",
}

QUOTATION_REASONS = {
    ("seoritsuhime", "CLM-000001", "SRC-000003"): "「瀬織津比咩」の名の出現箇所そのもので、表記と出現の証拠として必要",
    ("seoritsuhime", "CLM-000002", "SRC-000003"): "瀬織津比咩の所在と動作（速川の瀬に坐し、大海原へ持ち出す）を直接示す文節として必要",
    ("seoritsuhime", "CLM-000003", "SRC-000003"): "六月晦大祓が延喜式に収録されて伝わることの直接の証拠として、冒頭の文が必要",
    ("seoritsuhime", "CLM-000006", "SRC-000001"): "「速秋津比賣」の名の出現箇所そのもので、表記の証拠として必要",
    ("seoritsuhime", "CLM-000008", "SRC-000003"): "「速開都咩」の名の出現箇所そのもので、採用本文の表記の証拠として必要",
    ("seoritsuhime", "CLM-000007", "SRC-000003"): "比較対象の一方の名の出現箇所として必要（仮説の土台の提示）",
    ("seoritsuhime", "CLM-000007", "SRC-000001"): "比較対象の他方の名の出現箇所として必要（仮説の土台の提示）",
    ("seoritsuhime", "CLM-000010", "SRC-000004"): "同一視を示す語句そのもの（短い語句）で、引用でなければ示せない",
    ("seoritsuhime", "CLM-000009", "SRC-000004"): "同一視を示す語句そのもの（短い語句）で、引用でなければ示せない",
    ("seoritsuhime", "CLM-000011", "SRC-000003"): "解釈の土台となる記述（瀬織津比咩の出現と動作）を示す文節として必要",
    ("seoritsuhime", "CLM-000012", "SRC-000003"): "4柱の名が順序どおり並ぶことの証拠として、名の部分のみを再抜粋したものが必要",
    ("haraedo", "CLM-000001", "SRC-000001"): "「速開都咩」の名の出現箇所そのもので、採用本文の表記の証拠として必要",
    ("haraedo", "CLM-000002", "SRC-000001"): "「気吹戸主」の名の出現箇所そのもので、表記の証拠として必要",
    ("haraedo", "CLM-000003", "SRC-000001"): "「速佐須良比咩」の名の出現箇所そのもので、表記の証拠として必要",
    ("haraedo", "CLM-000004", "SRC-000001"): "速開都咩の動作（持ちて呑み込む）を直接示す文節として必要",
    ("haraedo", "CLM-000005", "SRC-000001"): "気吹戸主の動作（根国・底之国へ吹き放つ）を直接示す文節として必要",
    ("haraedo", "CLM-000006", "SRC-000001"): "速佐須良比咩の動作（持ちて失わせる）を直接示す文節として必要",
    ("haraedo", "CLM-000007", "SRC-000001"): "4柱の名が順序どおり並ぶことの証拠として、名の部分のみを再抜粋したものが必要",
    ("haraedo", "CLM-000009", "SRC-000001"): "解釈の土台となる記述（4柱の並び）を示すため、名の部分のみを再抜粋したものが必要",
    ("amanoiwato", "CLM-000001", "SRC-000001"): "「天の石屋戸」に隠れた事実と表記そのものの直接の証拠として最小限必要",
    ("amanoiwato", "CLM-000002", "SRC-000001"): "天宇受売命が岩戸の前で舞ったことの直接の証拠として必要",
    ("amanoiwato", "CLM-000003", "SRC-000001"): "天手力男神が天照大御神を引き出したことの直接の証拠として必要",
    ("amanoiwato", "CLM-000004", "SRC-000002"): "日本書紀本文の表記「天石窟」と磐戸を閉ざした事実の直接の証拠として必要（一書は含めない）",
    ("amanoiwato", "CLM-000005", "SRC-000001"): "古事記側の表記の確認に必要最小限",
    ("amanoiwato", "CLM-000005", "SRC-000002"): "日本書紀側の表記の確認に必要最小限",
    ("amanoiwato", "CLM-000006", "SRC-000001"): "猿女の君の祖とする記述の直接の証拠として必要",
}

QUOTATION_JUDGMENTS = {
    ("seoritsuhime", "CLM-000001", "SRC-000003"): "対応表v3の引用確定案（31字）を採用。正本の32字から校訂注アンカー隣接の空白を除去した形で、内容の改変はない",
    ("seoritsuhime", "CLM-000002", "SRC-000003"): "対応表v3の引用確定案（24字）を採用。正本の79字（直前の文脈を含む）から、Claimが直接述べる所在・神名・動作の文節に絞った",
    ("seoritsuhime", "CLM-000003", "SRC-000003"): "対応表v3の引用確定案（36字）を採用。読み注内の読点は原文どおり残す（対応表v3のA3判断）。正本の35字との差はこの読点1字のみ",
    ("seoritsuhime", "CLM-000006", "SRC-000001"): "名の出現文節のみで、表記「速秋津比賣」自体が証拠。32字のまま",
    ("seoritsuhime", "CLM-000008", "SRC-000003"): "対応表v3の引用確定案（22字）を採用。正本の24字からアンカー隣接の空白2字を除去した形",
    ("seoritsuhime", "CLM-000007", "SRC-000003"): "対応表v3の扱い（CLM-000008と同一箇所・同一引用22字）を採用。正本の24字から空白を除去した形",
    ("seoritsuhime", "CLM-000007", "SRC-000001"): "名の出現文節のみ。17字のまま（対応表v3で再カウント済み）",
    ("seoritsuhime", "CLM-000010", "SRC-000004"): "同一視を示す語句「一名瀨織津比咩神」8字のみ。これ以外の引用はしていない",
    ("seoritsuhime", "CLM-000009", "SRC-000004"): "同一視を示す語句「一名瀨織津比咩神」8字のみ。これ以外の引用はしていない",
    ("seoritsuhime", "CLM-000011", "SRC-000003"): "対応表v3の扱いを採用し、正本の116字複合引用を使わず、土台の記述 Claim（CLM-000002）と同一の24字引用とした。本 Claim の文面は解釈部分のみで、直接の本文証拠は土台 Claim の引用で足りるため（採否と理由はパッケージ説明文書にも記録）",
    ("seoritsuhime", "CLM-000012", "SRC-000003"): "対応表v3の複合引用47字案（4柱の名を「…」でつないだ再抜粋）を採用。正本の116字複合テキストから差し替え、省略した3箇所の原文は根拠の注記に全て記載した",
    ("haraedo", "CLM-000001", "SRC-000001"): "対応表v3の引用確定案（13字）を採用。正本の14字からアンカー隣接の空白を除去した形",
    ("haraedo", "CLM-000002", "SRC-000001"): "名の出現文節のみ。16字のまま（対応表v3と一致）",
    ("haraedo", "CLM-000003", "SRC-000001"): "名の出現文節のみ。21字のまま（対応表v3と一致）",
    ("haraedo", "CLM-000004", "SRC-000001"): "対応表v3の引用確定案（18字）を採用。正本の60字（直前の連鎖句を含む）から、神名と動作の文節に絞り、空白も除去した形",
    ("haraedo", "CLM-000005", "SRC-000001"): "対応表v3の引用確定案（26字）を採用。正本の46字（直前の連鎖句を含む）から、神名と動作の文節に絞った",
    ("haraedo", "CLM-000006", "SRC-000001"): "対応表v3の引用確定案（22字）を採用。正本の45字（直前の連鎖句を含む）から、神名と動作の文節に絞り、空白も除去した形",
    ("haraedo", "CLM-000007", "SRC-000001"): "対応表v3の複合引用47字案を採用。正本の116字複合テキストから差し替え、省略の内訳は根拠の注記に記載した",
    ("haraedo", "CLM-000009", "SRC-000001"): "対応表v3の複合引用47字案を採用。正本の116字複合テキストから差し替え、省略の内訳は根拠の注記に記載した",
    ("amanoiwato", "CLM-000001", "SRC-000001"): "隠れる行為と場所の表記を含む最小の文節のみを採った。発端の暴行場面は Claim の主張に不要なため削り、119字から28字にした（v1パッケージの判断を踏襲）",
    ("amanoiwato", "CLM-000002", "SRC-000001"): "舞の装束・槽を伏せて踏みとどろこす動作・神懸り・八百万の神の笑いの4要素が Claim の主張要素に対応する。中略記号で接続した抜粋であり、70字が最小と判断した（v1パッケージの判断を踏襲）",
    ("amanoiwato", "CLM-000003", "SRC-000001"): "手力男神が手を取って引き出す行為の文節のみ。30字のまま",
    ("amanoiwato", "CLM-000004", "SRC-000002"): "本文の「天石窟に入りまして磐戶を門着しつ」のみを採り、一書の異伝は Claim の範囲外のため含めない。131字から18字にした（v1パッケージの判断を踏襲）",
    ("amanoiwato", "CLM-000005", "SRC-000001"): "表記対比のための語句のみ。16字のまま",
    ("amanoiwato", "CLM-000005", "SRC-000002"): "表記対比のための語句のみ。22字のまま",
    ("amanoiwato", "CLM-000006", "SRC-000001"): "猿女の君の祖とする語句のみ。15字のまま",
}

QUOTATION_LIMIT = 80

# Public source notes for the composite re-excerpts (mapping v3 B4:
# the omissions must be recorded in the note).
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


def ns(theme, raw_id):
    return f"{theme}:{raw_id}"


def work_of(title):
    for key in EDITION_BY_WORK:
        if title.startswith(key):
            return key
    return None


def clean_location(loc):
    if not loc:
        return loc
    loc = re.sub(r"（コーパス[^）]*）", "", loc)
    return loc.strip()


def convert_source_entry(entry, titles):
    work = work_of(titles.get(entry["source_id"], ""))
    out = {
        "source_id": entry["source_id"],
        "evidence_type": entry.get("evidence_type"),
        "text_quality": entry.get("text_quality"),
        "edition": EDITION_BY_WORK.get(work),
        "location": clean_location(entry.get("location")),
        "original_notation": entry.get("original_notation"),
        "original_text": entry.get("original_text"),
        "transcription": entry.get("transcription"),
        "translation_modern": entry.get("translation_modern"),
        "source_note": entry.get("source_note"),
    }
    return {k: v for k, v in out.items() if v is not None}


def main():
    report = ["# 公開用データ再生成レポート v2候補（2026-12-05）", "",
              "正本：snapshot v18（phase0-snapshot-v18-2026-12-05、ソラ最終検収PASS済み）。"
              "本パッケージは候補であり、最終公開可否は後の公開承認段階で判断する。", ""]
    all_ok = True
    quotation_review = []
    trim_log = []
    for theme, pub_ids in PUBLISHABLE.items():
        data = json.load(open(os.path.join(SNAPSHOT, f"{theme}-prototype.json")))
        titles = {s["id"]: s["title"] for s in data["sources"]}
        kept_claims = [c for c in data["claims"] if c["id"] in pub_ids]
        kept_ids = {c["id"] for c in kept_claims}
        dropped_claim_ids = [c["id"] for c in data["claims"] if c["id"] not in pub_ids]

        out_claims = []
        for c in kept_claims:
            hist = []
            for i, h in enumerate(c["evaluation"]["history"]):
                key = (theme, c["id"], i)
                if key not in HISTORY_SUMMARIES:
                    print(f"MISSING history summary: {key}")
                    sys.exit(1)
                hist.append({
                    "date": h["date"],
                    "trigger": h["trigger"],
                    "basis_grade": h.get("basis_grade"),
                    "conclusion_grade": h.get("conclusion_grade"),
                    "summary": HISTORY_SUMMARIES[key],
                })
            absence = None
            if c.get("absence_record"):
                ar = c["absence_record"]
                absence = {
                    "method": METHOD_PUBLIC.get(ar.get("method"), ar.get("method")),
                    "search_terms": ar.get("search_terms"),
                    "checked_at": ar.get("checked_at"),
                    "checked_sources": [
                        {
                            "source_id": ns(theme, cs["source_id"]),
                            "edition": EDITION_BY_WORK.get(work_of(titles.get(cs["source_id"], ""))),
                            "range": cs.get("range"),
                            "evidence_type": cs.get("evidence_type"),
                            "text_quality": cs.get("text_quality"),
                        }
                        for cs in ar.get("checked_sources", [])
                    ],
                    "result": ar.get("result"),
                    "search_terms_note": ar.get("search_terms_note"),
                }
                absence = {k: v for k, v in absence.items() if v is not None}
            src_entries = []
            for s in c.get("sources") or []:
                if (theme, c["id"], s["source_id"]) in DROPPED_SOURCE_ENTRIES:
                    continue
                entry = convert_source_entry(s, titles)
                entry["source_id"] = ns(theme, s["source_id"])
                key = (theme, c["id"], s["source_id"])
                if key in COMPOSITE_NOTE_KEYS:
                    base_note = entry.get("source_note")
                    entry["source_note"] = ((base_note + " ") if base_note else "") + COMPOSITE_NOTE
                if key in EXTRA_SOURCE_NOTES:
                    base_note = entry.get("source_note")
                    entry["source_note"] = ((base_note + " ") if base_note else "") + EXTRA_SOURCE_NOTES[key]
                src_entries.append(entry)
            out_claims.append({
                "id": ns(theme, c["id"]),
                "type": c["type"],
                "statement": c["statement"],
                "scope": c.get("scope"),
                "evidence_types": c.get("evidence_types"),
                "subject_entity_ids": [ns(theme, e) for e in c.get("subject_entity_ids", [])],
                "basis_claim_ids": [ns(theme, b) for b in c.get("basis_claim_ids", []) if b in kept_ids],
                "evaluation": {
                    "basis_grade": c["evaluation"].get("basis_grade"),
                    "conclusion_grade": c["evaluation"].get("conclusion_grade"),
                    "history": hist,
                },
                "sources": src_entries,
                "absence_record": absence,
            })

        # --- quotations ---
        for oc in out_claims:
            raw_cid = oc["id"].split(":")[1]
            for s in oc["sources"]:
                ot = s.get("original_text")
                if not ot:
                    continue
                raw_sid = s["source_id"].split(":")[1]
                key = (theme, raw_cid, raw_sid)
                before = len(ot)
                if key in QUOTATION_TRIMS:
                    s["original_text"] = QUOTATION_TRIMS[key]
                    ot = s["original_text"]
                if key not in QUOTATION_REASONS:
                    print(f"MISSING quotation reason: {key}")
                    sys.exit(1)
                if len(ot) > QUOTATION_LIMIT:
                    print(f"QUOTATION TOO LONG: {key} {len(ot)} chars")
                    sys.exit(1)
                trim_log.append((theme, raw_cid, raw_sid, before, len(ot)))
                work = work_of(titles.get(raw_sid, ""))
                layer = {
                    "古事記": "青空文庫『校註 古事記』（角川文庫、武田祐吉注釈校訂、親本：眞福寺本）のテキスト",
                    "日本書紀": "雲居の文庫がCC0で配布するOCRテキスト（底本：岩波文庫『訓読日本書紀』黒板勝美編）",
                    "倭姫命世記": "『国史大系』第7巻（吉川弘文館）の本文",
                    "大祓詞": "デジタル延喜式（国立歴史民俗博物館 khirin）『延喜式』巻八「祝詞」六月晦大祓の校訂本文（CC BY 4.0）",
                }.get(work or "", work or "")
                quotation_review.append({
                    "theme": theme, "claim_id": oc["id"], "source_id": s["source_id"],
                    "quoted_text": ot,
                    "original_length": before, "public_length": len(ot),
                    "trimmed": len(ot) != before,
                    "necessity": QUOTATION_REASONS[key],
                    "role": "従（引用はClaimの説明文に従属し、本文の主部ではない）",
                    "text_layer": layer,
                    "attribution": s.get("edition"),
                    "human_review": ("クマが引用単位で人手確認（2026-12-05）："
                                     + QUOTATION_JUDGMENTS.get(key, "必要最小限と判断")),
                })

        # --- entities: subjects of kept claims ---
        subject_ids = set()
        for c in kept_claims:
            subject_ids.update(c.get("subject_entity_ids", []))
        out_entities, dropped_entities, trimmed_summaries = [], [], []
        display_notes_replaced, notes_kept_deviation = [], []
        for e in data["entities"]:
            if e["id"] not in subject_ids:
                dropped_entities.append(e["id"])
                continue
            summary = e.get("summary")
            basis = e.get("summary_basis_claim_ids") or []
            if summary and not (basis and all(b in kept_ids for b in basis)):
                trimmed_summaries.append(e["id"])
                summary = None
            name_basis = [b for b in (e.get("name_basis_claim_ids") or []) if b in kept_ids]
            disp_basis = [b for b in (e.get("display_name_basis_claim_ids") or []) if b in kept_ids]
            kind = e.get("kind")
            name_note = e.get("name_note")
            if not name_basis:
                if kind == "deity":
                    kind = None
                # v2 deviation from the v1 rule: when the entity is
                # supported by kept claims (summary basis public), its
                # name_note is kept even if it mentions the Oharae,
                # because the v1 omission premise (basis not public)
                # no longer holds. Recorded in the package document.
                if name_note and any(w in name_note for w in ("延喜式", "TEI", "大祓詞")):
                    if summary and basis and all(b in kept_ids for b in basis):
                        notes_kept_deviation.append(e["id"])
                    else:
                        trimmed_summaries.append(e["id"] + " (name_note omitted)")
                        name_note = None
            display_note = e.get("display_name_note")
            if not disp_basis and display_note:
                display_notes_replaced.append(e["id"])
                display_note = "本ページ内の表示上の名称です。"
            ent = {
                "id": ns(theme, e["id"]),
                "kind": kind,
                "name": e.get("name"),
                "display_name": e.get("display_name"),
                "name_variants": e.get("name_variants"),
                "name_basis_claim_ids": [ns(theme, b) for b in name_basis],
                "name_note": name_note,
                "display_name_basis_claim_ids": [ns(theme, b) for b in disp_basis],
                "display_name_note": display_note,
                "summary": summary,
                "summary_basis_claim_ids": [ns(theme, b) for b in basis if b in kept_ids] if summary else [],
            }
            if not name_basis and not ent["name_note"]:
                ent["name_note"] = ("本ページの調査対象を示す表示名です。記紀本文に登場することや、"
                                    "特定の神格・神名との同一性を示すものではありません。")
            out_entities.append({k: v for k, v in ent.items() if v is not None})
        kept_ent_ids = {e["id"].split(":")[1] for e in out_entities}
        for oc in out_claims:
            oc["subject_entity_ids"] = [x for x in oc["subject_entity_ids"]
                                        if x.split(":")[1] in kept_ent_ids]

        # --- relations ---
        out_rels, dropped_rels = [], []
        for r in data.get("relations") or []:
            basis = r.get("basis_claim_ids") or []
            if (basis and all(b in kept_ids for b in basis)
                    and r["from_entity_id"] in kept_ent_ids
                    and r["to_entity_id"] in kept_ent_ids):
                out_rels.append({
                    "id": ns(theme, r["id"]),
                    "kind": r.get("kind"),
                    "from_entity_id": ns(theme, r["from_entity_id"]),
                    "to_entity_id": ns(theme, r["to_entity_id"]),
                    "basis_type": r.get("basis_type"),
                    "basis_claim_ids": [ns(theme, b) for b in basis],
                    "note": r.get("note"),
                    "editorial_reason": r.get("editorial_reason"),
                })
            else:
                dropped_rels.append(r["id"])
        out_rels = [{k: v for k, v in r.items() if v is not None} for r in out_rels]

        # --- sources: referenced by kept claims (minus dropped entries) ---
        ref_src = set()
        for c in kept_claims:
            for s in c.get("sources") or []:
                if (theme, c["id"], s["source_id"]) in DROPPED_SOURCE_ENTRIES:
                    continue
                ref_src.add(s["source_id"])
            if c.get("absence_record"):
                for cs in c["absence_record"].get("checked_sources", []):
                    ref_src.add(cs["source_id"])
        out_sources, dropped_sources = [], []
        for s in data["sources"]:
            if s["id"] not in ref_src:
                dropped_sources.append(s["id"])
                continue
            work = work_of(s["title"])
            rec = {
                "id": ns(theme, s["id"]),
                "title": s["title"],
                "kind": s.get("kind"),
                "established": s.get("established"),
                "edition": EDITION_BY_WORK.get(work),
                "text_quality_default": s.get("text_quality_default"),
                "quality_note": ("OCR由来テキストのため品質B。重要な引用は校訂本との照合を前提とする。"
                                 if s["title"].startswith("日本書紀") else None),
            }
            if work == "大祓詞":
                rec["attribution"] = ATTRIBUTION_OHARAE
            out_sources.append({k: v for k, v in rec.items() if v is not None})

        public = apply_subs({
            "theme": theme,
            "derived_from": "phase0-snapshot-v18-2026-12-05",
            "entities": out_entities,
            "sources": out_sources,
            "claims": out_claims,
            "relations": out_rels,
        })
        path = os.path.join(HERE, f"{theme}.public.json")
        json.dump(public, open(path, "w"), ensure_ascii=False, indent=1)

        # --- self validation ---
        blob = json.dumps(public, ensure_ascii=False)
        problems = []
        for bad in FORBIDDEN:
            if bad in blob:
                problems.append(f"forbidden string present: {bad}")
        orig = {c["id"]: c for c in data["claims"]}
        for oc in out_claims:
            raw = orig[oc["id"].split(":")[1]]
            if oc["statement"] != raw["statement"]:
                problems.append(f"statement changed: {oc['id']}")
            if oc["evaluation"]["basis_grade"] != raw["evaluation"].get("basis_grade"):
                problems.append(f"basis_grade changed: {oc['id']}")
            if oc["evaluation"]["conclusion_grade"] != raw["evaluation"].get("conclusion_grade"):
                problems.append(f"conclusion_grade changed: {oc['id']}")
            if len(oc["evaluation"]["history"]) != len(raw["evaluation"]["history"]):
                problems.append(f"history count changed: {oc['id']}")
        valid_refs = {e["id"] for e in out_entities} | {s["id"] for s in out_sources} | {c["id"] for c in out_claims}
        for oc in out_claims:
            for ref in oc["subject_entity_ids"] + oc["basis_claim_ids"]:
                if ref not in valid_refs:
                    problems.append(f"dangling ref {ref} in {oc['id']}")
            for s in oc["sources"]:
                if s["source_id"] not in valid_refs:
                    problems.append(f"dangling source ref {s['source_id']} in {oc['id']}")
            if oc["absence_record"]:
                for cs in oc["absence_record"]["checked_sources"]:
                    if cs["source_id"] not in valid_refs:
                        problems.append(f"dangling checked_source {cs['source_id']} in {oc['id']}")
        if problems:
            all_ok = False
        report += [
            f"## {theme}",
            f"- claims: kept {len(out_claims)} / total {len(data['claims'])}"
            + (f", excluded {dropped_claim_ids}" if dropped_claim_ids else ""),
            f"- entities: kept {len(out_entities)}, dropped {dropped_entities}, summaries trimmed {trimmed_summaries}, display notes replaced (no public basis) {display_notes_replaced}, name notes kept by v2 deviation {notes_kept_deviation}",
            f"- sources: kept {len(out_sources)}, dropped {dropped_sources}",
            f"- relations: kept {len(out_rels)}, dropped {dropped_rels}",
            f"- validation: {'PASS' if not problems else 'FAIL: ' + '; '.join(problems)}",
            "",
        ]
        print(theme, "done, problems:", problems)

    report += ["## 引用トリム（変更前→変更後）", ""]
    for theme, cid, sid, before, after in trim_log:
        if before != after:
            report.append(f"- {theme}:{cid} / {sid}: {before}字 → {after}字")
    report.append("")
    open(os.path.join(HERE, "generation-report.md"), "w").write("\n".join(report))
    aggregates = {}
    for e in quotation_review:
        aggregates[e["text_layer"]] = aggregates.get(e["text_layer"], 0) + e["public_length"]
    json.dump({"quotation_limit_chars": QUOTATION_LIMIT,
               "derived_from": "phase0-snapshot-v18-2026-12-05",
               "total_public_chars": sum(e["public_length"] for e in quotation_review),
               "per_source_text_totals": aggregates,
               "entries": quotation_review},
              open(os.path.join(HERE, "quotation-review.json"), "w"),
              ensure_ascii=False, indent=1)
    print("ALL OK" if all_ok else "PROBLEMS FOUND")


if __name__ == "__main__":
    main()
