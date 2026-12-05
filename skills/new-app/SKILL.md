---
name: new-app
description: 000-app-lab で構想が固まった新しいアプリに、次の開発コード（010〜）の非公開の開発リポジトリを作り、企画メモ・README・CLAUDE.md・HANDOFF.md の雛形を入れて移す。「リポジトリを作って」「新しいアプリを立ち上げて」「開発を始めて」と頼まれたとき、またはアプリのアイデアを相談されたときに使う。
---

# 新しいアプリの立ち上げ

## 全体の流れ
1. **構想**：`pierrotmask/000-app-lab`（非公開）でセッションを始め、`ideas/<仮名>.md` に企画メモを書く（雛形は `ideas/_template.md`）。一覧 `ideas/README.md` に1行足す
   - アイデアの相談を受けたら、まず 000-app-lab に企画メモを作る。まだリポジトリは作らない
   - 000-app-lab では一覧だけを先に読み、頼まれたアイデアのファイルだけを開く（全部は読まない）
2. **立ち上げ**：利用者が「リポジトリを作って」と言ったら、下の手順でリポジトリを作る
3. **開発**：以後はそのリポジトリでセッションを始める

## 立ち上げの手順
1. **確かめる**：企画メモの「だれの・どんな困りごと」「最初の版に入れるもの」が埋まっていること。英語の名前（英小文字とハイフン、例 `meal-timer`）を利用者に確認する。名前は公開ファイル名（`<名前>.html`）にもなる
2. **次の番号を決める**：`NNN-` で始まるリポジトリの番号の最大＋1（000 は数えない）
   - `list_repos` ツール（claude-code-remote）で一覧を取る。`gh api user/repos` の一覧取得はクラウドのセッションでは使えない（403）
   - 000-app-lab の `README.md` の「開発コード台帳」とも突き合わせ、大きいほうに合わせる（見送ったアプリの番号も台帳に残っている）
3. **作る**（非公開。`visibility` は付けない）
   ```bash
   gh api user/repos -f name=<NNN>-<名前> -F private=true -f description="<アプリ名>（<ひとこと>）の開発用"
   ```
   作ったら `add_repo`（access: push）でセッションに加え、`/home/user/<NNN>-<名前>` で `git init -b main`
4. **雛形を入れる**
   - `README.md`：`# <アプリ名>（<NNN>-<名前>）`、ひとこと、「開発用（非公開）。公開版は pierrotmask/unique-tool の `<名前>.html`」、主な機能（企画メモの「最初の版」）
   - `CLAUDE.md`（短く保つ）：返事は日本語・平易に／個人情報や利用者の実際の記録は入れない／コミット・PRにモデル名を書かない／本体は `<名前>.html` の1ファイル（開発版と公開版の名前をそろえる）／作業ブランチに push したら `main` にも PR で取り込む／公開は `publish-unique-tool`、チェックは `full-check`、保存データを変えるときは `safe-data-change`／詳しくは `HANDOFF.md` と `docs/IDEA.md`
   - `docs/IDEA.md`：000-app-lab の企画メモをそのまま移す
   - `HANDOFF.md`：`session-handoff` スキルの節立て（0. 新しいセッションの始め方〜8. 維持すべき制約）。0 節の依頼文は「pierrotmask/<NNN>-<名前> の HANDOFF.md を読んでから、<アプリ名> の作業を続けて。最新の作業はブランチ main にある。公開先は pierrotmask/unique-tool。」
5. **送る**：コミット（`commit-message`）して `main` に push。`gh api repos/pierrotmask/<NNN>-<名前>/commits/main` が手元と同じか確かめる
6. **000-app-lab を片づける**：`ideas/<仮名>.md` を消し、一覧の行の状態を「→ <NNN>-<名前> へ移した」に変え、`README.md` の開発コード台帳に1行足す。作業ブランチに push して `main` に PR で取り込む
7. **報告**：リポジトリ名と開発コード、次のセッションに貼る依頼文（コードブロック）、「新しいセッションではこのリポジトリを選ぶ」こと

## 初めて公開したとき
- claude-skills の `publish-unique-tool` の対応表に1行足す（開発コード・開発リポジトリ・本体ファイル・公開ファイル）。claude-skills は `claude/...` ブランチ → PR → 取り込み

## 気をつけること
- 開発リポジトリは必ず非公開。公開するのは unique-tool だけ
- 番号は使い回さない（見送ったアプリの番号も欠番のままにする）
- 旧 my-first-app（全アプリ共用）は参照用に残しているだけ。読み書きしない
