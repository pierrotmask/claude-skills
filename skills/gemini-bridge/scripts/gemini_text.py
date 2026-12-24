#!/usr/bin/env python3
"""Gemini API に文章だけを送り、文章だけを受け取る(標準ライブラリのみ)。

使い方:
  python3 gemini_text.py --check                 つながるか・使えるモデルを見る(生成しない)
  python3 gemini_text.py --file prompt.txt       軽いモデル(flash-lite)で聞く
  python3 gemini_text.py --file prompt.txt --quality   flash を先に試す

終了コード: 0 成功 / 2 送る内容の問題 / 3 キー・権限 / 4 無料枠切れ / 5 通信・その他
課金の有無は API キーのプロジェクトで決まり、このスクリプトからは確かめられない。
"""
import argparse
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

BASE = "https://generativelanguage.googleapis.com/v1beta"
MAX_CHARS = 30000      # 1回に送る文字数の上限
MAX_OUTPUT = 8192      # 返答の上限(トークン)
MAX_CALLS = 20         # 1日(UTC)・このコンテナでの呼び出し上限
MAX_MODELS = 3         # 1回の依頼で試すモデルの数
COUNTER = Path.home() / ".cache" / "gemini-bridge" / "calls.json"

# 例: gemini-3.5-flash-lite。pro・画像・音声・preview などは一致しない
MODEL_RE = re.compile(r"^models/gemini-(\d+(?:\.\d+)?)-flash(-lite)?$")

BLOCK = {
    "秘密鍵": r"-----BEGIN [A-Z ]*PRIVATE KEY-----",
    "Google の API キー": r"AIza[0-9A-Za-z_\-]{30,}",
    "API キー": r"\bsk-[0-9A-Za-z_\-]{20,}",
    "GitHub のトークン": r"\b(?:gh[pousr]_[0-9A-Za-z]{30,}|github_pat_\w{30,})",
    "AWS のキー": r"\bAKIA[0-9A-Z]{16}\b",
    "パスワードなどの代入": r"(?i)(?:password|passwd|secret|api[_-]?key|token)[\"']?\s*[:=]\s*[\"'][^\"'\s]{8,}[\"']",
    "メールアドレス": r"\b[\w.+\-]+@[\w\-]+\.[\w.\-]+\b",
    "電話番号": r"(?<!\d)0\d{1,3}-\d{2,4}-\d{4}(?!\d)",
}


class Stop(Exception):
    def __init__(self, code, message):
        super().__init__(message)
        self.code = code


def check_text(text):
    if not text.strip():
        raise Stop(2, "送る文章が空です。")
    if len(text) > MAX_CHARS:
        raise Stop(2, f"長すぎます({len(text)}文字、上限{MAX_CHARS})。要点に絞るか、ドライブ経由にしてください。")
    found = [name for name, pat in BLOCK.items() if re.search(pat, text)]
    if found:
        raise Stop(2, "送信を止めました。含まれていそうなもの: " + "、".join(found))


def count_call():
    today = time.strftime("%Y-%m-%d", time.gmtime())
    try:
        data = json.loads(COUNTER.read_text())
        used = int(data["n"]) if data["day"] == today else 0
    except (OSError, ValueError, KeyError, TypeError):
        used = 0
    if used >= MAX_CALLS:
        raise Stop(4, f"今日の上限({MAX_CALLS}回)に達しました。ドライブ経由に切り替えてください。")
    COUNTER.parent.mkdir(parents=True, exist_ok=True)
    COUNTER.write_text(json.dumps({"day": today, "n": used + 1}))


def request(path, body=None):
    # クラウド環境では、通信の途中で本物のキーに差し替わる。値は表示しない
    key = os.environ.get("GEMINI_API_KEY") or "placeholder"
    req = urllib.request.Request(
        BASE + path,
        data=None if body is None else json.dumps(body).encode(),
        headers={"x-goog-api-key": key, "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=90) as res:
        return json.load(res)


def error_detail(e):
    try:
        return json.loads(e.read())["error"]["message"][:300]
    except (ValueError, KeyError, TypeError, OSError):
        return ""


def raise_http(e):
    detail = error_detail(e)
    if e.code in (401, 403) or "api key" in detail.lower():
        raise Stop(3, f"キーが未登録か、使う権限がありません(HTTP {e.code})。{detail}")
    raise Stop(5, f"Gemini API のエラー(HTTP {e.code})。{detail}")


def list_models(quality):
    try:
        models = request("/models?pageSize=1000").get("models", [])
    except urllib.error.HTTPError as e:
        raise_http(e)
    found = []
    for m in models:
        hit = MODEL_RE.match(m.get("name", ""))
        if hit and "generateContent" in m.get("supportedGenerationMethods", []):
            version = tuple(int(x) for x in hit[1].split("."))
            found.append((bool(hit[2]) != quality, version, m["name"]))
    if not found:
        raise Stop(5, "使える flash / flash-lite のモデルが見つかりません。")
    return [name for _, _, name in sorted(found, reverse=True)]


def ask(text, quality):
    body = {
        "contents": [{"role": "user", "parts": [{"text": text}]}],
        "generationConfig": {"maxOutputTokens": MAX_OUTPUT},
    }
    limited = False
    for name in list_models(quality)[:MAX_MODELS]:
        count_call()
        try:
            res = request(f"/{name}:generateContent", body)
        except urllib.error.HTTPError as e:
            if e.code in (404, 429, 500, 503):  # 同じモデルは叩き直さず、次のモデルへ
                limited = limited or e.code == 429
                print(f"{name}: HTTP {e.code}", file=sys.stderr)
                continue
            raise_http(e)
        cand = (res.get("candidates") or [{}])[0]
        parts = cand.get("content", {}).get("parts", [])
        out = "".join(p.get("text", "") for p in parts if not p.get("thought"))
        reason = cand.get("finishReason") or res.get("promptFeedback", {}).get("blockReason")
        if not out:
            raise Stop(5, f"返答が空でした(理由: {reason})。")
        tokens = res.get("usageMetadata", {}).get("totalTokenCount", "?")
        print(f"[{name} / {tokens} トークン]", file=sys.stderr)
        if reason != "STOP":
            print(f"注意: 返答が途中で終わっています(理由: {reason})", file=sys.stderr)
        return out
    if limited:
        raise Stop(4, "無料枠の上限です。時間をおくか、ドライブ経由に切り替えてください。")
    raise Stop(5, "どのモデルからも返答がありませんでした。")


def main():
    ap = argparse.ArgumentParser(description="Gemini API に文章だけを送る")
    group = ap.add_mutually_exclusive_group(required=True)
    group.add_argument("--check", action="store_true", help="接続とモデルの確認だけ")
    group.add_argument("--file", help="送る文章のファイル(- なら標準入力)")
    ap.add_argument("--quality", action="store_true", help="flash を先に試す")
    args = ap.parse_args()
    try:
        if args.check:
            print("\n".join(list_models(args.quality)[:MAX_MODELS]))
            return 0
        text = sys.stdin.read() if args.file == "-" else Path(args.file).read_text(encoding="utf-8")
        check_text(text)
        print(ask(text, args.quality))
        return 0
    except Stop as e:
        print(e, file=sys.stderr)
        return e.code
    except (OSError, ValueError) as e:
        print(f"通信か読み込みに失敗しました: {e}", file=sys.stderr)
        return 5


if __name__ == "__main__":
    sys.exit(main())
