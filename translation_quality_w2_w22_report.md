# w2-w22 Korean translation quality report

Scope: `w2` through `w22`, `01_*.html` translation text only.

Checks:
- Korean readability proxy: Hangul character ratio in translated blocks
- Mojibake proxy: replacement characters, compatibility ideographs, and common broken-encoding markers
- English leakage proxy: Latin technical tokens in translated blocks
- Structure proxy: empty `.tr` translation blocks and average translated block length

Overall: 21/21 PASS, average score 99.8/100

| Week | Verdict | Score | Blocks | Empty | Hangul ratio | Mojibake/10k | English token ratio | Avg chars/block | Notes |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| w2 | PASS | 100.0 | 36 | 0 | 54.5% | 0.00 | 11.8% | 208.0 | readability metrics look healthy |
| w3 | PASS | 100.0 | 40 | 0 | 59.5% | 0.00 | 7.3% | 180.8 | readability metrics look healthy |
| w4 | PASS | 100.0 | 38 | 0 | 53.0% | 0.00 | 13.0% | 296.8 | readability metrics look healthy |
| w5 | PASS | 100.0 | 34 | 0 | 58.1% | 0.00 | 8.5% | 354.8 | readability metrics look healthy |
| w6 | PASS | 100.0 | 32 | 0 | 54.2% | 0.00 | 12.9% | 343.7 | readability metrics look healthy |
| w7 | PASS | 100.0 | 28 | 0 | 55.0% | 0.00 | 12.3% | 455.9 | readability metrics look healthy |
| w8 | PASS | 100.0 | 79 | 0 | 57.6% | 0.00 | 8.8% | 238.2 | readability metrics look healthy |
| w9 | PASS | 100.0 | 99 | 0 | 55.6% | 0.00 | 10.9% | 181.1 | readability metrics look healthy |
| w10 | PASS | 100.0 | 55 | 0 | 55.5% | 0.00 | 9.7% | 302.8 | readability metrics look healthy |
| w11 | PASS | 100.0 | 76 | 0 | 46.4% | 0.00 | 15.9% | 183.5 | readability metrics look healthy |
| w12 | PASS | 100.0 | 71 | 0 | 53.8% | 0.00 | 10.5% | 245.3 | readability metrics look healthy |
| w13 | PASS | 100.0 | 80 | 0 | 56.7% | 0.00 | 9.0% | 268.0 | readability metrics look healthy |
| w14 | PASS | 100.0 | 70 | 0 | 57.5% | 0.00 | 9.6% | 119.5 | readability metrics look healthy |
| w15 | PASS | 100.0 | 74 | 0 | 55.4% | 0.00 | 10.5% | 226.1 | readability metrics look healthy |
| w16 | PASS | 100.0 | 104 | 0 | 59.0% | 0.00 | 9.1% | 224.2 | readability metrics look healthy |
| w17 | PASS | 100.0 | 25 | 0 | 55.9% | 0.00 | 11.1% | 251.7 | readability metrics look healthy |
| w18 | PASS | 96.6 | 97 | 0 | 42.1% | 0.00 | 21.2% | 299.7 | Korean ratio low |
| w19 | PASS | 100.0 | 121 | 0 | 51.2% | 0.00 | 12.4% | 243.3 | readability metrics look healthy |
| w20 | PASS | 100.0 | 20 | 0 | 62.6% | 0.00 | 7.2% | 164.0 | readability metrics look healthy |
| w21 | PASS | 100.0 | 42 | 0 | 57.0% | 0.00 | 8.6% | 191.9 | readability metrics look healthy |
| w22 | PASS | 100.0 | 37 | 0 | 52.6% | 0.00 | 14.6% | 194.9 | readability metrics look healthy |

## Interpretation

- PASS means the translated Korean text is structurally present and shows no strong encoding/readability warning by these heuristics.
- REVIEW means the file is probably usable but has measurable risk, usually because technical English terms are dense or mojibake-like characters appear.
- This report does not prove semantic faithfulness sentence by sentence; it complements the completeness report, which checks source coverage.
