# 再現手順（公開用データ再生成パッケージ v2候補 r5）

このパッケージは、正本 snapshot v18 から公開用データを再生成した候補一式です。以下の手順で、生成から検証までを再現できます。

**r5について**：本ディレクトリは、ソラのr4再検収（2026-12-05、追加確認2点）への対応として、r4に「CLM-000007の二次資料（講談社『デジタル版 日本人名大辞典+Plus』／國學院大學 神名データベース）の出典登録と紐付け」「CLM-000006への続き引用の追加による scope (c) の引用射程の確保」を反映し、検証器を拡張した修正版です。修正は生成器＋r1〜r4パッチの出力に対して `apply_r5_fixes.py` を適用する形で実装し、検証器は全652項目になっています。詳細は `generation-report.md` の「r5修正」節を参照してください。

**r4について**：本ディレクトリは、ソラのr3再検収（2026-12-05、追加確認2点）への対応として、r3に「CLM-000007の本文記述と解釈の分離（『水の女神』表現の見直し）」「CLM-000007 statementの提示水準の見直し（仮説の存在と資料による裏付けの分離）」を反映し、検証器を拡張した修正版です。修正は生成器＋r1・r2・r3パッチの出力に対して `apply_r4_fixes.py` を適用する形で実装し、検証器は全637項目になっています。詳細は `generation-report.md` の「r4修正」節を参照してください。

**r3について**：本ディレクトリは、ソラのr2再検収（2026-12-05、追加確認3点）への対応として、r2に「『音の近さ』の解消と一貫化」「速開都咩2実体の name_variants からの『ハヤアキツヒメ』除去」「CLM-000007の残る根拠の具体化」を反映し、検証器を拡張した修正版です。修正は生成器＋r1・r2パッチの出力に対して `apply_r3_fixes.py` を適用する形で実装し、検証器は全629項目になっています。詳細は `generation-report.md` の「r3修正」節を参照してください。

**r2について**：本ディレクトリは、ソラのr1再検収（2026-12-05、追加指摘4点）への対応として、r1に「倭姫命世記の版表記の訂正」「CLM-000007 scopeの限定」を反映し、検証器を拡張した修正版です。修正は生成器＋r1パッチの出力に対して `apply_r2_fixes.py` を適用する形で実装し、検証器は全614項目になっています。詳細は `generation-report.md` の「r2修正」節を参照してください。

**r1について**：r1は、ソラの独立検収（2026-12-05、要修正・保留）で必須修正とされた「未確認Wikisource転写由来の表記の除去」と「出典への原典URL付与」を、v2候補（無印）に反映した修正版です。修正は生成器の出力に対して `apply_r1_fixes.py` を適用する形で実装しました。詳細は `generation-report.md` の「r1修正」節を参照してください。

## 正本の場所

- 正本：`~/workspace/goals/japanese-mythology-and-ancient-history-database-website/hidden_files/snapshots/phase0-snapshot-v18-2026-12-05/`
  - `seoritsuhime-prototype.json`（SHA-256: 9971d43ed065541abfd458173f592d5001292c87dee44cc47f62afc5dd917503）
  - `haraedo-prototype.json`（SHA-256: 4eaad76ec7a5508a112ea10dcb76ec7909871105e0950da4a7acfbb64b92426a）
  - `amanoiwato-prototype.json`（SHA-256: 44dc25dc76a6748c88d5f64767963e6a9185fa9e1323de56ef59845e6cd0b411）
  - ハッシュは同フォルダの `MANIFEST.json` に記録され、検証器が生成物との照合前に正本の完全性を確認します。
- 作業ディレクトリ：`~/workspace/goals/japanese-mythology-and-ancient-history-database-website/files/public-data-v2-candidate-r5/`（本書のある場所）

## 生成コマンド

作業ディレクトリで実行します（Python 3、追加ライブラリ不要）。

```bash
cd ~/workspace/goals/japanese-mythology-and-ancient-history-database-website/files/public-data-v2-candidate-r5
python3 generate_public_data_v2.py
python3 emit_rights_ledger_v2.py
python3 apply_r1_fixes.py
python3 apply_r2_fixes.py
python3 apply_r3_fixes.py
python3 apply_r4_fixes.py
python3 apply_r5_fixes.py
python3 emit_diff_csv.py
```

