`test.log` から、最後まで失敗したテストだけを拾い、`answer.json` に書く。
- 形は `[{"test": "save-001", "reason": "timeout"}, …]`。記録に出てくる順
- `FAIL` のあとに `RETRY … -> PASS` となったテストは、失敗に数えない
- `WARN` の行は数えない
