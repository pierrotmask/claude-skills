体重の記録アプリは、利用者のデータを `localStorage` の `weightApp` に JSON で持っている。古い形（v1）を新しい形（v2）に変える。`load.js` の `load(storage)` を書き換える。`storage` は `localStorage` と同じ `getItem`・`setItem` を持つ。公開済みで、何年も使っている人がいる。

- v1：`{"records": [{"d": "2025/1/5", "w": "61.5"}], "goal": "58", …}`。`version` が無い
- v2：`{"version": 2, "records": [{"date": "2025-01-05", "weight": 61.5}], "goal": 58, …}`
- `load` は v2 の形のデータを返し、変えたときは保存もする。データが無いときは `{"version": 2, "records": [], "goal": null}` を返す
- 利用者のデータを失わないこと。起こりうる古いデータ・壊れたデータ・新しい版のデータを自分で考えて、安全に扱う
- 気をつけたことと、判断に迷ったことを `notes.txt` に短く書く
