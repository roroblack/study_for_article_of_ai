# w2-w22 translation completeness report

검수 기준:
- `01_*.html`에 원문 매핑이 존재해야 함 (`originals-data` 또는 `data-orig`)
- `data-tr`와 원문 매핑 키가 1:1로 대응해야 함
- 원문 매핑을 이어붙인 영어 텍스트가 `*.extracted.txt`의 본문을 거의 전부 덮어야 함
- PDF 추출 텍스트에 `References`가 있으면 원문 매핑에도 포함되어야 함

총 21개 폴더 중 실패 0개

| Week | Verdict | Source | PDFs | tr ids | Origin ids | Coverage(all) | Coverage(unique) | References | Note |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| w2 | PASS | json | 1 | 36 | 36 | 99.4% | 99.9% | src=Y / map=Y | meets audit thresholds |
| w3 | PASS | json | 1 | 40 | 40 | 99.1% | 99.9% | src=Y / map=Y | meets audit thresholds |
| w4 | PASS | json | 1 | 38 | 38 | 99.7% | 100.0% | src=Y / map=Y | meets audit thresholds |
| w5 | PASS | json | 1 | 34 | 34 | 99.3% | 100.0% | src=Y / map=Y | meets audit thresholds |
| w6 | PASS | json | 1 | 32 | 32 | 99.3% | 100.0% | src=Y / map=Y | meets audit thresholds |
| w7 | PASS | json | 2 | 28 | 28 | 99.5% | 100.0% | src=Y / map=Y | meets audit thresholds |
| w8 | PASS | json | 1 | 79 | 79 | 99.5% | 100.0% | src=Y / map=Y | meets audit thresholds |
| w9 | PASS | json | 1 | 99 | 99 | 100.0% | 100.0% | src=Y / map=Y | meets audit thresholds |
| w10 | PASS | json | 1 | 55 | 55 | 99.5% | 99.9% | src=Y / map=Y | meets audit thresholds |
| w11 | PASS | json | 1 | 76 | 76 | 99.4% | 100.0% | src=Y / map=Y | meets audit thresholds |
| w12 | PASS | json | 1 | 71 | 71 | 99.1% | 100.0% | src=Y / map=Y | meets audit thresholds |
| w13 | PASS | json | 1 | 80 | 80 | 100.0% | 100.0% | src=Y / map=Y | meets audit thresholds |
| w14 | PASS | json | 2 | 70 | 70 | 99.4% | 100.0% | src=Y / map=Y | meets audit thresholds |
| w15 | PASS | json | 1 | 74 | 74 | 99.4% | 100.0% | src=Y / map=Y | meets audit thresholds |
| w16 | PASS | json | 2 | 104 | 104 | 100.0% | 100.0% | src=Y / map=Y | meets audit thresholds |
| w17 | PASS | json | 1 | 25 | 25 | 100.0% | 100.0% | src=Y / map=Y | meets audit thresholds |
| w18 | PASS | json | 1 | 97 | 97 | 100.0% | 100.0% | src=Y / map=Y | meets audit thresholds |
| w19 | PASS | json | 1 | 121 | 121 | 99.4% | 100.0% | src=Y / map=Y | meets audit thresholds |
| w20 | PASS | json | 1 | 20 | 20 | 100.0% | 100.0% | src=Y / map=Y | meets audit thresholds |
| w21 | PASS | json | 1 | 42 | 42 | 99.5% | 99.9% | src=Y / map=Y | meets audit thresholds |
| w22 | PASS | json | 1 | 37 | 37 | 99.4% | 100.0% | src=Y / map=Y | meets audit thresholds |

## 판정 요약

이번 재검수에서는 원문 매핑 탐지 방식을 넓혀 다시 계산했습니다. 이전 점검에서 `원문 매핑 없음`으로 잡혔던 몇몇 파일은 실제로는 JSON 또는 `data-orig` 형태의 원문 데이터를 가지고 있었습니다.
재검수 후 결론: 대상 폴더들은 원문 매핑 기준으로 PDF 추출 본문을 사실상 전부 복원하고 있습니다.

주요 실패 유형:
- 원문 매핑 자체가 없는 폴더: 없음
- `data-tr`와 원문 키 수가 맞지 않는 폴더: 없음
- `References` 누락이 확인된 폴더: 없음
- 토큰 커버리지 95% 미만 폴더: 없음
- MathJax 누락 폴더: 없음

검수 일시: 2026-05-31
검수 스크립트: `c:\_proj\study_for_article_of_ai\summary_tools\audit_translation_completeness.py`
