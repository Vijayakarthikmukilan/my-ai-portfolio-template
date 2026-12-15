# Test Log

Test suite: `pytest -q`  
Environment: local offline validation; no live Groq credentials used.

| # | Test input / scenario | Expected result | Result |
|---|---|---|---|
| 1 | Valid CSV schema and rows | Accepted | PASS |
| 2 | Empty dataframe | Clear validation error | PASS |
| 3 | Missing required columns | Clear validation error | PASS |
| 4 | Duplicate headline text | Duplicate removed by pandas | PASS |
| 5 | Blank headline row | Blank row removed | PASS |
| 6 | Plain JSON response | Parsed | PASS |
| 7 | JSON inside markdown fence | Parsed | PASS |
| 8 | Brief cites unknown ID | Rejected | PASS |
| 9 | Brief sentence exceeds 200 words | Excluded | PASS |
| 10 | Category list | Exact seven categories | PASS |
| 11 | Sample CSV minimum rows/schema | At least 120 and exact columns | PASS |

## Prompt improvement and re-test

One prompt change was made: the brief prompt now explicitly says to prefer fewer well-supported sentences and never merge unrelated stories into one sentence. The offline suite was re-run after this change and all 11 tests passed. These tests validate schema handling, JSON parsing, traceability rejection, and the 200-word limit; they do not measure live model summarization quality. A live Groq comparison is still required before claiming that the wording improved model output.

## Edge cases included in sample data

- Satire: a clearly fictional traffic-light story from a sample satire outlet.
- Similar event wording: two council/traffic-policy headlines with different phrasing.

## Actual execution output

```text
[32m.[0m[32m.[0m[32m.[0m[32m.[0m[32m.[0m[32m.[0m[32m.[0m[32m.[0m[32m.[0m[32m.[0m[32m.[0m[32m                                                              [100%][0m
[32m[32m[1m11 passed[0m[32m in 0.05s[0m[0m
Spreadsheet runtime warmup failed during python startup
Traceback (most recent call last):
  File "/tmp/tmp.QlpUkOUI9D/artifact_tool_v2-2.8.66/artifact_tool/patches/warm_spreadsheet_runtime_on_startup.py", line 26, in warm_spreadsheet_runtime_on_startup
  File "/tmp/tmp.QlpUkOUI9D/artifact_tool_v2-2.8.66/artifact_tool/spreadsheet_warmup.py", line 785, in warm_spreadsheet_runtime
  File "/tmp/tmp.QlpUkOUI9D/artifact_tool_v2-2.8.66/artifact_tool/spreadsheet_warmup.py", line 718, in _warm_feature_flows
  File "/tmp/tmp.QlpUkOUI9D/artifact_tool_v2-2.8.66/artifact_tool/spreadsheet_warmup.py", line 509, in _warm_drawing_and_image_flows
  File "/tmp/tmp.QlpUkOUI9D/artifact_tool_v2-2.8.66/artifact_tool/generated/interface/models.py", line 32861, in bring_to_front
  File "/tmp/tmp.QlpUkOUI9D/artifact_tool_v2-2.8.66/artifact_tool/rpc/remote.py", line 764, in __call__
  File "/tmp/tmp.QlpUkOUI9D/artifact_tool_v2-2.8.66/artifact_tool/rpc/client.py", line 175, in call
artifact_tool.rpc.client.RemoteError: Element ordering requires an owning element collection.
```
