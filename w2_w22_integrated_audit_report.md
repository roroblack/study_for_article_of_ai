# w2-w22 integrated audit report

This report combines the audit signals produced so far: source completeness, Korean translation quality, enrichment elements, and visible Figure/Table handling.

## Executive summary

- Source completeness: 21/21 PASS.
- Korean translation quality: 21/21 PASS, average score 99.8/100, minimum score 96.6/100.
- Visual rendering: 100.0% (553/553) of PDF Figure/Table items are present as renderable base64 `<img>` tags.
- Table reconstruction: 35.6% (103/289) of PDF Tables were safely reconstructed as HTML tables.
- Source-image toggle for rebuilt tables: 100.0% (103/103) of rebuilt tables have a source image button.
- Enrichment critical shortages: none.

## Main table

| Week | Complete | Korean quality | Quality score | Visual img | Table HTML | Source button | Enrichment review |
| --- | --- | --- | ---: | ---: | ---: | ---: | --- |
| w2 | PASS | PASS | 100.0 | 100.0% | 33.3% | 100.0% | formula, one-line |
| w3 | PASS | PASS | 100.0 | 100.0% | 50.0% | 100.0% | explain |
| w4 | PASS | PASS | 100.0 | 100.0% | 12.5% | 100.0% | explain, one-line |
| w5 | PASS | PASS | 100.0 | 100.0% | 0.0% | N/A | formula, one-line |
| w6 | PASS | PASS | 100.0 | 100.0% | 0.0% | N/A | formula, one-line |
| w7 | PASS | PASS | 100.0 | 100.0% | 62.9% | 100.0% | one-line |
| w8 | PASS | PASS | 100.0 | 100.0% | 88.9% | 100.0% | ok |
| w9 | PASS | PASS | 100.0 | 100.0% | 42.9% | 100.0% | formula |
| w10 | PASS | PASS | 100.0 | 100.0% | 71.4% | 100.0% | formula |
| w11 | PASS | PASS | 100.0 | 100.0% | 100.0% | 100.0% | ok |
| w12 | PASS | PASS | 100.0 | 100.0% | 0.0% | N/A | formula, one-line |
| w13 | PASS | PASS | 100.0 | 100.0% | 36.7% | 100.0% | formula |
| w14 | PASS | PASS | 100.0 | 100.0% | 3.1% | 100.0% | formula, explain, one-line |
| w15 | PASS | PASS | 100.0 | 100.0% | 20.0% | 100.0% | formula, explain |
| w16 | PASS | PASS | 100.0 | 100.0% | 0.0% | N/A | formula, explain |
| w17 | PASS | PASS | 100.0 | 100.0% | 70.0% | 100.0% | formula, explain |
| w18 | PASS | PASS | 96.6 | 100.0% | 0.0% | N/A | formula |
| w19 | PASS | PASS | 100.0 | 100.0% | 25.0% | 100.0% | formula, explain |
| w20 | PASS | PASS | 100.0 | 100.0% | 94.4% | 100.0% | formula, explain, one-line |
| w21 | PASS | PASS | 100.0 | 100.0% | 0.0% | N/A | one-line |
| w22 | PASS | PASS | 100.0 | 100.0% | 11.1% | 100.0% | formula, explain |

## Notes

- Completeness checks whether original PDF text is covered by the translation mapping. It does not by itself judge Korean readability.
- Korean quality is heuristic: it checks readable Korean density, broken-encoding signs, empty translation blocks, and English leakage.
- Table HTML reconstruction is intentionally conservative. Complex image-like PDF tables remain as source images rather than being converted into unreliable tables.
- Enrichment review means a week is below the `w1-w7` baseline on at least one of formula, explanation, or one-line-summary density. It is not a translation failure.

## Source reports

- `translation_completeness_w2_w22_report.md`
- `translation_quality_w2_w22_report.md`
- `w2_w22_enrichment_quality_report.md`
- `w2_w22_visible_visuals_report.md`
- `w2_w22_image_table_quality_report.md`
- `w2_w22_inline_visuals_report.md`
