---
name: publish-unique-tool
description: アプリごとの開発リポジトリ（001-second-moment-of-area 〜 009-tsumikomi など）で作った1ファイルWebアプリを、unique-tool リポジトリに検索エンジン除け（noindex）付きで更新・公開する手順。「更新して」「公開して」「いつも通り公開」「更新公開せよ」と頼まれたときに使う。
---

# unique-tool への更新・公開

## 前提
- 開発リポジトリはアプリごとに1つ（非公開・`pierrotmask/<番号>-<名前>`）。公開用は unique-tool 1つ（公開）にすべてのアプリを置く
- 開発版：開発リポジトリの本体ファイル（下の表。PWA の場合は `<app>-sw.js`・`<app>.webmanifest`・アイコンも）
- 公開版：unique-tool の `<app>.html`（他ツールと同じリポジトリ。ファイル名は接頭辞 `<app>` でそろえる）
- 公開版だけに noindex を入れる（「検索に引っかからないようにいつも通り」）

| 開発コード | 開発リポジトリ | 本体ファイル（開発版） | 公開版（unique-tool） |
|---|---|---|---|
| 001 | 001-second-moment-of-area | `second-moment-of-area.html` | `second-moment-of-area.html` |
| 002 | 002-trade-tools | `trade-tools.html` | `trade-tools.html` |
| 003 | 003-beam-optima | `beam-optima.html` | `beam-optima.html` |
| 004 | 004-bolt-guard | `bolt-guard.html` | `bolt-guard.html` |
| 005 | 005-baby-food-planner | `index.html` | `baby-food-freezer.html` |
| 006 | 006-stock-arrange-meal | `index.html` | `stock-arrange-meal.html`（PWA） |
| 007 | 007-sake-synergy-pairing | `sake-synergy-pairing.html` | `sake-synergy-pairing.html` |
| 008 | 008-lift-canvas | `index.html`（組み立ては `liftcanvas-src/build/build.sh`） | `lift-canvas.html`（PWA） |
| 009 | 009-tsumikomi | `index.html` | `tsumikomi.html`（PWA） |
| 012 | 012-mobile-ui-kit | `mobile-ui-kit.html`（見本） | `mobile-ui-kit.html` |

新しいアプリを公開したら、この表に1行足す。以下、`DEV=../<開発リポジトリ>`、`SRC=$DEV/<本体ファイル>` とする（unique-tool と開発リポジトリは同じ階層に clone する）

## いつ公開するか
- unique-tool は公開リポジトリなので、公開しても GitHub の枠を使わない。**これまでどおりすぐ公開してよい**
- 開発リポジトリが非公開で、`main` への push で動く workflow（test など）や deploy がある場合（例：009 の Cloudflare への deploy）は、その部分だけ `batch-release` に従って貯める。unique-tool への公開はすぐでよい

## 手順
1. **公開前にチェックを済ませる**（`full-check` スキル）。構文の確認だけ・簡易チェック・総チェックのどれにするかは、そのスキルの「0. どれにするかを決める」に従う。失敗が残っていたら公開しない
2. **バージョンを上げる**（PWA の場合）
   - 本体の `const APP_VERSION = 'YYYY.MM.DD.n'` と、SW の `const VERSION` を**同じ値**にする
   - 日付が変わったら `YYYY.MM.DD.1` から。同じ日は n を増やす
3. **開発リポジトリにコミット・プッシュ**
   - 指定された開発ブランチにコミットする
   - 公開と同じタイミングで、開発ブランチを開発リポジトリの `main` にも取り込む（ただし `main` への push で workflow が動くリポジトリは、`batch-release` に従って貯める）（unique-tool と同じく PR → merge。次のセッションは `main` から始めるため）
   - README の機能説明も更新する
   - プッシュはネットワークエラーのとき、待ち時間を伸ばしながら最大4回までやり直す
4. **公開版を作る**（unique-tool 側）
   ```bash
   cd unique-tool && git fetch origin main && git checkout -B claude/<app>-<内容> origin/main
   sed 's|^<title>|<meta name="robots" content="noindex, nofollow">\n<meta name="googlebot" content="noindex, nofollow">\n<title>|' $SRC > <app>.html
   cp $DEV/<app>-sw.js .   # PWA の場合（manifest・アイコンも変えたらコピー）
   ```
5. **公開版を確認する**
   - `diff <(grep -v noindex <app>.html) $SRC` の出力が空であること（noindex の2行以外は同じ）
   - `grep -c 'content="noindex, nofollow"' <app>.html` が `2` であること
6. **コミット → プッシュ → PR → 取り込み**
   - コミットメッセージは日本語でよい（例：「<アプリ名>: ○○を追加」）
   - コミットメッセージの本文に、チェックの記録を必ず1行入れる（次回、総チェックが必要かを数えるため）：
     `チェック: 総チェック`、`チェック: 簡易（総チェック後 n 回目）`、`チェック: 構文のみ（総チェック後 n 回目・簡易チェック後 m 回目）` のどれか（書き方は `full-check` スキルの「記録の残し方」）
   - PR の本文に書くこと：概要（何が変わったか）、確認（どのチェックをしたか、テスト結果を「何回試して何件」で）、バージョン、noindex を付けたこと
   - PR を作ったら取り込む（merge）。取り込みまでがユーザーの言う「公開」
7. **報告**（日本語・ですます調）
   - 最初の行に「何をして、どこに公開したか（PR番号・バージョン）」
   - 変わったこと（利用者目線で）／既存データが壊れないこと／確認したこと（数字で）
   - 気になる点・判断を任せたい点があれば最後に

## 注意
- 開発リポジトリは、指定された開発ブランチ以外に直接プッシュしない（`main` へは PR で取り込む）
- my-first-app（旧・全アプリ共用）は 2026-12 に各アプリのリポジトリへ移した。参照用に残しているだけなので、読み書きしない
- 公開版を直接編集しない（必ず開発版から作る）。別の場所で修正が必要になったら、まず開発版を直す
- テスト用の配信フォルダ（スクラッチパッドの `site/unique-tool/`）にも同じ公開版を置いておくと、http でのテスト（PWA・共有リンク）にそのまま使える
