# リポジトリを作る（1 → 2 → 3 の順。できた所で止める）

利用者の「リポジトリを作って」が、下のどの道で作ってもよいという許可。`<NNN>-<名前>` の 1 つだけを、必ず**非公開**で作る。もう一度聞かない。

## 1. gh で作る（いちばん速い）
```bash
gh api user/repos -f name=<NNN>-<名前> -F private=true -f description="<アプリ名>（<ひとこと>）の開発用" --jq '.full_name,.private'
```
- 2026-12-27 は作れ、12-31 は 2 つのスレッドで何度試しても 403（`sessions are bound to their configured repositories`）。クラウドの GitHub の中継が断っていて、利用者の側に直す設定は見つかっていない。また使えるようになるかもしれないので、**1 回だけ**試す
- 403 なら、言い方を変えて試し直さず、2 へ。別の API やトークンで抜けようとしない。トークンを利用者に頼まない

## 2. Claude アプリ内のブラウザで作る（403 のときの本命）
先に要るもの：利用者のパソコンで Claude アプリが開いていることと、そのアプリ内ブラウザで GitHub にサインイン済みのこと（サインインはアプリに残り、ほかのスレッドでも使える）。スレッドがパソコンとつながっていなければ `connect_device`（purpose: browser）。

1. `mcp__remote-devices__Claude_Browser__` の道具を ToolSearch でまとめて読み込み、次を開く（説明は URL 用に変換する）
   `https://github.com/new?owner=pierrotmask&name=<NNN>-<名前>&visibility=private&description=<説明>`
2. ページの文字を読む
   - サインイン画面なら：利用者に「パソコンの Claude アプリでこの会話を開き、Ctrl+Shift+B でブラウザを出して、GitHub にサインインしてください」と頼んで待つ。パスワードや確認コードは会話に書かせない・自分で入力しない。待つ間は、コードを `/mnt/project-files/` に git bundle で控える
   - 作成画面なら：持ち主が pierrotmask、名前が合っている、**Private が選ばれている**、README・.gitignore・ライセンスは「なし」を確かめ、「Create repository」を押す
3. 開いたページが `github.com/pierrotmask/<NNN>-<名前>` で、Private の印があることを確かめる

ボタンは `find` で「Create repository」を探し、その番号で押す（`read_page` には出ないことがある）。押したら 5 秒ほど待つ。このブラウザで触るのは作成画面だけ。ほかの設定は変えない。
確かめた日：2026-12-31（023 と 024 をこの道で作成。サインインは別のスレッドでもそのまま使えた。サインインが何日もつかは未確認）

## 3. 利用者に 1 回押してもらう（パソコンが使えないとき。スマホでもできる）
2 の URL を渡し、「開いて、いちばん下の Create repository を押してください」と頼む。名前と非公開は入力済みになる（GitHub の公式の機能）。

## 作ったあと（どの道でも）
- `add_repo`（access: push）でセッションに加える。2026-12-31 は、作った直後にそのまま足せた。「権限が無い」と言われたら、Claude の GitHub アプリがそのリポジトリに入っていない。利用者に https://github.com/apps/claude/installations/select_target で「All repositories」を選んでもらう（1 回だけ。次からは要らない）
- `gh api repos/pierrotmask/<NNN>-<名前> --jq .private` が `true` であること。違ったら、何も push せず利用者に伝える
