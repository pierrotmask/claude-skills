# claude-skills

Claude Code 用の共通スキル置き場です。ここが**スキルの原本**です。

このリポジトリを Claude のプラグイン `dev-skills` としてアカウントに登録してあり、始めたセッションやスレッドに自動で届きます。
そのため、どのリポジトリ（各アプリの開発リポジトリ 001〜、unique-tool など）でも、新しいプロジェクトでも、同じスキルが使えます。

## スキル一覧

| スキル | 内容 |
|---|---|
| commit-message | 日本語の決まった形式でコミットメッセージを書く |
| full-check | 変更後のチェック。1ファイルWebアプリ（普段は構文の確認、5回ごとに簡易、10回ごとに総チェック）と、Expo のスマホアプリ（配信前にスマホに届く中身・土台・全画面・ランダム操作・中身の点検まで） |
| tough-check | 丈夫さの点検（点検係）。使い方の違う人を何十人も想定した操作、通信切れ・壊れたデータ・時計のずれ、何年分もの大量の記録を試し、見つけた問題を直す |
| device-check | 本物の Android（Firebase Test Lab の無料の範囲）で APK を自動操作し、写真・落ちた記録・メモリを読んで直す |
| publish-unique-tool | unique-tool へ noindex 付きで更新・公開する |
| pwa-single-file | 1ファイルWebアプリの PWA 化 |
| safe-data-change | 利用者の保存データを壊さない変更のルール |
| session-handoff | 長くなったセッションを新しいセッションに引き継ぐ準備（スキルの読み込み確認・保存・HANDOFF 更新・貼るだけの依頼文） |
| batch-release | 配信の道ごとに決める：GitHub の枠を使わない unique-tool への公開はすぐ。枠を使う配信（Expo の main 取り込み、非公開リポジトリの workflow）は貯めてまとめて行い、未配信の変更は通し番号で HANDOFF に残す |
| visual-ux-principles | スマホ・PC両対応の操作性、数値の見やすさ、自然な日本語UIの原則 |
| new-app | 000-app-lab で固めた構想から、次の番号（010〜）の非公開の開発リポジトリを作って移す |
| app-evaluator | 自作アプリを3つのサブエージェントで評価（品質・使いやすさ・類似サービス調査）し、採点と改善フィードバックを返す |
| parallel-review | 担当を分けたサブエージェントで同時に点検し（保存データ・操作・使いやすさ・公開の準備・案・計算）、メインが確かめて直すまでの手順 |
| usage-saver | 品質を変えずに Claude の使用量の枠を節約する。Opus・Sonnet・Haiku の使い分け、進行役の分け方、スレッドの中でのサブエージェントの使い方、同じ形の作業を軽いモデルに量産させる師弟システム、スレッド同士の渡し方（短い項目の作業票）・知らせ方。プロジェクトのチャットに貼る文つき |
| hq-feedback | 使うほど低コスト・高性能に育てる。全プロジェクトの作業の費用・手戻り・失敗を 1 か所に記録し、HQ が週 1 回の点検・月 1 回の調査・要るときのベンチマーク（[`bench/`](bench/README.md)）で共通スキルを直す。GitHub と Expo の枠の残りを数え（`quota.py`）、公開リポジトリに個人情報が出ていないかを調べる（`privacy_check.py`）のも週 1 回 |
| playbook | 前に通した手順（手順書）の目次と、手順書にする基準・書く場所・書き方（弟子に渡す手順書も）。Expo の配信、画面の撮影（`shoot.cjs`）、パソコンのエミュレーターでの確認（`emulator-tools/`）。ストアに出す手順は非公開の app-release-playbook を指す |
| gemini-bridge | Gemini との連携。短い文章は無料枠の API、画像・動画・大量の資料は Google ドライブ経由（AI Plus の枠）と、自動で選んで実行する |
| gemini-image-prompt | アプリに入れる絵を Gemini に作らせる指示文を書く。要る大きさから 3×3・4×5 などのます目を決めて（`plan-sheet.py`）貼る回数を減らし、できた画像を 1 つずつに切り出す（`cut-sheet.py`。背景は透明が標準。画風はアプリごとに決める） |
| idea-lab（試作版） | アイデア実験室。違う材料を渡した3つのサブエージェントの案を1つに絞り、成功・やめる条件を先に決めて見本を作り、結果で答え合わせをする。対象アプリのリポジトリの新しいセッションで使い、本体は変えない |

## どのプロジェクトにも届けるプラグイン（dev-skills）

このリポジトリは、そのまま Claude のプラグインとしても登録できる（`.claude-plugin/`）。アカウントに 1 回登録すれば、環境「アプリ開発」を選んでいないプロジェクトや、新しいプロジェクトのスレッドにも、同じスキルが届く。

