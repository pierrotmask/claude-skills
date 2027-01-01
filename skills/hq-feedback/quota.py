#!/usr/bin/env python3
"""GitHub Actions と Expo の無料枠の、今月の残りを数える（HQ の週の点検で使う）。

使い方：python3 quota.py [--month 2027-01] [--ios 回数] [--android 回数] owner/repo ...
  リポジトリは非公開の物だけ渡す（公開リポジトリの実行は枠を使わない）。先に add_repo（access: push）が要る。
  Expo の回数は、Expo の build_list で数えて渡す。渡さなければ「未確認」と出す。
GitHub の請求の画面は読めないので、実行の記録から計算した目安。実際の請求とは少しずれる。
"""
import argparse
import json
import math
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone

# 2026-12-31 に docs.github.com の検索結果で確認（ページ本文は開けていない）。変わったらここを直す
FREE_USD = 12.0          # Free プランに毎月含まれる額
LINUX = 0.006            # 1 分の値段（標準の Linux）
RATES = (("macos", 0.062), ("windows", 0.010), ("ubuntu-slim", 0.002), ("ubuntu", LINUX))
EXPO_FREE = 15           # https://expo.dev/pricing （iOS・Android それぞれ。毎月 1 日に戻る）
LOW = 0.2                # 残りがこれを切ったら「少ない」


def api(path):
    for wait in (2, 5, None):
        r = subprocess.run(["gh", "api", path], capture_output=True, text=True)
        if r.returncode == 0:
            return json.loads(r.stdout)
        if wait is None or "HTTP 404" in r.stderr or "not enabled" in r.stdout:
            raise RuntimeError(f"{path}: {(r.stderr or r.stdout).strip()[:200]}")
        time.sleep(wait)


def pages(path, key):
    out, page = [], 1
    while True:
        d = api(f"{path}{'&' if '?' in path else '?'}per_page=100&page={page}")
        out += d[key]
        if len(d[key]) < 100 or len(out) >= d["total_count"]:
            return out, d["total_count"]
        page += 1


def when(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def cost(job, now):
    """1 つのジョブの（分, ドル）。分は 1 分単位に切り上げ。動かなかったジョブは 0。"""
    if job["conclusion"] == "skipped" or not job.get("started_at") or not job.get("runner_id"):
        return 0, 0.0
    labels = " ".join(job["labels"]).lower()
    if "self-hosted" in labels:
        return 0, 0.0
    end = when(job["completed_at"]) if job.get("completed_at") else now
    minutes = max(1, math.ceil((end - when(job["started_at"])).total_seconds() / 60))
    rate = next((r for k, r in RATES if k in labels), LINUX)
    return minutes, minutes * rate


def count_repo(repo, month, now):
    y, m = map(int, month.split("-"))
    last = (datetime(y + m // 12, m % 12 + 1, 1) - datetime(y, m, 1)).days
    runs, total = pages(f"repos/{repo}/actions/runs?created={month}-01..{month}-{last}", "workflow_runs")
    if len(runs) < total:
        raise RuntimeError(f"{repo}: 実行 {total} 件のうち {len(runs)} 件しか読めない")
    with ThreadPoolExecutor(6) as ex:
        jobs = ex.map(lambda r: pages(f"repos/{repo}/actions/runs/{r['id']}/jobs?filter=all", "jobs")[0], runs)
        costs = [cost(j, now) for js in jobs for j in js]
    return len(runs), sum(c[1] for c in costs)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("repos", nargs="+")
    p.add_argument("--month")
    p.add_argument("--ios", type=int)
    p.add_argument("--android", type=int)
    a = p.parse_args()
    now = datetime.now(timezone.utc)
    month = a.month or now.strftime("%Y-%m")
    rows, failed = [], []
    for repo in a.repos:
        try:
            n, usd = count_repo(repo, month, now)
            rows.append((usd, n, repo.split("/")[-1]))
        except RuntimeError as e:
            failed.append(repo.split("/")[-1])
            print(e, file=sys.stderr)

    used = sum(r[0] for r in rows)
    left = max(0.0, 1 - used / FREE_USD)
    mark = lambda ratio: "【少ない】" if ratio < LOW else ""
    print(f"対象の月：{month}｜確かめた日：{datetime.now().astimezone().strftime('%Y-%m-%d')}")
    if failed:
        print(f"GitHub：不明（読めなかった：{'、'.join(failed)}）｜読めた分だけで {used / LINUX:,.0f} 分を使用")
    else:
        print(f"GitHub：残り {left:.0%}（Linux で約 {left * FREE_USD / LINUX:,.0f} 分）{mark(left)}｜使った分 約 {used / LINUX:,.0f} 分（目安）")
    top = [f"{name} {usd / LINUX:,.0f} 分" for usd, n, name in sorted(rows, reverse=True)[:3] if usd]
    if top:
        print("　多い順：" + "、".join(top))
    for name, n in (("iOS", a.ios), ("Android", a.android)):
        if n is None:
            print(f"Expo の {name}：未確認")
        else:
            rest = max(0, EXPO_FREE - n)
            print(f"Expo の {name}：残り {rest} 回（{n} 回使用）{mark(rest / EXPO_FREE)}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
