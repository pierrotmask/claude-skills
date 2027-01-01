`sets.js` に `summarize(sets)` を足して、`module.exports` に加える。ほかの動きは変えない。
- `sets` は `[{ exercise, weight, reps, unit }]`。`unit` は `"kg"` か `"lb"`、無ければ `"kg"`
- 種目ごとに `{ exercise, volume, best }` を返す。並びは `volume` の大きい順、同じなら `sets` に先に出てきた順
- `volume` は重さ×回数の合計（kg）、`best` はいちばん重い重さ（kg）。どちらも最後に小数 1 桁に丸める。途中では丸めない
- lb は、ファイルにある換算を使って kg にする
- `reps` が 0 以下の行は、`volume` にも `best` にも入れない。残る行が無い種目は返さない
- 渡された `sets` は書き換えない
