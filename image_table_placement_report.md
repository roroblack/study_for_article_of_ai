# 이미지 배치 · 표 변환 검수 리포트

> 작업일: 2026-05-31 | 워크스페이스: `c:\_proj\study_for_article_of_ai`
> 대상: w2~w22 `01_한글번역.html`

## 1. 배경

`01_한글번역.html`의 PDF 원문 그림·표 이미지가 본문 정위치를 찾지 못해 하단
`<section class="pdf-inline-visuals-missing">`("원문 그림·표 모음")에 몰려 있던 문제를
해소했다. 사용자 요청: ① 해당 섹션을 없애고 모든 자료를 본문 알맞은 위치에 배치,
② 이미지 표 중 단순 수치표를 HTML 표로 변환하고 엉망인 변환을 수정·검수, ③ GUIDE 반영.

## 2. 이미지 본문 배치 (작업 1)

도구 `summary_tools/place_images.py` 신설.
- `--describe wN`: 잔류 이미지(key/kind/number/page/caption)와 본문 anchor(섹션 id+heading)를 base64 없이 JSON으로 출력
- `--add-ids wN`: 본문 heading에 `id`가 없는 폴더(w14 등)에 `sec-N` id를 비파괴 주입
- `--apply wN map.json`: 각 이미지를 지정 anchor로 이동 후 덤프 섹션 제거. base64는 figure 단위로만 이동(파싱·수정 없음)

다중 논문 폴더(w7·w14·w16)는 그림/표 번호가 충돌하므로 figcaption의 PDF 파일명 토큰을
key 접두로 붙여 논문별로 구분 배치.

### 결과 — 전 폴더 "원문 그림·표 모음" 섹션 제거 완료

| 폴더 | 배치 이미지 수 | 덤프 섹션 | 비고 |
| --- | ---: | --- | --- |
| w2 | 3 | 제거 | |
| w4 | 7 | 제거 | |
| w5 | 34 | 제거 | |
| w6 | 32 | 제거 | 부록 자료 다수 |
| w7 | 54 | 제거 | CLIP/BLIP 2논문 구분 |
| w8 | 6 | 제거 | |
| w10 | 4 | 제거 | |
| w11 | 18 | 제거 | |
| w12 | 48 | 제거 | |
| w13 | 18 | 제거 | |
| w14 | 32 | 제거 | heading id 주입 후 배치 |
| w15 | 8 | 제거 | |
| w16 | 18 | 제거 | DPO/GA 2논문 구분 |
| w17 | 11 | 제거 | |
| w19 | 9 | 제거 | |
| w20 | 26 | 제거 | |
| w21 | 3 | 제거 | |
| w22 | 15 | 제거 | |

- w3·w9·w18은 이전 단계에서 이미 본문 참조 위치로 배치 완료(잔류 섹션 없음).
- **검증**: 21개 폴더 전부 `pdf-inline-visuals-missing` 섹션 0개, `<img>` 개수 = `data:image` 개수(이미지 무손실), 총 **553개 이미지 보존**.

## 3. 단순 표 → HTML 표 변환 및 수정 (작업 2)

이미지 수치표를 `extracted.txt` 근거로 HTML `<table>`(`div.html-table-converted` 래퍼)로
재구성하고, 원본 이미지는 `<details class="ht-orig">`로 접어 보존.

### 변환 표 검수 (헤더 칸수 = 본문 칸수 일치 여부)

| 폴더 | 변환 표 | 상태 |
| --- | --- | --- |
| w2 | 표 1, 2 | ✅ 정상 |
| w3 | 표 1, 2, 4 | ✅ 정상(표 2는 2단 헤더 colspan) |
| w4 | 표 1, 2, 3, 4, 6, 7, 8 | ✅ 정상 |
| w9 | 표 1, 2, 4, 5, 6, 7 | ✅ **표 1 수정 완료**(나머지 정상) |
| w10 | 표 1, 2 | ✅ 정상 |
| w17 | 표 1, 3, 4, 5 | ✅ 정상 |
| w21 | 표 1, 2 | ✅ 정상 |

### 발견·수정한 결함

- **w9 표 1(오픈 도메인 QA)**: 헤더 2칸 vs 본문 6칸으로 컬럼이 어긋나 있었음. `rowspan`으로
  묶인 "구분(Closed/Open Book)" 열 때문에 본문 행이 짧아진 것이 원인. rowspan을 풀어 모든 행을
  7칸으로 균일화하고 원문(extracted.txt) 수치와 대조해 재구성.
- 그 외 폴더의 변환 표는 전수 점검 결과 헤더/본문 칸수 일치(2단 헤더는 colspan으로 정상 처리).

복잡한 다단 헤더·서술형·다이어그램성 표는 변환하지 않고 원본 이미지를 유지(과변환 방지).

## 4. 무결성 보장

모든 작업은 번역 토글 자산을 보존하도록 설계.
- `class="tr" data-tr` 요소, `<script id="originals-data">` JSON, `noise-folding` 스크립트, base64 이미지는 일절 미수정.
- **번역 완전성 검수: w1~w22 22/22 PASS, 실패 0개** (작업 후 재확인).

## 5. 재현

```bash
python summary_tools/place_images.py --describe wN          # 진단
python summary_tools/place_images.py --add-ids wN           # heading id 주입(필요 시)
python summary_tools/place_images.py --apply wN map.json    # 배치 + 섹션 제거
python summary_tools/audit_translation_completeness.py      # 무결성 재검수
```

검수 일시: 2026-05-31
