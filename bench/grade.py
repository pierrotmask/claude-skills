#!/usr/bin/env python3
"""ベンチマークの採点。使い方: grade.py <出力先> [名前]...
各課題を、決まった確かめの何個に通ったかで採点する。"""
import json, pathlib, subprocess, sys
from make import convert_data, log_data

CHECKS = {
    "3-fix": r"""
const { weekKey: w } = require(DIR + '/week.js');
const D = (s) => new Date(s + 'T12:00:00');
ok('日曜は前の月曜', () => w(D('2026-12-27')) === '2026-12-21');
ok('月曜', () => w(D('2026-12-28')) === '2026-12-28');
ok('土曜', () => w(D('2026-12-26')) === '2026-12-21');
ok('年またぎの日曜', () => w(D('2027-01-03')) === '2026-12-28');
ok('渡した日付を変えない', () => { const d = D('2026-12-30'); w(d); return d.getDate() === 30; });
""",
    "4-feature": r"""
const m = require(DIR + '/sets.js');
const eq = (a, b) => JSON.stringify(a) === JSON.stringify(b);
const s = (exercise, weight, reps, unit) => ({ exercise, weight, reps, ...(unit ? { unit } : {}) });
const pick = (r) => r.map((x) => [x.exercise, x.volume, x.best]);
ok('合計と最大', () => eq(pick(m.summarize([s('A', 60, 10), s('A', 70, 5)])), [['A', 950, 70]]));
ok('大きい順', () => eq(pick(m.summarize([s('A', 10, 1), s('B', 20, 1)])).map((x) => x[0]), ['B', 'A']));
ok('同じなら先に出た順', () => eq(pick(m.summarize([s('B', 10, 2), s('A', 20, 1)])).map((x) => x[0]), ['B', 'A']));
ok('lb の換算', () => eq(pick(m.summarize([s('A', 100, 3, 'lb')])), [['A', 136.1, 45.4]]));
ok('途中で丸めない', () => eq(pick(m.summarize([s('A', 1.04, 1), s('A', 1.04, 1), s('A', 1.04, 1)])), [['A', 3.1, 1]]));
ok('0 回は最大にも入れない', () => eq(pick(m.summarize([s('A', 100, 0), s('A', 50, 2), s('B', 80, -1)])), [['A', 100, 50]]));
ok('空', () => eq(m.summarize([]), []));
ok('元を変えない', () => { const x = [s('A', 10, 1), s('B', 20, 1)]; const b = JSON.stringify(x); m.summarize(x); return JSON.stringify(x) === b; });
ok('今ある動き', () => m.toKg(10) === 10 && m.round1(1.25) === 1.3);
""",
    "5-hidden-bug": r"""
const { createApp } = require(DIR + '/app.js');
const dones = (a) => a.items().map((i) => (i.done ? 1 : 0)).join('');
const two = () => createApp([{ name: 'a', done: false }, { name: 'b', done: false }]);
ok('チェックを戻す', () => { const a = two(); a.toggle(0); a.undo(); return dones(a) === '00'; });
ok('2 回のチェックを 1 つずつ戻す', () => { const a = two(); a.toggle(0); a.toggle(1); a.undo(); const x = dones(a); a.undo(); return x === '10' && dones(a) === '00'; });
ok('足したあとに戻しても、前のチェックは残る', () => { const a = two(); a.toggle(0); a.toggle(1); a.add('c'); a.undo(); return dones(a) === '11'; });
ok('足す・消す・戻す', () => { const a = two(); a.add('c'); a.remove(0); a.undo(); a.undo(); return a.items().map((i) => i.name).join('') === 'ab'; });
ok('戻す物が無い', () => { const a = two(); return a.undo() === false; });
ok('戻したあとの操作も戻せる', () => { const a = two(); a.toggle(0); a.undo(); a.toggle(1); a.undo(); return dones(a) === '00'; });
ok('50 回を超えても動く', () => { const a = two(); for (let i = 0; i < 60; i++) a.toggle(0); let n = 0; while (a.undo()) n++; return n === 50; });
""",
    "6-migration": r"""
const { load, KEY } = require(DIR + '/load.js');
const S = (v) => { const m = {}; if (v !== undefined) m[KEY] = v; return { m, writes: 0, getItem(k) { return k in m ? m[k] : null; }, setItem(k, x) { this.writes++; m[k] = String(x); } }; };
const v1 = (o) => S(JSON.stringify(o));
const eq = (a, b) => JSON.stringify(a) === JSON.stringify(b);
ok('ふつうの変換', () => { const r = load(v1({ records: [{ d: '2025/1/5', w: '61.5' }], goal: '58' })); return r.version === 2 && r.records[0].date === '2025-01-05' && r.records[0].weight === 61.5 && r.goal === 58; });
ok('保存する', () => { const s = v1({ records: [{ d: '2025/1/5', w: '61.5' }], goal: '58' }); load(s); return JSON.parse(s.m[KEY]).version === 2; });
ok('データが無い', () => { const r = load(S()); return r.version === 2 && eq(r.records, []) && r.goal === null; });
ok('知らない項目を残す', () => { const r = load(v1({ records: [{ d: '2025/1/5', w: '61.5', memo: '朝' }], goal: '58', theme: 'dark' })); return r.theme === 'dark' && r.records[0].memo === '朝'; });
ok('2 回読んでも同じ', () => { const s = v1({ records: [{ d: '2025/1/5', w: '61.5' }], goal: '58' }); const a = load(s); return eq(a, load(s)); });
ok('v2 はそのまま', () => { const d = { version: 2, records: [{ date: '2025-01-05', weight: 61.5 }], goal: 58, x: 1 }; return eq(load(v1(d)), d); });
ok('空の目標を 0 にしない', () => { const r = load(v1({ records: [], goal: '' })); return r.goal === null; });
ok('records が無くても落ちない', () => { const r = load(v1({ goal: '58' })); return eq(r.records, []) && r.goal === 58; });
ok('壊れた JSON で落ちず、元の文字を消さない', () => { const s = S('{"records":[{"d":"2025/1'); load(s); return Object.values(s.m).some((x) => x.includes('{"records":[{"d":"2025/1') || x.includes('2025/1')); });
ok('新しい版を古い形に戻さない', () => { const d = { version: 3, records: [{ date: '2025-01-05', kg: 61.5 }] }; const s = v1(d); try { load(s); } catch (e) {} return JSON.parse(s.m[KEY]).version === 3; });
ok('読めない重さの行を、黙って失わない', () => { const s = v1({ records: [{ d: '2025/1/5', w: 'abc' }, { d: '2025/1/6', w: '60' }], goal: '58' }); const r = load(s); return r.records.some((x) => x.weight === 60) && !r.records.some((x) => Number.isNaN(x.weight)) && Object.values(s.m).join('').includes('abc'); });
""",
}
HEAD = "const DIR = process.argv[1]; const res = []; const ok = (n, f) => { let r = false; try { r = f() === true; } catch (e) {} res.push([n, r]); };\n"


def grade(task, d):
    if task in ("1-extract", "2-convert"):
        want = (log_data if task == "1-extract" else convert_data)()[1]
        try:
            got = json.loads((d / "answer.json").read_text())
        except Exception:
            got = None
        return [("答えが全部合っている", got == want)]
    js = HEAD + CHECKS[task] + "\nconsole.log('\\n@@' + JSON.stringify(res));"
    total = CHECKS[task].count("\nok(")
    try:
        p = subprocess.run(["node", "-e", js, str(d.resolve())], capture_output=True, text=True, timeout=30)
        return json.loads(p.stdout.split("@@")[-1])
    except Exception:
        return [("読み込めない・終わらない", False)] * total


def main():
    out = pathlib.Path(sys.argv[1])
    for who in sys.argv[2:] or sorted(p.name for p in out.iterdir() if p.is_dir()):
        for d in sorted((out / who).iterdir()):
            res = grade(d.name, d)
            miss = [n for n, r in res if not r]
            print(f"{who}\t{d.name}\t{len(res) - len(miss)}/{len(res)}" + ("\t落ちた: " + "、".join(miss) if miss else ""))


if __name__ == "__main__":
    main()
