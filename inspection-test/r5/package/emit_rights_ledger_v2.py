#!/usr/bin/env python3
"""Emit rights-ledger.json for the v2 candidate package.

Hand-maintained ledger (per-source, per-layer rights status), reconciled
against public-data-field-policy-v0.3-supplement and the 2026-12-04
finding that the Rekihaku Engishiki TEI is CC BY 4.0. Internal /
inspection-only; the ledger itself is not published.
Edit the LEDGER literal, re-run, and diff.
"""
import json
import os

LEDGER = json.loads(r'''{
 "derived_from": "phase0-snapshot-v18-2026-12-05 + public-data-field-policy-v0.3-supplement（歴博『延喜式』TEI = CC BY 4.0 を2026-12-04確認）",
 "sources": [
  {
   "source_ref": "seoritsuhime:SRC-000001 / haraedo:SRC-000002 / amanoiwato:SRC-000001",
   "work": "古事記",
   "layers": [
    {
     "layer": "original_work",
     "rights_status": "public_domain",
     "full_text_reproduction": "allowed",
     "bibliographic_citation": "allowed",
     "independent_summary": "allowed",
     "note": "712年成立"
    },
    {
     "layer": "base_edition",
     "rights_status": "public_domain",
     "full_text_reproduction": "short_quotations_only",
     "bibliographic_citation": "allowed",
     "independent_summary": "allowed",
     "note": "『校註 古事記』角川文庫（1956年初版、入力1965年20版・校正1975年42版、親本：眞福寺本）。校訂者・武田祐吉は1958年没、死後50年で2008年末に保護期間満了、70年延長の対象外（文化庁Q&A問3・問4）。組版そのものの複製はしない。許諾範囲は短い引用までで、版全体の転載可を意味しない"
    },
    {
     "layer": "edition_typesetting",
     "rights_status": "not_evaluated",
     "full_text_reproduction": "not_claimed",
     "bibliographic_citation": "allowed",
     "independent_summary": "allowed",
     "note": "出版社の版面・組版・索引等の編集要素については権利評価をしておらず、全体の複製可否は主張しない。本文引用は Claim 単位で判断する"
    },
    {
     "layer": "collation_notes",
     "rights_status": "public_domain",
     "full_text_reproduction": "allowed_with_attribution",
     "bibliographic_citation": "allowed",
     "independent_summary": "allowed",
     "note": "武田祐吉の注釈校訂。引用時は校訂本文である旨と原文／書き下しの別を区別"
    },
    {
     "layer": "modern_translation",
     "rights_status": "public_domain",
     "full_text_reproduction": "allowed_with_attribution",
     "bibliographic_citation": "allowed",
     "independent_summary": "allowed",
     "note": "武田祐吉訳。採用時は訳者・底本を明記"
    },
    {
     "layer": "images",
     "rights_status": "not_used",
     "full_text_reproduction": "not_applicable",
     "bibliographic_citation": "allowed",
     "independent_summary": "allowed",
     "note": "未使用"
    }
   ]
  },
  {
   "source_ref": "seoritsuhime:SRC-000002 / haraedo:SRC-000003 / amanoiwato:SRC-000002",
   "work": "日本書紀",
   "layers": [
    {
     "layer": "original_work",
     "rights_status": "public_domain",
     "full_text_reproduction": "allowed",
     "bibliographic_citation": "allowed",
     "independent_summary": "allowed",
     "note": "720年成立"
    },
    {
     "layer": "base_edition",
     "rights_status": "public_domain",
     "full_text_reproduction": "allowed_with_attribution",
     "bibliographic_citation": "allowed",
     "independent_summary": "allowed",
     "note": "『訓読日本書紀』岩波文庫（黒板勝美編、1941-44）。編者は1946年没、保護期間満了"
    },
    {
     "layer": "kundoku_text",
     "rights_status": "public_domain",
     "full_text_reproduction": "allowed_with_attribution",
     "bibliographic_citation": "allowed",
     "independent_summary": "allowed",
     "note": "OCR由来（品質B）の制約を併記。重要引用は校訂本と照合"
    },
    {
     "layer": "distributed_text",
     "rights_status": "cc0_distributor_declaration",
     "full_text_reproduction": "allowed",
     "bibliographic_citation": "allowed",
     "independent_summary": "allowed",
     "note": "雲居の文庫がCC0で配布。CC0は配布テキストに対する配布者の表示であり、元資料の権利は底本層で別途確認済み"
    },
    {
     "layer": "images",
     "rights_status": "not_used",
     "full_text_reproduction": "not_applicable",
     "bibliographic_citation": "allowed",
     "independent_summary": "allowed",
     "note": "未使用"
    }
   ]
  },
  {
   "source_ref": "seoritsuhime:SRC-000003 / haraedo:SRC-000001",
   "work": "大祓詞（延喜式巻八所収）",
   "layers": [
    {
     "layer": "original_work",
     "rights_status": "public_domain",
     "full_text_reproduction": "allowed",
     "bibliographic_citation": "allowed",
     "independent_summary": "allowed",
     "note": "延喜式927年完成"
    },
    {
     "layer": "collated_text",
     "rights_status": "cc_by_4.0",
     "full_text_reproduction": "allowed_with_attribution",
     "bibliographic_citation": "allowed",
     "independent_summary": "allowed",
     "note": "国立歴史民俗博物館『延喜式』TEI化プロジェクトの校訂テキスト。TEIヘッダーのlicence宣言によりCC BY 4.0と確認（engishiki_v8/v9/v10、2026-12-04確認）。公開データでは出典表示文「出典：デジタル延喜式（国立歴史民俗博物館 khirin）『延喜式』巻八「祝詞」六月晦大祓、校訂本文。CC BY 4.0（https://creativecommons.org/licenses/by/4.0/）」を出典レコードのeditionおよびattributionに実装した"
    },
    {
     "layer": "modern_translation",
     "rights_status": "not_used",
     "full_text_reproduction": "not_applicable",
     "bibliographic_citation": "allowed",
     "independent_summary": "allowed",
     "note": "未使用"
    },
    {
     "layer": "images",
     "rights_status": "not_used",
     "full_text_reproduction": "not_applicable",
     "bibliographic_citation": "allowed",
     "independent_summary": "allowed",
     "note": "未使用"
    }
   ]
  },
  {
   "source_ref": "seoritsuhime:SRC-000004",
   "work": "倭姫命世記（国史大系第7巻所収）",
   "layers": [
    {
     "layer": "original_work",
     "rights_status": "public_domain",
     "full_text_reproduction": "allowed",
     "bibliographic_citation": "allowed",
     "independent_summary": "allowed",
     "note": "中世成立"
    },
    {
     "layer": "base_edition",
     "rights_status": "publisher_edition",
     "full_text_reproduction": "short_quotation_with_attribution",
     "bibliographic_citation": "allowed",
     "independent_summary": "allowed",
     "note": "『国史大系』第7巻（吉川弘文館）pp.498-499"
    },
    {
     "layer": "images",
     "rights_status": "unconfirmed",
     "full_text_reproduction": "excluded_until_confirmed",
     "bibliographic_citation": "allowed",
     "independent_summary": "allowed",
     "note": "NDLデジタルコレクションのページ画像。利用条件を確認するまで公開しない"
    }
   ]
  },
  {
   "source_ref": "amanoiwato:SRC-000003",
   "work": "谷川清隆・相馬充「『天の磐戸』日食候補について」国立天文台報 第13巻（2010）",
   "layers": [
    {
     "layer": "paper_text",
     "rights_status": "protected",
     "full_text_reproduction": "prohibited",
     "bibliographic_citation": "allowed",
     "independent_summary": "allowed",
     "note": "本文・図表は転載しない"
    },
    {
     "layer": "abstract",
     "rights_status": "protected",
     "full_text_reproduction": "prohibited",
     "bibliographic_citation": "allowed",
     "independent_summary": "allowed",
     "note": "内容は自前の言葉で要約"
    }
   ]
  },
  {
   "source_ref": "amanoiwato:SRC-000004",
   "work": "日本大百科全書（ニッポニカ）「神楽」項",
   "layers": [
    {
     "layer": "entry_text",
     "rights_status": "protected",
     "full_text_reproduction": "prohibited",
     "bibliographic_citation": "allowed",
     "independent_summary": "allowed",
     "note": "小学館・執筆：渡辺伸夫。転載しない"
    }
   ]
  },
  {
   "source_ref": "seoritsuhime:SRC-000005 / haraedo:SRC-000004",
   "work": "六月晦大祓（Wikisource日本語版転写）",
   "layers": [
    {
     "layer": "transcription",
     "rights_status": "unconfirmed",
     "full_text_reproduction": "excluded_from_public_basis",
     "bibliographic_citation": "allowed",
     "independent_summary": "allowed",
     "note": "底本の明記なし。URL・ページ名・取得日が未記録で再現性に欠けるため、未再現転写として扱い、公開根拠にはしない（v17/v18検収で確定）。v2候補パッケージでは公開データの出典一覧・Claimの根拠から除外した。瀬織津姫CLM-000007のstatementが比較対象名の識別のために言及するのみ"
    }
   ]
  }
 ],
 "publication_scope": "internal_inspection_only: この台帳自体は一般公開しない（検収・内部管理専用）。公開サイトには載せない。",
 "maintenance": {
  "mode": "hand_maintained_constant: emit_rights_ledger.py の LEDGER 定数を手作業で保持し JSON 化する方式（方針文書からの自動生成ではない）",
  "reconciler": "クマ（生成時に方針文書と照合）、ソラ（検収時に独立確認）",
  "procedure": "方針（public-data-field-policy）が改訂されたら、改訂内容を台帳へ反映し、emit_rights_ledger.py を再実行して差分を確認する。照合は公開データ生成のたびに行う"
 },
 "package": "public-data-v2-candidate（候補パッケージ。最終公開可否は公開承認段階で判断）"
}''')

if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "rights-ledger.json")
    json.dump(LEDGER, open(out, "w"), ensure_ascii=False, indent=1)
    print("wrote", out, len(LEDGER["sources"]), "works")
