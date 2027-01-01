#!/usr/bin/env python3
"""リポジトリに個人情報が出ていないかを、履歴・PR・ファイルまで全部調べる。

使い方：python3 -I privacy_check.py --words <ファイル> owner/repo ...
  <ファイル> は 1 行に 1 つ、探す言葉（メールアドレス・名前など）。リポジトリの外に作り、終わったら消す。
  メールアドレスは、@ より前だけの形も自動で探す。見つけた中身は画面に出さず、場所だけを出す。
  先に add_repo（access: push）が要る。非公開のリポジトリを公開する前の点検にも使う。
終了の番号：0＝見つからない、1＝見つかった、2＝調べきれなかった（「問題なし」とみなさない）
"""
import argparse
import json
import re
import subprocess
import sys
import tempfile
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor

# コミットの作者として出てよいアドレス。pre-push と同じにする
OK_AUTHOR = re.compile(r"^(noreply@(anthropic|github)\.com|[^@\s]+@users\.noreply\.github\.com)$", re.I)
EMAIL = re.compile(rb"[A-Za-z0-9._%+-]+@(?:[A-Za-z0-9-]+\.)+(?:com|jp|net|org|dev|me|io|app|info)\b")
OK_EMAIL = re.compile(rb"(@users\.noreply\.github\.com|^noreply@|^git@github\.com|@example\.(com|jp|net|org))$|^noreply@", re.I)
GENERAL = {
    "電話番号らしい数字": re.compile(rb"(?<![\d.-])0[5789]0-\d{4}-\d{4}(?![\d-])"),
    "郵便番号": re.compile("〒\\s?\\d{3}-\\d{4}".encode()),
    "鍵らしい文字": re.compile(rb"-----BEGIN [A-Z ]*PRIVATE KEY-----|\bgh[pousr]_[A-Za-z0-9]{36}|\bsk-ant-[\w-]{20,}|\bAKIA[0-9A-Z]{16}\b"),
}
PR_ONLY = {
    "プロジェクトへのリンク": re.compile(rb"claude\.ai/code/project/"),
    "依頼者の名前の行": re.compile(rb"Requested by \*\*"),
}


def run(*cmd, stdin=None):
    r = subprocess.run(cmd, input=stdin, capture_output=True)
    if r.returncode:
        raise RuntimeError(f"{' '.join(cmd[:3])}: {(r.stderr or r.stdout).decode(errors='replace')[:200]}")
    return r.stdout


def api(path):
    out, page = [], 1
    while True:
        d = json.loads(run("gh", "api", f"{path}{'&' if '?' in path else '?'}per_page=100&page={page}"))
        out += d
        if len(d) < 100:
            return out
        page += 1


def load_words(path):
    words = []
    for line in open(path, encoding="utf-8"):
        w = line.strip()
        if w:
            words.append(w)
            if "@" in w:
                words.append(w.split("@")[0])
    if not words or any(len(w) < 2 for w in words):
        raise RuntimeError("探す言葉が無いか、短すぎる")
    return [(f"言葉{i}", re.compile(re.escape(w.encode()), re.I)) for i, w in enumerate(words, 1)]


def scan(data, words, pr=False):
    found = {name for name, rx in words if rx.search(data)}
    found |= {name for name, rx in GENERAL.items() if rx.search(data)}
    if any(not OK_EMAIL.search(m) for m in EMAIL.findall(data)):
        found.add("メールアドレス")
    if pr:
        found |= {name for name, rx in PR_ONLY.items() if rx.search(data)}
    return found


