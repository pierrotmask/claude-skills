"""実機の点検の結果を読む：手順の進み・メモリの動き（20 秒ごと）・ユーザー補助の指摘。
使い方：python3 read-results.py <プロジェクトID> [何回前か（0＝いちばん新しい）]
Cloud Tool Results API を有効にしておくこと（利用者が Google Cloud の画面で 1 回押す）。"""
import json, re, subprocess, sys

BASE = 'https://toolresults.googleapis.com/toolresults/v1beta3/projects/' + sys.argv[1]
BACK = int(sys.argv[2]) if len(sys.argv) > 2 else 0


def get(path, method='GET'):
    r = subprocess.run(['curl', '-sS', '-m', '60', '-X', method, '-H', 'Authorization: Bearer injected-by-proxy', BASE + path], capture_output=True, text=True, check=True)
    d = json.loads(r.stdout)
    if 'error' in d:
        sys.exit(f"読めませんでした：{d['error'].get('message')}")
    return d


def memory(step):
    for q in get(step + '/perfSampleSeries').get('perfSampleSeries', []):
        if q['basicPerfSampleSeries'].get('perfMetricType') != 'memory':
            continue
        samples, token = [], ''
        while True:
            d = get(f"{step}/perfSampleSeries/{q['sampleSeriesId']}/samples?pageSize=500" + (f'&pageToken={token}' if token else ''))
            samples += d.get('perfSamples', []); token = d.get('nextPageToken')
            if not token:
                break
        by = {}
        first = min((int(s['sampleTime'].get('seconds', 0)) for s in samples), default=0)
        for s in samples:
            by.setdefault((int(s['sampleTime'].get('seconds', 0)) - first) // 20 * 20, []).append(float(s.get('value', 0)))
        print('メモリ(MB)', {k: round(sum(v) / len(v) / 1024) for k, v in sorted(by.items())})


def accessibility(step):
    seen = {}
    for c in get(step + ':accessibilityClusters?locale=ja').get('clusters', []):
        for s in c['suggestions']:
            m = re.sub(r'</?tt>', '', s['longMessage']['privateDoNotAccessOrElseSafeHtmlWrappedValue']); r = s['region']
            seen.setdefault((c['category'], m), []).append(f"{s.get('screenId')}.png({r.get('leftPx', 0)},{r.get('topPx', 0)} {r.get('widthPx')}x{r.get('heightPx')})")
    for (cat, m), at in sorted(seen.items()):
        print(f'[{cat}] {len(at)}件 {m[:110]} … {" ".join(at[:3])}')


hist = get('/histories')['histories'][0]['historyId']
ex = get(f'/histories/{hist}/executions')['executions'][BACK]['executionId']
for s in get(f'/histories/{hist}/executions/{ex}/steps')['steps']:
    step = f"/histories/{hist}/executions/{ex}/steps/{s['stepId']}"
    print(s['name'], json.dumps(s.get('outcome')), [i.get('type') for i in s.get('testExecutionStep', {}).get('testIssues', [])])
    memory(step); accessibility(step)
