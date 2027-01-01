#!/usr/bin/env python3
"""ベンチマークの作業フォルダを作る。使い方: make.py <出力先> <名前>...
<出力先>/<名前>/<課題>/ に、課題の文（TASK.md）と材料だけを置く。採点の答えは置かない。"""
import json, pathlib, random, shutil, sys

HERE = pathlib.Path(__file__).parent


def log_data():
    """課題 1 の記録と正解。毎回同じ物ができる。"""
    r = random.Random(7)
    lines, want = [], []
    for i in range(600):
        t = f"{8 + i // 60:02d}:{i % 60:02d}:{r.randrange(60):02d}"
        test = f"{r.choice(['save', 'share', 'sync', 'chart', 'menu'])}-{i:03d}"
        k = r.random()
        if k < 0.03:
            why = r.choice(["timeout", "TypeError", "assertion"])
            lines.append(f"{t} [worker{r.randrange(4)}] FAIL {test} ({why})")
            if r.random() < 0.35:  # やり直して通った物は、失敗に数えない
                lines.append(f"{t} [worker{r.randrange(4)}] RETRY {test} -> PASS")
            else:
                want.append({"test": test, "reason": why})
        elif k < 0.08:
            lines.append(f"{t} [worker{r.randrange(4)}] WARN {test} previous FAIL ignored")
        else:
            lines.append(f"{t} [worker{r.randrange(4)}] PASS {test} {r.randrange(5, 900)}ms")
    return "\n".join(lines) + "\n", want


def convert_data():
    """課題 2 の材料と正解。"""
    r = random.Random(11)
    names = ["鶏むね肉", "玉ねぎ", "にんじん", "豆腐", "牛乳", "卵", "米", "しめじ", "鮭", "キャベツ"]
    rows, want = [], []
    for i in range(40):
        n, g, p = r.choice(names) + str(i), r.randrange(1, 40) * 50, r.randrange(5, 200) * 10
        kg = r.random() < 0.4
        amount = f"{g / 1000:g}kg" if kg else f"{g}g"
        price = f"¥{p:,}" if r.random() < 0.5 else f"{p}円"
        rows.append(f"{n} / {amount} / {price}" + ("（税抜）" if i % 7 == 3 else ""))
        want.append({"name": n, "grams": g, "yen": p, "taxExcluded": i % 7 == 3})
    return "\n".join(rows) + "\n", want


def main():
    out = pathlib.Path(sys.argv[1])
    for who in sys.argv[2:]:
        for t in sorted((HERE / "tasks").iterdir()):
            d = out / who / t.name
            if d.exists():
                shutil.rmtree(d)
            shutil.copytree(t, d)
        (out / who / "1-extract" / "test.log").write_text(log_data()[0])
        (out / who / "2-convert" / "items.txt").write_text(convert_data()[0])
        print(out / who)


if __name__ == "__main__":
    main()