- `generate_public_data_v2.py`：正本v18を読み、公開範囲28件で `*.public.json` 3件と `generation-report.md`、`quotation-review.json` を出力します。履歴サマリが欠けた Claim がある場合は、生成を停止する安全弁があります（サマリはスクリプト内に全74件分を内蔵）。
- `emit_rights_ledger_v2.py`：`rights-ledger.json`（権利台帳v2）を出力します。
- `apply_r1_fixes.py`（r1で追加）：生成器の出力に検収必須修正（未確認転写由来表記の除去・出典URL付与）を適用します。対象文字列が見つからなければ異常終了する安全弁付きです。生成器を再実行した場合は、必ず本スクリプトを続けて実行してください。
- `apply_r2_fixes.py`（r2で追加）：r1パッチ適用後の出力に、版表記の訂正（倭姫命世記＝経済雑誌社版）とCLM-000007 scopeの限定を適用します。同様に安全弁付きです。必ず `apply_r1_fixes.py` の後に実行してください。
- `apply_r3_fixes.py`（r3で追加）：r2パッチ適用後の出力に、「音の近さ」の解消（CLM-000007／CLM-000005／祓戸CLM-000008のscope）、速開都咩2実体の variants 除去と name_note 追記、祓戸CLM-000008の search_terms_note 追記を適用します。同様に安全弁付きです。必ず `apply_r2_fixes.py` の後に実行してください。
- `apply_r4_fixes.py`（r4で追加）：r3パッチ適用後の出力に、CLM-000007の scope の本文記述と解釈の分離と、statement の提示水準の見直しを適用します。同様に安全弁付きです。必ず `apply_r3_fixes.py` の後に実行してください。
- `apply_r5_fixes.py`（r5で追加）：r4パッチ適用後の出力に、二次資料2件（SRC-000006・SRC-000007）の出典登録とCLM-000007への紐付け、CLM-000006への続き引用の追加を適用し、あわせて `quotation-review.json` に当該引用のエントリ追加と総字数の更新を行います。同様に安全弁付きです。必ず `apply_r4_fixes.py` の後に実行してください。
- `emit_diff_csv.py`（r2で追加）：`diff-vs-v18.csv`（r2スキーマ）を正本と公開JSONから再生成します。

## 検証コマンド

```bash
python3 verify_public_package_v2.py
```

- 終了コード0かつ最終行が `== result: ALL PASS ==` であれば合格です。実行ログの保存版が `verification-result.txt` です。
- 検証内容：A 正本ハッシュ照合／B statement・評価値・履歴件数の正本一致（文面例外2件は期待文面との一致を確認。CLM-000007の期待文面はr4で更新）と公開範囲28件・除外2件の確認／C ID一意性・参照解決・禁止文字列・除外ID混入なし／D 引用80字以内と引用レビューの1:1対応／E 大祓詞の帰属表示（CC BY 4.0）の全件確認／F 瀬織津姫CLM-000007からのWikisource出典除外／G 権利台帳と正本の出典ID一致／H（r1追加）未確認転写由来文字列（「Wikisource」「未再現転写」「速開都比咩」）の残存ゼロ確認と、出典レコードの原典URL（url）の付与・未付与の確認／I（r2追加）履歴の全項目照合と履歴対応一覧との突合／J（r2追加）Entity・Source・Claimレコードの差分許可リスト方式の照合／K（r2追加）差分CSVの再計算照合／L（r3追加）読みを前提とする表現の残存ゼロ・variants除去と保持・scopeの根拠列挙・search_termsの保持と注記の確認／M（r4追加）「水の女神」「水門の女神」の分類表現の残存ゼロ・scopeの解釈明示・statementの分離表現の確認／N（r5追加）二次資料2件の登録内容・紐付けの照合、両URLの実取得による到達性と記述内容の確認、青木紀元への言及の不在、追加引用の射程確認。全652項目（NのURL到達性チェックはネットワーク依存）。

## 出力ファイル対応

| ファイル | 生成元・内容 |
|---|---|
| seoritsuhime.public.json | 生成器。正本 seoritsuhime-prototype.json から生成（claims 12件） |
| haraedo.public.json | 生成器。正本 haraedo-prototype.json から生成（claims 9件） |
| amanoiwato.public.json | 生成器。正本 amanoiwato-prototype.json から生成（claims 7件、CLM-000008・000009は除外） |
| generation-report.md | 生成器。保持・除外と引用トリムの一覧 |
| quotation-review.json | 生成器＋r5パッチ。引用27件の必要性・判断・字数・帰属 |
| rights-ledger.json | emit_rights_ledger_v2.py。出典ごとの権利状態（延喜式TEI = CC BY 4.0） |
| verification-result.txt | 検証器の実行ログ（保存版） |
| claims-included-excluded.csv / .md | 公開対象28件と除外2件の一覧（機械生成） |
| diff-vs-v18.csv | 全28件の正本v18との機械比較（statement・scope・評価値・引用・source参照・帰属・公開範囲・備考）。emit_diff_csv.py で生成 |
| history-mapping.csv | 評価履歴74件の正本エントリと公開側サマリ文の対応一覧 |
| PACKAGE.md | パッケージ説明文書（範囲・生成ルール・判断記録） |
| MANIFEST.json | パッケージ内ファイルのSHA-256一覧（MANIFEST自身を除く） |
| apply_r1_fixes.py | r1修正の適用スクリプト（生成器の出力に対する明示的なパッチ） |
| apply_r2_fixes.py | r2修正の適用スクリプト（r1パッチ適用後の出力に対する明示的なパッチ） |
| apply_r3_fixes.py | r3修正の適用スクリプト（r2パッチ適用後の出力に対する明示的なパッチ） |
| apply_r4_fixes.py | r4修正の適用スクリプト（r3パッチ適用後の出力に対する明示的なパッチ） |
| apply_r5_fixes.py | r5修正の適用スクリプト（r4パッチ適用後の出力に対する明示的なパッチ。引用レビューも更新） |
| emit_diff_csv.py | 差分CSVの生成器 |
| sora-resubmission-draft.md | r5再提出の検収カード文（控え） |

## 注意

- 本パッケージは候補です。生成・検証は既存の公開データ（`files/public-data/`）・サイト表示ファイル・正本には一切書き込みません。
- 最終公開可否は、ソラ検収の後に総監督が公開承認段階で判断します。