1. [claude.ai の Plugins](https://claude.ai/customize/plugins) を開き、「Add」→「Add marketplace」に `pierrotmask/claude-skills` を入れる
2. 一覧に出た `dev-skills` を開き、「Add」を押す
3. `claude-skills`（`pierrotmask-skills` と出ることもある）の「Sync automatically」をオンにする（「Add」→「Manage marketplaces」から探す。オフなら「Check for updates」を押したときだけ新しくなる）

- 届くのは、そのあとに始めたセッションとスレッドから。スキルの名前は `dev-skills:usage-saver` のようになる
- 届くのはスキルだけ。共通の指示（`setup/user-claude.md`）と、字・画像・Android などの道具は、環境「アプリ開発」が入れる
- スキルの名前は、頭の `dev-skills:` を省いても呼べる
- `plugin.json` と `marketplace.json` に `version` を書かない（書くと、番号を上げるまで更新が届かない）
- やめるときは「Manage marketplaces」で `claude-skills` を「Remove」する

## スキルを直すとき

1. このリポジトリの `skills/<スキル名>/SKILL.md` を直して、main に取り込む
2. プラグインが新しくなったあとに始めたセッションから反映される。急ぐときは、Plugins の画面で「Check for updates」を押す

## スキルを追加するとき

`skills/<スキル名>/SKILL.md` を作る。フォルダ名と SKILL.md の `name` は同じにする。

同じフォルダの道具を呼ぶときは、`~/.claude/skills/...` と書かない（プラグインでは場所が違う）。SKILL.md では `${CLAUDE_SKILL_DIR}/道具` と書く。ほかの .md では置き換わらないので、フォルダの場所は SKILL.md に書く。

専用の判断や決まりがある作業はスキルに、順番どおりに進めるだけの作業は `skills/playbook/` の手順書にする（基準は `skills/playbook/SKILL.md` の 3）。手順書はスキルの一覧に載らないので、増えても毎回読む量が増えない。

## 注意

- このリポジトリは **public** のままにする（セットアップスクリプトは非公開リポジトリをダウンロードできない）
- 秘密の情報（パスワード・APIキーなど）をスキルに書かない
- 各プロジェクトの `.claude/skills/` には同じスキルを置かない（二重に読み込まれる）

## 作業環境「アプリ開発」

どのアプリのリポジトリでも、クラウドの環境「アプリ開発」を使う。登録しているセットアップスクリプトの控えは [`setup/cloud-setup.sh`](setup/cloud-setup.sh)。
環境のほうを直したら、控えも同じにする（控えを直しただけでは環境は変わらない）。

| 入っているもの | 使いみち |
|---|---|
| frontend-design プラグイン | 画面のデザイン。共通スキルは上のプラグイン `dev-skills` で届く |
| 共通の指示（[`setup/user-claude.md`](setup/user-claude.md) を `~/.claude/CLAUDE.md` に入れる） | どのプロジェクトのスレッドも、作業の前に `usage-saver` を読む。全スレッドが毎回読むので、短く保つ |
| 送る前の点検（[`setup/pre-push`](setup/pre-push) を `/etc/claude-git-hooks/` に入れる） | 作者が noreply でないコミットを、公開リポジトリに送る前に止める。非公開では知らせるだけ。外すときは `git config --system --unset core.hooksPath` |
| 日本語の字（Noto Sans CJK JP）・Roboto | スマホと同じ系統の字で画面の写真を撮る。無いと、漢字が中国語の字形になる |
| `cwebp`・`rsvg-convert`・`pngquant`・`optipng`・`gifsicle`・`svgo`・`exiftool` | 画像を作る・軽くする・写真の余計な情報を消す |
| `sox`、Python の soundfile・ai-edge-litert | 音の加工と点検 |
| Python の scipy・scikit-image・opencv・fonttools・onnxruntime | 画像・字の加工、端末の中で動く AI の点検 |
| Python の `bpy`（Blender） | 3D の絵（人体図など） |
| `gitleaks` | 鍵やパスワードの混入さがし：`gitleaks dir . --redact -v`。公開リポジトリに送る前に |
| `actionlint`・`shellcheck` | GitHub の自動作業・シェルの書きまちがいさがし（動かして失敗すると枠がむだになるので、先に） |
| `axe-core`（`/opt/node22/lib/node_modules/axe-core/axe.min.js`） | 読み上げ・色の差などの点検。Playwright で画面に読み込んで `axe.run()` |
| `lighthouse` | Web 版の採点：`CHROME_PATH=/opt/pw-browsers/chromium lighthouse <URL> --chrome-flags="--headless --no-sandbox"` |
| `aapt`・`apksigner`・`zipalign`・`dalvik-exchange` | ためし版の APK（021 の `trial-shell`） |
| JDK 17 と `/opt/android-sdk`（platform 37.0・build-tools 37.0.0・NDK 27.1・cmake・adb） | Android アプリを丸ごと組み立てる |

- **Expo のアプリの APK は、GitHub の枠も Expo の回数も使わずに作れる**（010 で約 15 分・78MB・署名はデバッグ用）。作業用の写しで `npx expo prebuild --platform android --no-install` → `./gradlew assembleRelease -PreactNativeArchitectures=arm64-v8a --max-workers=2 --no-daemon`。署名が違うので、ストアの版には上書きできない
- Android のエミュレーターは、この環境では動かない（仮想化の機能が無い）
- Android のビルドの前に：`export ANDROID_HOME=/opt/android-sdk JAVA_HOME=/usr/lib/jvm/java-17-openjdk-amd64`
- 入ったか確かめる：`fc-match sans-serif:lang=ja; ls /opt/android-sdk; which aapt cwebp`。足りないときは `/tmp/setup-*.log` を見る
- npm の部品は入れていない（リポジトリごとに `EXPO_OFFLINE=1 npm ci`。15 秒ほど）
- Expo の点検は `NODE_USE_ENV_PROXY=1 npx expo-doctor`（この印が無いと、Expo のサーバーにつながらず 2 項目が確かめられない）
- Android のビルドで部品の置き場が混み合う（429）ことがある。1 分ほど待ってもう一度
- 途中で失敗しても、セッションは止めない作りにしてある
- 5 分以内に終わること（超えると結果が保存されず、毎回待たされる）
- 秘密の値は書かない
