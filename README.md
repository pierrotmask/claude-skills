# claude-skills

Claude Code 用の共通スキル置き場です。ここが**スキルの原本**です。

クラウド環境のセットアップスクリプトが、セッション開始時にこのリポジトリをダウンロードし、
`skills/` の中身を `~/.claude/skills/` にコピーします。
そのため、どのリポジトリ（各アプリの開発リポジトリ 001〜、unique-tool など）でセッションを始めても同じスキルが使えます。

## スキル一覧

| スキル | 内容 |
|---|---|
| commit-message | 日本語の決まった形式でコミットメッセージを書く |
| full-check | 変更後のチェック。1ファイルWebアプリ（普段は構文の確認、5回ごとに簡易、10回ごとに総チェック）と、Expo のスマホアプリ（配信前にスマホに届く中身・土台・全画面・ランダム操作・中身の点検まで） |
| tough-check | 丈夫さの点検（点検係）。使い方の違う人を何十人も想定した操作、通信切れ・壊れたデータ・時計のずれ、何年分もの大量の記録を試し、見つけた問題を直す |
| publish-unique-tool | unique-tool へ noindex 付きで更新・公開する |
| pwa-single-file | 1ファイルWebアプリの PWA 化 |
| safe-data-change | 利用者の保存データを壊さない変更のルール |
| session-handoff | 長くなったセッションを新しいセッションに引き継ぐ準備（スキルの読み込み確認・保存・HANDOFF 更新・貼るだけの依頼文） |
| batch-release | 配信の道ごとに決める：GitHub の枠を使わない unique-tool への公開はすぐ。枠を使う配信（Expo の main 取り込み、非公開リポジトリの workflow）は貯めてまとめて行い、未配信の変更は通し番号で HANDOFF に残す |
| visual-ux-principles | スマホ・PC両対応の操作性、数値の見やすさ、自然な日本語UIの原則 |
| new-app | 000-app-lab で固めた構想から、次の番号（010〜）の非公開の開発リポジトリを作って移す |
| app-evaluator | 自作アプリを3つのサブエージェントで評価（品質・使いやすさ・類似サービス調査）し、採点と改善フィードバックを返す |
| parallel-review | 担当を分けたサブエージェントで同時に点検し（保存データ・操作・使いやすさ・公開の準備・案・計算）、メインが確かめて直すまでの手順 |
| gemini-bridge | Gemini との連携。短い文章は無料枠の API、画像・動画・大量の資料は Google ドライブ経由（AI Plus の枠）と、自動で選んで実行する |
| idea-lab（試作版） | アイデア実験室。違う材料を渡した3つのサブエージェントの案を1つに絞り、成功・やめる条件を先に決めて見本を作り、結果で答え合わせをする。対象アプリのリポジトリの新しいセッションで使い、本体は変えない |

## スキルを直すとき

1. このリポジトリの `skills/<スキル名>/SKILL.md` を直して、main に取り込む
2. **次の新しいセッションから**反映される

セッション中に `~/.claude/skills/` を直接書き換えても、次のセッションでは元に戻ります。

## スキルを追加するとき

`skills/<スキル名>/SKILL.md` を作る。フォルダ名と SKILL.md の `name` は同じにする。

## 注意

- このリポジトリは **public** のままにする（セットアップスクリプトは非公開リポジトリをダウンロードできない）
- 秘密の情報（パスワード・APIキーなど）をスキルに書かない
- 各プロジェクトの `.claude/skills/` には同じスキルを置かない（二重に読み込まれる）

## セットアップスクリプト（クラウド環境に登録するもの）

```bash
rm -rf /tmp/claude-skills-src
if git clone --depth 1 https://github.com/pierrotmask/claude-skills /tmp/claude-skills-src; then
  mkdir -p ~/.claude/skills
  cp -r /tmp/claude-skills-src/skills/. ~/.claude/skills/
fi
# frontend-design プラグインを入れる（失敗してもセッションは止めない）
claude plugin install frontend-design@anthropic-plugin-directory --scope user || true
```

スキルはこのリポジトリからコピーしますが、プラグインはマーケットプレイスからインストールします（中身をこのリポジトリに置く必要はありません）。
