# Expo アプリの、貯めた変更をまとめて配信する

確かめた日：2026-12-28 に記録から整理。LiftCanvas（010）の 0.31.0〜0.37.2 の配信 9 回が、ほぼこの形で通っている。ほかのアプリでは未確認。

使うとき：利用者が「更新して」と言った、または配信日が来た。中身だけの変更（土台は前と同じ）。
使わないとき：土台が変わる（→ `app-release-playbook` の 3-3）。unique-tool の Web アプリ（→ `publish-unique-tool`）。
枠の残りの見方と、足りないときの決まりは `SKILL.md` の「GitHub と Expo の枠」。いつ出してよいかは `batch-release`、何を確かめるかは `full-check` の B が決める。ここは順番だけ。

## 手順
1. **出す物を決める**：`HANDOFF.md` の「0.5 未配信の変更」で、「配信」が空の行（S○〜S○）を数える。作業ブランチに `main` を取り込む
2. **版を上げる**：`npm version <新しい版> --no-git-tag-version`（`package.json` と `package-lock.json`）と、`app.json` の `expo.version`。3 つを同じにする
3. **フルチェック**：`node scripts/full-check.cjs` があればそれを、無ければ `full-check` の B の手順で。問題 0 件になるまで、次に進まない
4. **土台が前と同じか見る**：`EXPO_OFFLINE=1 npx expo-updates runtimeversion:resolve --platform android`（ios も）を、GitHub Releases の最新の `native-<番号の先頭 12 文字>` と比べる。違えば**ここで止める**。原因を探し、作り直してよいかを利用者に聞く
5. **HANDOFF を合わせる**（配信の前に、同じ PR に入れる）：見出しの日付と版／0 節の依頼文（配信済みの番号と、次に貯める番号）／最後のフルチェックの記録／0.5 の行に「済 日付」
6. **コミットして push**：題は「0.33.0：S37〜S42 をまとめて配信する準備」の形
7. **PR を 1 本作って取り込む**：題は「<版>：<利用者に分かる変更>」。本文は、変更（番号つき）・確認（数字で）・土台は前回と同じか。**PR と取り込みの題に `[skip ci]` を入れない**（配信されない）
8. **届いたか見る**：`gh api 'repos/<owner>/<repo>/actions/runs?branch=main&per_page=3'` で Android の workflow が成功したか。成功でも、記録の中の iOS の配信の警告と、アセットの数を見る
9. **知らせる**：版・変わったこと・実機で見てほしいこと（0.5 の表から）。「アプリを開いて、一度閉じて、もう一度開くと切り替わる」と添える

## つまずき
| 起きたこと | どうする |
|---|---|
| 新しい絵が端末で白い四角（Web では出る） | `app.json` の `updates.assetPatternsToBeBundled` の範囲の外に置いていた。範囲の中へ移す。範囲のほうを変えると土台が変わる |
| 配信がすべて失敗し、届かない | 1 回に送れるファイルは 1000 個まで。動画など多い物は、上の範囲から外す |
| `package.json` の scripts を足しただけで土台が変わった | scripts も土台の計算に入る。道具は `node scripts/…` で直接動かす |
| 記録の終了などで「問題が起きました」（2 回） | フック（`use…`）が、途中で返す行より後ろにあった。010 の `tests/hooks-order.test.ts` のようなテストで止める |
| iOS だけ届かない | iOS の失敗は workflow を止めない作り。記録の警告を読む |

## できたと言える条件
workflow が成功し、iOS の警告が無く、HANDOFF の行が「済」になっている。実機で見ていなければ「実機では未確認」と書く。