def blobs(git):
    """届く範囲の全ファイルの全部の版を（場所, 中身）で返す。"""
    paths = {}
    for line in run(*git, "rev-list", "--all", "--objects").decode(errors="replace").splitlines():
        sha, _, path = line.partition(" ")
        if path:
            paths[sha] = path
    raw = run(*git, "cat-file", "--batch", stdin="\n".join(paths).encode() + b"\n")
    pos = 0
    while pos < len(raw):
        end = raw.index(b"\n", pos)
        sha, kind, size = raw[pos:end].decode().split()
        body = raw[end + 1:end + 1 + int(size)]
        pos = end + 2 + int(size)
        if kind == "blob":
            yield f"{paths[sha]} ({sha[:8]})", body


def check(repo, words):
    hits = defaultdict(lambda: defaultdict(list))

    def add(kind, where, data, pr=False):
        for name in scan(data, words, pr):
            hits[kind][name].append(where)

    with tempfile.TemporaryDirectory() as d:
        run("git", "clone", "-q", "--bare", f"https://github.com/{repo}", d)
        git = ("git", "-C", d)
        run(*git, "fetch", "-q", "origin", "+refs/*:refs/remotes/all/*")  # 取り込み済みの PR の枝も
        commits = run(*git, "log", "--all", "--format=%h%x00%an%x00%ae%x00%cn%x00%ce%x00%B%x01").decode(errors="replace")
        n = 0
        for c in filter(None, (x.strip("\n") for x in commits.split("\x01"))):
            n += 1
            sha, an, ae, cn, ce, body = c.split("\0", 5)
            if not (OK_AUTHOR.match(ae) and OK_AUTHOR.match(ce)):
                hits["コミットの作者"]["許していないアドレス"].append(sha)
            add("コミットの名前と説明", sha, f"{an}\n{cn}\n{body}".encode())
        tags = run(*git, "for-each-ref", "--format=%(refname:short) %(taggeremail) %(contents)", "refs/heads", "refs/tags")
        add("枝とタグ", "名前か説明", b"\n".join(x for x in tags.split(b"\n")))
        files = 0
        for where, body in blobs(git):
            files += 1
            add("ファイル（過去の版も）", where, body)

    meta = json.loads(run("gh", "api", f"repos/{repo}"))
    add("リポジトリの説明", "説明かホームページ", f"{meta.get('description')} {meta.get('homepage')}".encode(), True)
    issues = api(f"repos/{repo}/issues?state=all")
    prs = [i["number"] for i in issues if "pull_request" in i]
    for i in issues:
        add("PR と Issue", f"#{i['number']}", f"{i['title']}\n{i.get('body') or ''}".encode(), True)
    for kind in ("issues/comments", "pulls/comments", "comments"):
        for c in api(f"repos/{repo}/{kind}"):
            add("コメント", c["html_url"].split("/", 5)[-1], (c.get("body") or "").encode(), True)
    with ThreadPoolExecutor(8) as ex:
        for num, rs in zip(prs, ex.map(lambda p: api(f"repos/{repo}/pulls/{p}/reviews"), prs)):
            for r in rs:
                add("コメント", f"#{num} の確認", (r.get("body") or "").encode(), True)

    print(f"{repo}（{'非公開' if meta['private'] else '公開'}）：コミット {n}・ファイル {files}・PR と Issue {len(issues)}")
    for kind, names in hits.items():
        for name, where in names.items():
            print(f"  【見つかった】{kind}：{name} {len(where)} 件  {', '.join(where[:5])}{' …' if len(where) > 5 else ''}")
    if not hits:
        print("  見つからない")
    return bool(hits)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--words", required=True)
    p.add_argument("repos", nargs="+")
    a = p.parse_args()
    code = 0
    try:
        words = load_words(a.words)
    except (OSError, RuntimeError) as e:
        print(f"調べられない：{e}")
        return 2
    for repo in a.repos:
        try:
            if check(repo, words):
                code = max(code, 1)
        except Exception as e:  # 調べきれなかったら「問題なし」にしない
            print(f"{repo}：調べきれなかった：{type(e).__name__} {str(e)[:200]}")
            code = 2
    return code


if __name__ == "__main__":
    sys.exit(main())
