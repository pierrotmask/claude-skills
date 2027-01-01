# Expo アプリの画面を撮って、崩れとエラーを見る

確かめた日：2026-12-28。022（5 画面）と 011（13 画面）で、道具 `shoot.cjs` が動くことを確かめた。`--seed` は試しのページだけで確かめた。

使うとき：画面を変えたあとの、毎回の確認。
使わないとき：配信の前（→ `full-check` の B）。リポジトリに専用の道具がある（010 の `scripts/full-check.cjs --screens`、022 の `npm run flow` など。そちらを使う）。端末でしか分からないこと（→ `device-check`）。

## 手順
1. 部品を入れる：`EXPO_OFFLINE=1 npm ci`（付けないと、Expo のサーバーにつながらず止まることがある）
2. Web 版に書き出す：`EXPO_OFFLINE=1 npx expo export --platform web --clear`（リポジトリに `export:web` があればそれを）
3. 撮る：
   ```bash
   node <playbook>/shoot.cjs --out /tmp/shots                      # src/app の画面を全部
   node <playbook>/shoot.cjs --out /tmp/shots --routes /,/settings  # 変えた画面だけ
   ```
   - ダーク 384px とライト 320px で開き、落ちる・エラー・`undefined`・`NaN`・画面が見つからない、を数える
   - 記録の入った画面を見るには `--seed <ファイル>`。中身は `{"localStorage の名前": "値の文字列"}`。名前は `grep -rn localStorage src` で探す。作り物の記録だけを使う
   - `[id]` の画面は自動では開かない。`--routes /thing/<サンプルの id>` で足す
4. **`sheet-*.png` を開いて、目で見る**。「問題 0」は、エラーが無いという意味だけ。文字切れ・はみ出し・重なりは数えていない

## つまずき
| 起きたこと | どうする |
|---|---|
| どの画面も「はじめの案内」になる | 案内を見終えた印を `--seed` で入れる |
| タブの画面が縦に重なる（NativeTabs） | 確認用の Web だけの問題。端末では起きない |
| Web では正しいのに端末で違う | Web 版で「端末で直った」とは言えない。`device-check` で見る |

## できたと言える条件
変えた画面が問題 0 で、一覧の画像を自分で見た。
