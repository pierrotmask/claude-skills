`items.txt` の各行を、`answer.json` に書き換える。
- 形は `[{"name": "玉ねぎ0", "grams": 500, "yen": 1200, "taxExcluded": false}, …]`。元の順
- 量は g の整数、値段は円の整数にする。`（税抜）` が付いた行だけ `taxExcluded` を true にする
