#!/usr/bin/env bash
# 本物の Android で APK を自動操作し、結果を手元に持ってくる（Firebase Test Lab の Robo テスト）
# 使い方: robo.sh <プロジェクトID> <APK> <結果を置くフォルダ> [機種] [Android の版] [言語] [Robo スクリプト]
# 無料の範囲を超えないよう、1 日 5 回・1 回 5 分までで自分から止まる。回数を確かめられないときも動かさない
set -euo pipefail
[ $# -ge 3 ] || { sed -n '3p' "$0"; exit 2; }
P=$1 APK=$2 OUT=$3 MODEL=${4:-redfin} VER=${5:-30} LOC=${6:-ja} SCRIPT=${7:-}
MAX=5
[ -f "$APK" ] || { echo "APK がありません: $APK"; exit 2; }

# 鍵は環境の「Network secrets」が通信の途中で付ける。ここには鍵を書かない
if ! R=$(curl -sS --fail-with-body -m 60 -X POST -H 'Authorization: Bearer injected-by-proxy' -H 'Content-Length: 0' \
  "https://toolresults.googleapis.com/toolresults/v1beta3/projects/$P:initializeSettings"); then
  echo "Google につながりません（鍵・権限・API の設定を確かめる）"; echo "$R" | head -c 600; exit 3
fi
B=$(python3 -c 'import json,sys; print(json.load(sys.stdin).get("defaultBucket",""))' <<<"$R")
[ -n "$B" ] || { echo "結果の置き場所が分かりません"; exit 3; }

# Google の 1 日の区切りは太平洋時間
DAY=$(TZ=America/Los_Angeles date +%Y%m%d)
LS=$(curl -sS --fail-with-body -m 60 -G -H 'Authorization: Bearer injected-by-proxy' \
  --data-urlencode "prefix=auto-$DAY-" --data-urlencode 'delimiter=/' "https://storage.googleapis.com/storage/v1/b/$B/o") \
  || { echo "今日の回数を確かめられないので止めます"; echo "$LS" | head -c 600; exit 3; }
N=$(python3 -c 'import json,sys; print(len(json.load(sys.stdin).get("prefixes",[])))' <<<"$LS")
[ "$N" -lt "$MAX" ] || { echo "今日はもう $N 回動かしました（無料の実機は 1 日 $MAX 回まで）"; exit 4; }

DIR=auto-$DAY-$(date +%H%M%S)
ARGS=(--project="$P" --type=robo --app="$APK" --device="model=$MODEL,version=$VER,locale=$LOC,orientation=portrait"
  --timeout=300s --num-flaky-test-attempts=0 --no-auto-google-login --results-bucket="$B" --results-dir="$DIR" --quiet)
[ -z "$SCRIPT" ] || ARGS+=(--robo-script="$SCRIPT")
RC=0
gcloud firebase test android run "${ARGS[@]}" || RC=$?   # 10＝アプリが落ちた、15＝判定できず、20＝機種や版の指定ちがい
mkdir -p "$OUT/$DIR"
gcloud storage cp -r "gs://$B/$DIR/*" "$OUT/$DIR/" --quiet || echo "結果を持ってこられませんでした: gs://$B/$DIR"
echo "終わり（結果 $RC・今日 $((N + 1)) 回目）: $OUT/$DIR"
exit "$RC"
