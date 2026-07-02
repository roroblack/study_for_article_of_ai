# 📚 PDF 논문 분석 작업 가이드라인 (GUIDE.md)

> 이 파일은 PDF 논문을 분석하고 HTML 결과물을 생성하는 작업의 표준 절차와 규칙을 정의합니다.  
> 향후 모든 PDF 분석 작업 시 이 가이드라인을 참조하십시오.

---

## 1. 작업 개요

### 1.1 목표
PDF 학술 논문을 분석하여 다음 4가지 결과물을 HTML 파일로 생성합니다:

| 파일명 | 설명 | 비고 |
|--------|------|------|
| `00_계획서.html` | 작업 전체 계획서 | 작업 시작 전 먼저 생성 |
| `01_한글번역.html` | 논문 전체 한글 번역 + 전문용어·수식 해설 | MathJax 사용 |
| `02_분석리포트.html` | 논문 심층 분석 리포트 | 비판적 관점 포함 |
| `03_핵심요약.html` | 1페이지 치트시트 / 인포그래픽 요약 | 시각화 중심 |

### 1.2 저장 위치
- **모든 HTML 파일**: PDF 원본 파일이 있는 폴더에 저장
- **GUIDE.md**: 워크스페이스 루트에 저장

---

## 2. 작업 순서 (표준 워크플로우)

```
Step 1. PDF 텍스트 추출
   ↓
Step 2. 계획서 작성 (00_계획서.html)
   ↓
Step 3. 한글 번역 생성 (01_한글번역.html)
   ↓
Step 4. 분석 리포트 생성 (02_분석리포트.html)
   ↓
Step 5. 핵심 요약 생성 (03_핵심요약.html)
   ↓
Step 6. 자체 평가 3회 반복 → 개선
   ↓
Step 7. GUIDE.md 업데이트
```

---

## 3. PDF 텍스트 추출 방법

### 3.1 필요 라이브러리
```bash
pip install pdfplumber
```

### 3.2 추출 스크립트
```python
import pdfplumber

def extract_pdf_text(pdf_path, output_path=None):
    """PDF에서 텍스트를 추출합니다."""
    with pdfplumber.open(pdf_path) as pdf:
        print(f"총 페이지: {len(pdf.pages)}")
        full_text = ""
        for i, page in enumerate(pdf.pages):
            text = page.extract_text()
            if text:
                full_text += f"[PAGE {i+1}]\n{text}\n\n"
    
    if output_path:
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(full_text)
    
    return full_text

# 사용 예시
text = extract_pdf_text(
    r"c:\_proj\study_for_article_of_ai\w1\paper.pdf",
    r"c:\_proj\study_for_article_of_ai\w1\extracted_text.txt"
)
```

### 3.3 주의사항
- 수식이나 그림은 PDF 텍스트 추출로는 불완전하게 추출됨 (CID 코드 등 오류)
- 수식은 원문 맥락을 참고하여 LaTeX 형태로 재구성 필요
- 2단 레이아웃(two-column) 논문은 텍스트 순서가 혼재될 수 있음

---

## 4. HTML 파일 작성 규칙

### 4.0 변경 범위 원칙 (필수)
- **사용자가 지시하지 않은 UI는 절대 건드리지 않는다.** 버튼 위치·크기·색상·레이아웃·폰트 등 기존 요소는 명시적 요청이 없으면 그대로 둔다. 한 가지를 고치다가 다른 UI를 "겸사겸사" 옮기거나 다시 디자인하지 않는다.
- 특히 **`.toggle-controls`(모든 원문 펼치기/접기) 버튼은 w4와 동일한 우하단 고정 위치를 유지**한다(§4.2 참고). 작업 중 실수로 위치가 바뀌면 즉시 w4 기준으로 되돌린다.
- 스크립트로 CSS를 치환할 때 **중복 규칙이 생기지 않도록** 확인한다(같은 셀렉터가 둘 이상이면 마지막 것이 적용되어 의도치 않게 위치가 바뀔 수 있음).

### 4.1 공통 필수 요소
```html
<!DOCTYPE html>
<html lang="ko">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <!-- MathJax (수식 렌더링 필수) -->
  <script>
  MathJax = {
    tex: { inlineMath: [['$', '$'], ['\\(', '\\)']], displayMath: [['$$', '$$']] }
  };
  </script>
  <script src="https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-mml-chtml.js"></script>
</head>
```

### 4.2 파일별 역할 구분

#### 00_계획서.html
- 작업 전체 구조와 계획 명시
- 전문용어 처리 기준 표 포함
- 자체 평가 기준 명시
- 산출물 목록과 일정

#### 01_한글번역.html (번역 파일)

> ### ✅✅ 01/완역 필수 기능 체크리스트 (하나도 빠지면 안 됨 — 완료 전 반드시 개수 대조)
> w4/01을 **표준 정본**으로 삼는다. w4/01과 아래 요소를 **1:1 개수 대조**해 누락 0을 확인한 뒤에만 완료 보고한다. 완역본(전체 완역)도 **동일하게 전부** 갖춘다(요약본과 포맷이 같아야 함).
>
> | # | 필수 기능 | 마커(개수 확인용) | 도구 |
> |---|-----------|-------------------|------|
> | 1 | **📌 한 줄 요약(tagline)** hero에 | `class="tagline"` = 1 | `add_w4_format.py --config` |
> | 2 | **💡 사용법(howto)** hero에 | `class="howto"` ≥1 (또는 usage-banner) | 스캐폴드/config |
> | 3 | **nav 섹션 앵커** | `<a href="#sec-` 또는 `#abstract` 등 | `add_w4_format --rebuild-nav` |
> | 4 | **📖 이 파트 요약(part-summary)** 절마다 | `class="part-summary"` = 절 수 | `add_w4_format.py --config` |
> | 5 | **쉬운 설명(easy-box)·용어(term-box)·수식(formula-box)** | 각 클래스 | 본문 작성 시 |
> | 6 | **그림·표(pdf-inline-visual) — 정밀 크롭** | `class="pdf-inline-visual` = 그림수 | `crop_visuals_v2.py`(전면캡처 금지) |
> | 7 | **클릭→원문 아래 펼침** | `class="tr"` + `orig-hidden`/`originals-data` | 스캐폴드/토글 JS |
> | 8 | **호버 오버레이 = 원문 + 쉬운 풀이** ★핵심★ | `id="tr-overlay"` + `id="explains-data"` | `add_overlay_features.py --explains` |
> | 9 | **오버레이 스크롤 가능 + 우하단 끄기 토글** | `pointer-events:auto`, `ov-toggle-btn` | `add_overlay_features.py` |
> | 10 | **이미지 클릭 확대 라이트박스** | `id="img-lightbox"` | `add_overlay_features.py` |
> | 11 | **ref-link(그림/표 참조 클릭→점프+돌아가기+미리보기)** | `class="ref-link"` + `id="vis-preview"` | `add_reflinks.py` |
> | 12 | **explains-data(쉬운 풀이) — 모든 문단** (완역 포함) | `id="explains-data"` 키 = data-tr 키 | 에이전트 생성 후 주입 |
> | 13 | **MathJax + 수식 이스케이프** | 수식 내 `<`/`>`→`&lt;`/`&gt;`, 리터럴 `$`→`&#36;` | — |
>
> **★핵심 주의(반복 실수)★**
> - **오버레이 한 줄 요약(쉬운 풀이) 절대 누락 금지.** 완역본도 `explains-data` 넣어 오버레이에 원문+풀이 둘 다 뜨게 한다(문단마다 `data-tr="fN"` 부여 → 병렬 에이전트로 문단별 1문장 풀이 생성 → 주입). 참고문헌·데이터셋 예시 나열 문단은 풀이 생략 가능.
> - **explains-data 스크립트는 overlay-features-js보다 앞**에 있어야 런타임에 읽힌다(뒤에 있으면 null → 풀이 안 뜸).
> - **originals-data는 문단과 실제 1:1**이어야 한다. `fix_translations.py`가 순차 청크로 덮어쓴 잔재면 문단↔원문이 어긋난다(예: intro 문단에 산술표 원문) → 에이전트로 실제 원문 재매핑.
> - **그림 정밀 크롭**: 전면 페이지 캡처 금지. `crop_visuals_v2.py`로 그림/표 본체만. figcaption 페이지번호가 틀리면 PDF에서 'Figure N:'/'Table N:' 실측 페이지로 교정. 크롭 후 `unnest_figures.py`로 figure 중첩 제거.
>
> **재사용 도구 파이프라인 (wN/01 표준화 순서)**
> ```
> (원문 재매핑·pdf-easy 실제 해설·수식 이스케이프) → crop_visuals_v2 → unnest_figures
>   → add_overlay_features.py wN/01.html --explains ez.json   (오버레이+풀이+라이트박스)
>   → add_w4_format.py wN/01.html --config w4cfg.json          (tagline+part-summary[+nav])
>   → add_reflinks.py wN/01.html                                (참조링크)
> 완역본: (병렬 에이전트 번역→조립) → enrich_full_translation.py --config (그림·박스 주입)
>   → add_w4_format(--rebuild-nav) → add_overlay_features → add_reflinks → explains-data 주입(overlay-js 앞)
> ```
> **완료 전 검증(필수)**: ①`class="tagline|part-summary|easy-box|term-box|formula-box|pdf-inline-visual|ref-link"` + `id="tr-overlay|img-lightbox|explains-data"` 개수를 w4/01과 대조 ②태그 균형(`<figure>/<div>/<p>` open==close, figure 중첩 0) ③`$$`/lone-`$` 짝수 + 수식 내 `<>` 0 ④**헤드리스 Chrome 렌더 스크린샷**으로 hero 한줄요약·파트요약·그림·수식·오버레이(원문+풀이) 실제 표시 확인(`chrome --headless=new --screenshot=out.png --window-size=1300,5000 "file:///..."`, PIL crop).

- **원문 인용 박스**: 각 섹션 시작 전 원문 문장 표시 (대표 문장)
- **쉬운 설명 박스**: 초등학생도 이해할 수 있는 비유/설명 (필수)
- **전문용어 해설 박스**: 원어 + 한글 병기 + 정의
- **수식 박스**: LaTeX 수식 + 기호 설명 + 직관적 의미
- **네비게이션**: 섹션별 앵커 링크
- **원문 인용 스타일**: `background:#f1f5f9; border-left: 4px solid #94a3b8;`
- **🔑 원문 토글 기능 (필수)**: 모든 번역된 본문 문단(`<p>` 또는 결론 `<li>`)은 클릭 시 해당 부분의 영어 원문을 토글 표시할 수 있어야 한다.
  - 번역 요소에 `class="tr" data-tr="ID"` 부여
  - 페이지 하단에 `<script type="application/json" id="originals-data">` 로 원문 매핑 삽입
  - JS가 클릭 시 번역 요소 바로 아래에 `.orig-hidden` div를 토글
  - **무결성 규칙**: 모든 `data-tr` 원문 스니펫을 순서대로 이어붙이면 원본 PDF의 본문(초록~결론)을 빠짐없이 재구성할 수 있어야 한다. 누락/중복 금지.
  - 표(Table)와 그림(Figure) 캡션, 수식 그 자체는 토글 대상에서 제외 (수식 박스의 본문 설명 단락은 포함)
  - **✅ 번역 완전성 검수 통과 조건 (필수)**: 작업 후 `audit_translation_completeness.py`로 검증하며 다음을 모두 만족해야 PASS이다.
    1. `data-tr`와 `originals-data` 키가 **1:1** 대응 (개수/이름 일치)
    2. `originals-data`를 이어붙인 영어 원문이 `*.extracted.txt` 본문 토큰의 **95% 이상**을 복원
    3. 추출 텍스트에 `References`(또는 `Bibliography`)가 있으면 `originals-data`에도 포함
    4. MathJax 포함
  - **추출 파일명 규칙**: PDF 추출본은 `<논문파일명>.extracted.txt`로 저장한다(구식 `extracted_text.txt`는 지양 — 검수/보정 도구가 `*.extracted.txt`를 우선 탐색).

- **🖼️ 원문 그림·표 이미지 (필수)**: PDF에서 추출한 그림/표 이미지는 다음 규칙을 따른다.
  - 각 이미지는 `<figure class="pdf-inline-visual" data-pdf-kind="Figure|Table" data-pdf-number="N">` 블록에 담고, 내부에 `data:image` base64 + `<figcaption>` + `<details class="pdf-caption">`(원문 캡션)을 둔다.
  - **본문 정위치 배치**: 이미지는 본문에서 그 그림/표를 **처음 언급하는 문단/섹션에 배치**한다. 자동 배치에 실패해 하단에 모아둔 경우, 아래 도구로 재배치한다.
    1. 우선 `relocate_images.py`로 본문 참조(`그림 N`/`Figure N`/`표 N`/`Table N`) 위치에 재배치(그림↔Figure, 표↔Table 번호 매칭).
    2. 본문이 그림/표 번호를 거의 인용하지 않는 폴더는 `place_images.py`로 처리: `--describe`로 잔류 이미지·섹션 anchor를 파악하고, 각 이미지를 내용상 맞는 섹션에 매핑해 `--apply`한다. 본문 heading에 `id`가 없으면 `--add-ids`로 먼저 주입한다.
  - **🚫 "원문 그림·표 모음" 잔류 섹션 금지 (필수)**: `<section class="pdf-inline-visuals-missing">`는 최종 산출물에 **남아 있으면 안 된다.** 모든 이미지는 본문에 배치되어야 하며, 작업 후 `--describe`로 `has_dump_section:false`를 확인한다. PDF 원본에 있으나 추출되지 않은 그림/표는 캡션 근거로 본문에 보강한다.
  - **단순 수치표는 HTML 표로 변환 (권장)**: 행/열이 명확한 수치표 이미지는 `extracted.txt` 근거로 `<table>`을 재구성하고, 원본 이미지는 `<details class="ht-orig">`로 접어 보존한다(`<div class="html-table-converted">` 래퍼 + `<p class="ht-cap">` 캡션). 복잡한 그래프/다이어그램 이미지는 변환하지 않는다.
    - **표 품질 필수 조건**: 헤더 행의 칸 수(=`colspan` 합)와 모든 본문 행의 칸 수가(rowspan/colspan 반영) **모두 같아야** 한다. 첫 칸은 보통 모델/방법 이름.
    - **2단(공백 포함) 수치표 주의**: PDF/extracted 텍스트는 표를 행 단위로 선형화하면서 **빈 칸을 통째로 생략**한다. 그대로 옮기면 값이 왼쪽으로 밀려 엉뚱한 열에 들어간다(예: Transformer Table 3의 (C) 그룹에서 `d_model=256/1024`가 `N` 열로, `N=4/8`이 라벨 열로 밀림). 반드시 **원본 PDF 이미지와 대조해 각 값이 어느 열인지 확인**하고, 비어야 하는 칸은 명시적으로 빈 `<td>`로 채워 정렬을 맞춘다. 작성 후 모든 행이 동일 열 수인지 자동 검증한다.
  - **주의**: base64 데이터는 절대 파싱·수정하지 말고 `<figure>` 블록 단위로만 이동한다. 이미지 개수(`<img>` = `data:image`)는 작업 전후 보존되어야 한다.
  - **✂️ 크롭 잘림 금지 (필수)**: PDF에서 그림/표를 잘라 base64로 넣을 때 **캡션 기준 고정 비율로 자르지 말 것.** 고정 band를 쓰면 실제 그림/표가 그 영역을 벗어나 윗부분·아랫부분이 잘린다. 작업 후 상/하 잘림 수를 확인한다(표/그림 본체가 온전해야 함).
  - **🎯 시각자료 본체만 추출 — 블록 세그먼트 방식 (필수, 2단·테두리 없는 표용)**: 잉크 밀도/고정 비율 방식은 2단 레이아웃의 **테두리 없는 표**에서 옆·아래 본문 텍스트를 함께 끌어온다(예: BERT의 표들). 정확히 시각자료 본체만 뽑으려면 **PyMuPDF 텍스트/이미지 블록 단위**로 경계를 잡는다:
    1. `Figure N:`/`Table N:` 캡션 블록과 그 **컬럼**(캡션 x-범위로 좌/우/전폭 판별)을 찾는다.
    2. 해당 컬럼의 블록들을 모아, 캡션에서 멀어지는 방향으로(표=위쪽, 그림=이미지/드로잉 쪽) 인접 블록을 누적한다.
    3. 누적을 멈추는 조건: **다른 캡션**을 만나거나, **본문 산문 단락**(높이 38pt+ & 숫자비율 0.12 미만 & 18단어 초과)을 만나거나, 큰 세로 공백(26pt+)을 만날 때.
    4. 컬럼 x-범위에 **엄격히 클립**해 옆 컬럼 텍스트를 배제하고, 캡션 rect를 항상 포함시켜 렌더한다.
    - 도구: `crop_visuals_v2.py` (`--dump <dir>`로 먼저 미리보기 후 실파일 적용). 표 본체의 모든 행 + 캡션이 들어오고 본문 텍스트는 섞이지 않아야 한다. 적용 전 `--dump`로 눈으로 확인하는 것을 권장.

- **🔇 원문 잡음 접기 (필수)**: 원문 토글로 표시되는 영어 원문 중 가독성이 낮은 잡음 구간(숫자·좌표 나열, 깨진 수식 조각, 비정상적으로 긴 무공백 토큰)은 `⊕ 원문 일부 더보기` 버튼(`<details class="nf-junk">`)으로 접어, 눌러야 펼쳐지게 한다.
  - 구현은 기존 토글 JS·`originals-data`를 **건드리지 않는** 후처리 방식(`add_noise_folding.py`가 주입하는 `id="noise-folding-enhancer"` 스크립트 + `MutationObserver`)으로 한다.
  - PDF 추출 원문은 띄어쓰기가 없을 수 있으나, **일반 산문은 접지 않고 명백한 잡음만** 접는다(과접기 금지).
  - **🔠 PDF 추출은 띄어쓰기를 보존할 것**: `pdfplumber`/구식 추출은 단어 사이 공백이 사라져 원문 가독성이 0이 된다. **PyMuPDF `page.get_text("text")`로 추출**하면 띄어쓰기가 보존된다. `*.extracted.txt`는 이 방식으로 만든다.

- **🖱 클릭 + 호버 2단 원문 보기 (필수)**: 번역 문단(`.tr`)은 **클릭**과 **마우스 호버** 두 동작을 모두 지원한다. 둘은 분리된 기능이다.
  - **클릭 = 원문 아래 펼치기(w4 방식)**: 문단을 클릭하면 바로 아래에 `.orig-hidden` 박스로 영어 원문이 펼쳐지고, 다시 클릭하면 접힌다. (드래그 선택 중에는 펼치지 않는다.)
  - **`📖 모든 원문 펼치기` / `📕 모두 접기` 버튼 = w4와 동일 고정 (변경 금지)**: `.toggle-controls`는 **화면 우하단**에 둔다. CSS는 w4와 픽셀 단위로 동일하게 유지한다: `position: fixed; right: 20px; bottom: 20px; display: flex; flex-direction: column; gap: 8px; z-index: 200;` (버튼은 `border-radius:24px`의 알약형). **사용자가 따로 지시하지 않는 한 이 버튼의 위치·스타일을 절대 옮기거나 바꾸지 않는다**(`left:` 등으로 좌측 이동 금지).
  - **호버 = 원문+풀이 오버레이**: 문단에 **마우스를 올리면** 팝업(`#tr-overlay`)에 **영어 원문 + 쉬운 풀이**가 나타나고, 벗어나면 사라진다. 오버레이는 `position:fixed` + `pointer-events:none`이며 JS가 호버된 요소의 `getBoundingClientRect()`로 위치를 잡는다. 다음 세부 규칙을 지킨다:
    - **위치 = 해당 문단의 하단**(문단 왼쪽 끝에 정렬). 위/아래 판단은 **뷰포트 고정값이 아니라 오버레이의 실제 높이(`offsetHeight`)와 양쪽 가용 공간(`spaceBelow`/`spaceAbove`)을 비교**해서 정한다. 아래에 다 들어가면 아래, 아니면 위. **둘 다 부족하면 더 넓은 쪽을 고르고 그 쪽 가용 공간만큼 `max-height`를 잡아 내부 스크롤**시킨다 — 어느 경우에도 다음(또는 이전) 번역 문단을 덮지 않아야 한다. (고정 임계값 `vh - r.bottom >= 120` 같은 방식은 오버레이 실제 높이를 무시해 문단을 덮으므로 금지.)
    - **가로 폭은 해당 번역 문단의 폭에 맞춘다**(`ov.style.width = 문단 width`). 임의 고정폭(680px 등)으로 잡지 않는다.
    - **스크롤바는 필요할 때만**: `overflow-y:auto`(`scroll` 아님). 내용이 `max-height`를 넘을 때만 스크롤바가 나타나고, 짧으면 안 보인다.
    - **클릭으로 펼쳐진(active) 문단에서는 호버 오버레이를 띄우지 않는다**(원문이 이미 아래에 펼쳐져 있으므로 중복·가림 방지). 호버 중 클릭하면 오버레이를 즉시 숨긴다.
    - 오버레이에 **"원문 & 쉬운 풀이" 같은 헤더 문구나 "마우스 올림" 같은 안내 칩을 넣지 않는다**(공간 절약). 상단 그라데이션 액센트 바 + 원문/풀이 두 패널만 둔다.
  - **호버 힌트는 문단 바깥에 + 호버 때만**: 힌트 칩(`.tr::after`)은 **번역 문단 텍스트 위에 겹치지 않도록 문단 바깥(오른쪽 여백)**에 띄운다(`right:-2px; transform:translate(100%,-50%)`). 문단 내부에 절대 겹쳐 놓지 않는다. **`.tr:hover`일 때만 표시하고, 클릭으로 펼쳐진 `.tr.active` 상태에서는 숨긴다**(`.tr.active::after { opacity:0 }`).
  - 원문 매핑은 `originals-data`, 풀이 매핑은 별도 `<script type="application/json" id="explains-data">`(data-tr와 1:1)에 둔다.
  - **🟣 쉬운 풀이는 모든 번역 문단에 (필수)**: `explains-data`는 **모든 `data-tr` 문단에 빈 문자열 없이** 채운다. 수식·논리·원리가 있는 문단은 직관적으로 풀어 설명하고, 단순 사실 전달 문단도 "이 문단이 말하는 핵심"을 2~3문장으로 짚는다. 호버 오버레이는 항상 원문 + 쉬운 풀이 두 패널을 함께 보여준다(풀이가 비어 패널이 사라지는 일이 없어야 함).

- **📊 HTML 표 가독성 (필수)**: 단순 수치표를 `data-table`로 재구성할 때 원본 표의 **그룹 구분선을 살린다.** 의미가 다른 행 그룹(예: 기존 모델 vs BERT 계열) 사이 경계 행에 강조 테두리(`tr.grp-div { border-top: 2.5px solid … }`)를 준다. 모델명의 아래첨자(예: BERT<sub>BASE</sub>/BERT<sub>LARGE</sub>)는 `<sub>`로 작게 표기한다(`table.data-table sub { font-size:0.72em }`).

- **📐 표 원본 충실도 (필수, 표를 만들 때마다 원본 PDF 표와 1:1 대조)**: HTML 표는 "값만 옮기면 되는 것"이 아니라 **원본 표의 시각 구조를 그대로 재현**해야 한다. 사용자가 매번 손으로 고치게 하지 말 것. 표 작성/수정 시 아래를 모두 점검한다.
  1. **최고 성능 값 강조(`<b>`)**: 원본이 열별 최고값(보통 BERT/제안기법 행)을 **굵게** 표시하면 HTML에서도 해당 `<td>`를 `<b>…</b>`로 강조한다. 어떤 행/열이 굵은지는 **원본 이미지로 확인**(자의적으로 BERT 전체를 굵게 처리하지 말 것).
  2. **다단계(그룹) 헤더 보존**: 원본 헤더가 2줄 구조면(예: 표6 `Hyperparams`/`LM (ppl)`/`Dev Set Accuracy` 위에 #L·#H·#A·MNLI-m… , 표5 `Dev Set`가 지표 열 위) `colspan`/`rowspan`으로 상단 그룹 헤더 행을 만든다. 단일 열은 `rowspan="2"`로 두 줄을 관통시킨다.
  3. **세로(행 그룹) 라벨 열 보존**: 리더보드형 표(SQuAD 등)에 `Top Leaderboard Systems` / `Published` / `Ours` 같은 **왼쪽 세로 묶음 열**이 있으면, 각 그룹 첫 행에 `<td rowspan="N" class="grp-col">`로 라벨 셀을 넣는다(`grp-col` CSS: 청록 배경·굵게). 헤더 행에는 빈 `<th>`를 하나 추가해 열 수를 맞춘다. 같은 구조의 표가 여러 개면(표2·표3) **모두 동일하게** 적용한다.
  4. **부속 헤더 행도 헤더로 취급**: 데이터 행이 아니라 메타정보인 행(예: 표1의 `(train size) 392k …`)은 `<thead>` 안에 `<th>` 셀로 넣어 본 헤더와 같은 스타일로 보이게 한다.
  5. **그룹 구분선은 원본 줄 수만큼**: 한 표에 구분선을 무조건 하나만 두지 말고, 원본에 그룹 경계가 여러 개면(예: 표7 = 발표시스템 / Fine-tuning / Feature-based 3구획) 경계마다 `tr.grp-div`를 준다.
  6. **값의 열 위치 재확인**: §위 "2단(공백 포함) 수치표 주의"와 함께, 빈 칸이 생략돼 값이 엉뚱한 열로 밀리지 않았는지 **원본 이미지와 대조**한다.
  - 작업 후 모든 행의 칸 수(rowspan/colspan 반영)가 헤더 칸 수와 일치하는지 검증한다. **사용자가 "내가 직접 수정한다"고 한 부분(강조·값 위치 등)은 손대지 말되, 같은 유형의 작업을 앞으로는 위 규칙대로 미리 반영**한다.

- **🔗 시각자료 상호작용 (필수)**: 본문의 표·그림 앵커 링크(`a.ref-link`)와 시각자료(`.visual-wrap`)에 다음 3기능을 둔다. 재현 도구: `add_visual_features.py`(멱등 주입).
  - **돌아가기 버튼**: 앵커 링크를 클릭해 표·그림으로 점프하면, 그 자료의 **위/아래 중 공간이 넓은 쪽**에 `↩ 읽던 곳으로 돌아가기` 버튼(`.back-to-text`)을 띄운다. 누르면 링크가 있던 문단으로 스크롤 복귀 + 잠깐 강조(`return-flash`). 다음 점프 시 이전 버튼은 제거.
  - **링크 호버 미리보기**: 앵커 링크에 마우스를 올리면 **문단 오버레이 대신** 그 표·그림 이미지를 작은 미리보기(`#vis-preview`, `pointer-events:none`)로 보여준다. 링크 미리보기 중에는 문단 호버 오버레이를 억제한다.
  - **이미지 클릭 확대**: `.visual-wrap img`는 `cursor:zoom-in`이며 클릭하면 전체화면 라이트박스(`#img-lightbox`)로 확대. 라이트박스/ESC로 닫는다.
  - **무결성**: 커버리지 수치를 맞추려고 원문을 순차 청크로 덮어쓰면 문단↔원문 대응이 깨진다(절대 금지). **각 문단의 원문은 그 문단의 실제 영어 문장**이어야 한다. 검수 커버리지는 본문 산문 기준으로 판단하고, 참고문헌·캡션·수식·저자정보는 분모에서 제외해 해석한다.

- **🔗 시각자료 상호 참조 링크 (필수)**: 본문에 "Table N / 표 N / Figure N / 그림 N"이 나오면 **그 글자를 해당 표·그림으로 이동하는 앵커 링크**(`<a class="ref-link" href="#tbl-N">`)로 만든다. 표/그림 블록에는 `id="tbl-N"`/`id="fig-N"`를 부여한다. 이미지·그래프 등 모든 시각화 자료에 공통 적용.
  - 주의: 앵커 링크 정규식의 lookbehind는 ASCII 문자/숫자만 차단한다(한글 조사·괄호 뒤의 "Table 1"도 링크되어야 하므로 `\w` 사용 금지).

- **🖼️ 시각자료 해설 확장 + 원본 이미지 보기**: 각 표/그림에는 쉬운 설명을 두되, 자세한 해설은 `<details>`로 **클릭 시 더 펼쳐지게** 한다. 원본 PDF 이미지도 `<details><summary>원문 이미지 보기</summary>...</details>`로 항상 접근 가능해야 한다(이 `<details>`가 실제 토글되는지 브라우저에서 확인).

- **📚 참고문헌 완전 포함 + 하이퍼링크**: 참고문헌은 PDF 원본의 **전체 개수를 빠짐없이** 싣는다(추출 중 잘리면 PyMuPDF로 References 섹션을 재파싱). 각 항목에 웹 검색 링크(예: Google Scholar 검색 URL)를 단다. 존재하지 않는 DOI/URL을 지어내지 말고, 제목·저자 기반 검색 링크를 사용한다.

#### 02_분석리포트.html (분석 파일)
- **연구 배경**: 기존 연구 한계와 문제 제기
- **논문 구조 다이어그램**: 시각적 구조 표현
- **방법론 상세 분석**: 수식의 의미와 직관적 설명
- **실험 비교표**: 성능 수치 시각화
- **강점/한계 분석**: pros/cons 형식
- **영향력 타임라인**: 후속 연구에 미친 영향
- **비판적 평가**: 객관적 시각에서의 평가

#### 03_핵심요약.html (치트시트)
- **다크 테마** 사용 (가독성 높은 정보 밀도)
- **핵심 통계 카드**: 숫자 중심 시각화
- **수식 카드**: 6개 핵심 수식 한눈에 보기
- **성능 바 차트**: CSS로 구현
- **벡터 산술 예시**: 직관적 시각화
- **용어 초간략 표**: 핵심 개념만 정리
- **학습 파이프라인**: 전체 흐름 다이어그램

---

## 5. 전문용어 처리 기준

### 5.1 처리 원칙
1. **원어 + 한글 병기**: `Skip-gram (스킵-그램)` 형식
2. **최초 등장 시**: 반드시 용어 해설 박스 추가
3. **이후 등장**: 한글 표기 또는 원어 그대로 사용
4. **해설 수준**: 고등학생 이상이 이해할 수 있는 수준, 비유 활용

### 5.2 주요 NLP 용어 한글 표기 기준

| 원어 | 한글 표기 | 비고 |
|------|-----------|------|
| Word Embedding | 단어 임베딩 | embedding 표기도 허용 |
| Distributed Representation | 분산 표현 | |
| Skip-gram | 스킵-그램 | |
| Continuous Bag of Words | 연속 단어 묶음 / CBOW | |
| Hierarchical Softmax | 계층적 소프트맥스 | |
| Negative Sampling | 네거티브 샘플링 | |
| Noise Contrastive Estimation | 노이즈 대조 추정 | NCE로 약칭 |
| Subsampling | 서브샘플링 / 하위 표집 | |
| Vocabulary | 어휘 (사전) | |
| Corpus | 말뭉치 | corpus 그대로도 허용 |
| Cosine Similarity | 코사인 유사도 | |
| PCA | 주성분 분석 | |
| Huffman Tree | 허프만 트리 | |
| Sigmoid | 시그모이드 | |
| Softmax | 소프트맥스 | |
| Dot Product | 내적 (점곱) | |
| Analogy | 유추 | |
| Training Objective | 학습 목표 (목적함수) | |
| Context Window | 문맥 창 | |
| Out-of-Vocabulary (OOV) | 미등록 단어 | |

---

## 6. 수식 처리 기준

### 6.1 수식 표현 형식
```html
<div class="formula-box">
  <div class="formula-title">📐 수식 N - 수식 이름</div>
  <div class="formula-content">
    $$수식 (LaTeX)$$
  </div>
  <div class="formula-explain">
    <div class="fe-title">각 기호(변수) 설명:</div>
    <ul>
      <li>$기호$: 의미 설명</li>
    </ul>
  </div>
  <div class="formula-simple">
    💡 직관적 설명 (비전문가용)
  </div>
</div>
```

### 6.2 필수 해설 수준
- **기호 정의**: 모든 변수/기호의 의미 명시
- **직관적 설명**: 수식의 "말하고자 하는 바"를 일상 언어로
- **비유 설명**: 초등학생도 이해할 수 있는 예시나 비유 (별도 박스)
- **예시 계산**: 가능하면 구체적인 숫자 예시 포함

### 6.3 MathJax 권장 LaTeX 패턴
```
인라인 수식: $수식$
디스플레이 수식: $$수식$$
분수: \frac{분자}{분모}
합계: \sum_{아래}^{위} 
곱셈: \prod_{아래}^{위}
행렬: \begin{pmatrix}...\end{pmatrix}
기댓값: \mathbb{E}[...]
로그: \log
시그모이드: \sigma(x) = \frac{1}{1+\exp(-x)}
arg max: \arg\max_{x}
```

---

## 7. 디자인 가이드

### 7.1 색상 테마 (파일별)

| 파일 | 주색상 | 배경 | 포인트 |
|------|--------|------|--------|
| 00_계획서 | #2b6cb0 (파랑) | #f0f4f8 | 흰색 카드 |
| 01_한글번역 | #0d9488 (청록) | #f7f9fc | 민트 포인트 |
| 02_분석리포트 | #7c3aed (보라) | #f8f5ff | 보라 포인트 |
| 03_핵심요약 | #4338ca (인디고) | #0f172a (다크) | 네온 색상 |

### 7.2 공통 CSS 클래스 패턴
```css
/* 쉬운 설명 박스 (초등학생 수준) */
.easy-box { background: #fffbeb; border: 1px solid #fde68a; border-radius: 8px; padding: 14px; }

/* 전문용어 해설 박스 */
.term-box { background: #f0fdfa; border: 1px solid #a7f3d0; border-radius: 8px; padding: 12px; }

/* 원문 인용 */
.original { background: #f1f5f9; border-left: 4px solid #94a3b8; padding: 10px 14px; font-style: italic; }

/* 수식 박스 */
.formula-box { background: #f8faff; border: 2px solid #bfdbfe; border-radius: 10px; padding: 20px; }
```

### 7.3 반응형 레이아웃
```css
@media (max-width: 768px) {
  .grid-2, .grid-3, .grid-4 { grid-template-columns: 1fr; }
}
```

---

## 8. 자체 평가 기준

### 8.1 평가 항목 (각 항목 5점 만점)

| 항목 | 평가 기준 | 가중치 |
|------|-----------|--------|
| ①번역 정확성 | 원문 의미를 충실하게 한국어로 전달 | 20% |
| ②완성도 | 논문의 모든 섹션(초록~참고문헌) 포함 | 20% |
| ③가독성 | 레이아웃, 색상, 구조의 명확성 | 15% |
| ④용어 해설 | 전문 용어마다 충분한 해설 제공 | 20% |
| ⑤수식 해설 | 모든 수식에 기호 설명 + 직관적 해설 | 15% |
| ⑥분석 깊이 | 비판적 시각과 역사적 맥락 포함 | 10% |

### 8.2 개선 사이클 (최소 3회)

| 회차 | 집중 항목 | 체크리스트 |
|------|-----------|-----------|
| 1차 | 내용 완전성 | [ ] 누락 섹션 없음 [ ] 번역 오류 수정 [ ] 수식 정확성 |
| 2차 | 이해도 | [ ] 용어 해설 충분 [ ] 쉬운 설명 박스 있음 [ ] 예시 포함 |
| 3차 | 가독성·마무리 | [ ] 레이아웃 일관성 [ ] 색상 통일 [ ] 링크 작동 확인 |

---

## 9. 폴더 구조 규칙

```
c:\_proj\study_for_article_of_ai\
├── GUIDE.md                          ← 이 파일 (루트)
├── 논문추천.txt
└── w1\
    ├── distributed_representations..._and_their_compositionality.pdf  ← 원본 논문
    ├── 00_계획서.html                 ← 작업 계획서
    ├── 01_한글번역.html               ← 한글 번역본
    ├── 02_분석리포트.html             ← 분석 리포트
    ├── 03_핵심요약.html               ← 핵심 요약 치트시트
    └── extracted_text.txt            ← PDF 텍스트 추출본 (임시)

※ 다음 논문 폴더는 w2/, w3/ ... 형식으로 추가
```

---

## 10. 적용 완료 사례

### 10.1 첫 번째 논문 (w1/)

| 항목 | 내용 |
|------|------|
| 논문 | Distributed Representations of Words and Phrases and their Compositionality |
| 저자 | Mikolov et al. (2013) |
| 발표 | NeurIPS 2013 |
| 파일 | distributed_representations_of_words_and_phrases_and_their_compositionality.pdf |
| 생성일 | 2026-05-28 |
| 산출물 | 00_계획서.html, 01_한글번역.html, 02_분석리포트.html, 03_핵심요약.html |

---

## 11. 향후 개선 사항

- [ ] CSS/HTML 템플릿 파일 분리 (재사용성 향상)
- [ ] Python 자동화 스크립트로 HTML 생성 자동화
- [ ] 그림/표 이미지 추출 및 HTML에 삽입 기능
- [ ] 참고문헌 DOI 링크 자동 연결
- [ ] 다국어 지원 (영어 버전 병렬 생성)
- [ ] 논문 간 비교 분석 문서 생성 기능

---

## 12. 자동 검수·보정 도구 (summary_tools/)

작업 후 번역 완전성을 자동으로 점검·보정하는 스크립트가 있다.

### 12.1 검수 — `audit_translation_completeness.py`
각 폴더의 `01_*.html` 원문 매핑이 PDF 추출 본문을 충분히 복원하는지 점검하고 마크다운 리포트를 생성한다.

```bash
# 기본 (w8~w22)
python summary_tools/audit_translation_completeness.py

# 대상·리포트 경로·제목 지정
python summary_tools/audit_translation_completeness.py "w1,w2,w3,w4,w5,w6,w7" \
    "translation_completeness_w1_w7_report.md" "w1-w7 한글 번역 완전성 검수 리포트"
```
PASS 조건은 §4.2의 "번역 완전성 검수 통과 조건"과 동일.

### 12.2 보정 — `fix_translations.py`
`originals-data`가 부실한 파일을 자동 보정한다. 기존 `data-tr` id 순서대로 **추출 원문 전체를 N개 연속 청크로 분할**해 `originals-data`를 재구축하며, 한글 번역 본문과 토글 JS는 건드리지 않는다. MathJax 누락 시 자동 삽입.

```bash
python summary_tools/fix_translations.py            # w8~w22
python summary_tools/fix_translations.py w1         # 특정 폴더만
```
> 주의: 청크 분할 시 하이픈 줄바꿈(`self-\nattention`)을 병합하지 않는다 — 검수기가 원본을 그대로 토큰화하므로 병합하면 커버리지가 떨어진다.

### 12.3 보강 품질 검수 — `audit_enrichment_quality.py`
w1~w7 평균 구조 밀도를 기준선으로, 각 폴더의 수식 박스·이해 보조(term/easy)·한줄요약(`tagline`)·그림/표 커버리지를 점검한다. 검수기가 세는 클래스명에 주의: 수식 카드는 `formula-box`(01)·`formula-full/formula-card/fml`(03), 그림은 `figure-desc` + 본문 "그림 N" 문구.

```bash
python summary_tools/audit_enrichment_quality.py
```

### 12.4 이미지 재배치 — `relocate_images.py`
하단에 모인 `pdf-inline-visual` figure를 본문 참조 위치로 옮긴다. 앵커 탐색·삽입은 **번역 본문(originals-data 스크립트 이전)에서만** 수행해 JSON 영역 오염을 막고, 그림↔Figure·표↔Table 번호로 매칭한다.

```bash
python summary_tools/relocate_images.py --dry w2   # 미리보기
python summary_tools/relocate_images.py            # 전체 적용(w2~w22)
```

### 12.5 원문 잡음 접기 — `add_noise_folding.py`
각 `01_*.html` 끝에 `id="noise-folding-enhancer"` 스크립트를 주입한다(멱등). 기존 토글 JS·JSON을 건드리지 않고, 표시된 원문의 잡음 구간만 `<details class="nf-junk">`로 접는다.

```bash
python summary_tools/add_noise_folding.py          # 전체 적용(w1~w22)
```

### 12.6 박스 표준화 — `standardize_boxes.py`
GUIDE 표준 박스(`term-box`/`formula-box`/`easy-box`)가 빠진 폴더에 실제 콘텐츠로 보강(표시 전용, `data-tr` 미부여).

### 12.7 이미지 본문 배치 — `place_images.py`
`relocate_images.py`로 옮길 수 없는(본문이 그림/표 번호를 거의 인용하지 않는) 이미지를 섹션 단위로 배치하고 "원문 그림·표 모음" 덤프 섹션을 제거한다.
```bash
python summary_tools/place_images.py --describe wN         # 잔류 이미지·anchor JSON 출력(base64 제외)
python summary_tools/place_images.py --add-ids wN          # heading에 sec-N id 주입(anchor가 0개일 때)
python summary_tools/place_images.py --apply wN map.json   # 매핑대로 배치 + 덤프 섹션 제거
```
- `map.json` 형식: `{"<key>": {"anchor":"<섹션id>", "where":"after-heading"|"end-of-section"}}`. key는 describe가 준 값 그대로(다중 논문 폴더는 `<논문토큰>:Table3`처럼 출처 접두 포함).
- base64는 `<figure>` 단위로만 이동하며 `data-tr`/`originals-data`는 보존. 적용 후 `--describe`로 `has_dump_section:false` 확인.
- 콘솔이 cp949면 `$env:PYTHONIOENCODING="utf-8"` 설정 후 실행(이모지 출력 오류 방지).

### 12.8 이미지 크롭 재생성 — `refit_pdf_visuals.py`
임베드된 그림/표 이미지가 잘린 경우 PDF에서 콘텐츠 경계를 감지해 다시 크롭한다(고정 비율 크롭의 잘림을 해소).
```bash
python summary_tools/refit_pdf_visuals.py --audit    # 상/하 잘림 현황
python summary_tools/refit_pdf_visuals.py wN         # 특정 폴더 재크롭
python summary_tools/refit_pdf_visuals.py            # 전체(w2~w22)
```
- `<figure class="pdf-inline-visual">`의 base64만 교체. `data-tr`/`originals-data` 불변. 이미지 수가 많은 폴더는 렌더링에 시간이 걸리므로 백그라운드 권장.

### 12.9b 호버 오버레이·라이트박스 주입 — `add_overlay_features.py`
w4 인터랙티브 표준(호버 시 **원문+쉬운풀이 오버레이** `#tr-overlay`, 그림 **클릭 확대 라이트박스** `#img-lightbox`)이 빠진 wN 파일에 멱등 주입한다. 두 데이터 모델을 모두 지원: ①`originals-data` JSON + `data-tr` 키, ②각 `.tr` 바로 뒤 인라인 `<div class="orig-hidden">`. `explains-data`(쉬운 풀이)는 있으면 풀이 패널 표시, 없으면 원문만.
```bash
python summary_tools/add_overlay_features.py wN/01_*.html --explains explains.json
python summary_tools/add_overlay_features.py wN/<완역>.html         # 풀이 없이 원문 오버레이만
```
- 마커 id(`overlay-features-css/js`, `tr-overlay`, `img-lightbox`, `explains-data`)로 가드 → 재실행 시 깔끔히 교체. 기존 클릭 토글·펼치기 버튼은 미수정.
- **주의(원문 매핑 무결성)**: `fix_translations.py`로 originals를 순차 청크로 덮어쓴 파일은 문단↔원문이 깨져 오버레이에 엉뚱한 원문이 뜬다(예: w5/01 `intro1`에 산술표가 매핑). 오버레이 추가 전 각 문단의 **실제** 영어 원문으로 `originals-data`를 재매핑할 것(w3/w4/w5 모두 이 수정을 거침).
- **오버레이 UX(2026-07 개선)**: `#tr-overlay`는 `pointer-events:auto` + 호버 유지(scheduleHide/cancelHide)로 **스크롤 가능**. 우하단에 **💬 풀이 오버레이 끄기 토글 버튼**(`ov-toggle-btn`) 자동 생성. 재실행 시 `--explains` 없으면 기존 explains-data 보존(strip 안 함).

### 12.9c w4 양식·참조링크·정밀크롭·완역 도구 (config 기반, 2026-06~07)
- **`add_w4_format.py <file> --config <json> [--rebuild-nav]`**: hero **tagline(📌 한 줄 요약)** + 절마다 **part-summary(📖 이 파트 요약)** + (옵션)nav 재구성. config = `{tagline, howto?, sections:[[헤딩키워드, sec-id, 요약텍스트]...], nav:[[id,라벨]...], nav_title?}`. 논문별 config만 작성하면 재사용.
- **`add_reflinks.py <file>...`**: 그림/표에 `id="vis-..."` 부여 + 본문 `Figure N/그림 N/Table N/표 N`을 그림으로 점프하는 `a.ref-link`로 변환 + 클릭 시 돌아가기 버튼 + 호버 미리보기(`#vis-preview`). **figure 정규식은 id-접두(`<figure id=... class=`) 지원**, 기존 id 재사용(중복 id 금지). argv로 파일 지정.
- **`crop_visuals_v2.py [--dump <dir>] wN`**: 캡션 블록+컬럼+잉크밴드 세그먼트로 **그림/표 본체만 정밀 크롭**(전면 페이지 캡처 대체). `--dump`로 PNG 미리보기 먼저. **주의**: ①FIG_RE는 id-접두 figure 지원(`<figure\b[^>]*?data-pdf-kind`) ②figcaption 페이지번호가 틀리면 크롭 실패 → PDF에서 캡션 실측 페이지로 교정 후 실행.
- **`unnest_figures.py <file>...`**: 다른 figure 안에 중첩된 figure(캡션 `<details>` 등에 잘못 들어간 것)를 형제로 이동. 크롭/배치 후 태그 균형 깨지면 실행. enrich의 비탐욕 추출이 중첩에 취약하므로 enrich 전에 정리.
- **`enrich_full_translation.py --config <json>`**: wN/01의 그림·표(정밀크롭본) + easy/term/formula 박스를 **완역본**에 주입. config = `{src, dst, sections:[[src헤딩kw, dst헤딩kw]...], chapter_anchors?:{"3":"결과..."}, leftover_anchor?}`. 그림은 본문 참조 위치에 배치(N.M 그림은 chapter_anchors로 forward-ref 방지, 정수 그림은 첫 참조).
- **완역 explains-data(오버레이 풀이) 생성**: 완역 p.tr(orig-hidden 있는 것)에 `data-tr="fN"` 부여 → 문단 텍스트를 청크로 나눠 **병렬 에이전트로 문단별 1문장 풀이** 생성 → 병합 JSON을 `explains-data`로 주입(**overlay-features-js 앞에**). 참고문헌·예시 문단 제외.

### 12.9 표준 워크플로우에 추가된 단계
```
Step 5.5  번역 완전성 검수 → FAIL 시 fix_translations.py → 재검수 (전부 PASS까지)
Step 5.6  이미지 정위치 배치(relocate_images → place_images) → 덤프 섹션 0 확인 → 단순 표 HTML 변환(헤더=본문 칸수 검수) → 이미지 크롭 검수·재생성(refit_pdf_visuals) → 원문 잡음 접기(add_noise_folding)
Step 5.7  보강 품질 검수(audit_enrichment_quality) → 부족 항목 보강
```
> 모든 후처리 도구는 `data-tr`/`originals-data`를 보존하므로 번역 완전성 검수 결과에 영향을 주지 않는다(적용 후에도 재검수로 확인).

---

## 13. 적용 현황 (2026-05-31)

- **w1 ~ w22 전체 22개 폴더 완료.** 각 폴더 00/01/02/03 HTML 보유(w1은 04·05 점검 리포트 추가).
- **번역 완전성 검수: 22/22 PASS, 실패 0개** (커버리지 99%+). 리포트: `translation_completeness_w1_w7_report.md`, `translation_completeness_w8_w22_report.md`.
- **보강 품질 검수**: 수식·이해보조·한줄요약 "많이 부족" 0개, 그림/표 누락 40%+ 0개.
- **이미지**: 하단 "원문 그림·표 모음" 덤프 섹션을 **전 폴더에서 제거**하고 553개 이미지를 본문 정위치로 배치. 단순 수치표 19개를 HTML 표로 변환(헤더=본문 칸수 검수 완료, w9 표1 어긋남 수정). 원문 잡음 구간은 버튼 접기 적용. 리포트: `image_table_placement_report.md`.
- **이미지 크롭 품질**: 기존 고정 비율 크롭으로 ~83%가 상/하 잘려 있던 것을, `refit_pdf_visuals.py`(콘텐츠 경계 감지 + 잘림 시 자동 확장)로 전 폴더 재크롭. 553개 정상 디코딩, 실질 잘림 0. 리포트: `image_crop_quality_report.md`.

---

## 14. `00_계획서.html` 작성 규칙

`00_계획서.html`은 단순 일정표가 아니라, 이후 작업자가 `01_한글번역.html`, `02_분석리포트.html`, `03_핵심요약.html`을 같은 품질 기준으로 이어 만들 수 있게 하는 실행 명세서다. 새 주차를 시작하거나 기존 주차를 재작업할 때는 아래 항목을 반드시 포함한다.

### 14.1 기본 목적

- 대상 논문명, 저자, 발표 연도, PDF 파일명, 작업 대상 주차를 첫 화면에 명시한다.
- 계획서는 전체 산출물 흐름을 `00 계획서 → 01 한글번역 → 02 분석리포트 → 03 핵심요약` 순서로 안내해야 한다.
- 기존 결과물에 문제가 있으면 계획서 초반에 바로잡아야 할 문제를 명시한다. 예: 누락된 표/그림, 잘린 crop, 원문 잡음, 원문 토글 누락.

### 14.2 `01_한글번역.html` 계획 필수 항목

- PDF 원문 섹션 순서를 최대한 그대로 따른다. Abstract, Introduction, Background, Method, Experiments, Results, Conclusion, References, Appendix 등의 원문 구조를 표로 정리한다.
- 각 파트가 시작될 때 넣을 **파트 요약 정보**를 계획서에 적는다. 요약은 “이 파트가 무엇을 설명하는지”, “이전/다음 파트와 어떻게 이어지는지”가 드러나야 한다.
- 각 파트 하단에는 어려운 내용과 수식 풀이를 넣도록 지시한다. 수식은 LaTeX로 적고, 각 변수가 무엇을 의미하며 수식이 어떤 흐름으로 만들어지는지 설명한다.
- 모든 번역 문단에는 원문 토글 기준을 적용한다. `class="tr"`, `data-tr`, 하단 `originals-data`의 1:1 대응을 유지한다.
- PDF 추출 과정에서 생긴 무공백 긴 문자열, 깨진 토큰, 뒤집힌 attention visualization 텍스트 등은 본문에 크게 노출하지 않고 `<details>`로 접도록 지시한다.

### 14.3 수식/개념 해설 계획

- 논문 이해에 핵심적인 수식을 계획서에 먼저 목록화한다.
- 각 수식은 다음 3요소를 갖춰야 한다.
  1. 원문 수식 또는 재구성한 LaTeX 수식
  2. 변수별 의미
  3. 초심자가 이해할 수 있는 직관적 설명
- Transformer 계열처럼 구조 수식이 중요한 논문은 Attention, Multi-Head, FFN, Positional Encoding, Learning Rate Schedule 등 주요 수식을 빠짐없이 포함한다.

### 14.4 표/그림 추출 매니페스트

- PDF 전체에서 Figure와 Table만 정확히 목록화한다. 본문 설명 문장, 캡션, 페이지 번호가 섞이지 않게 **시각자료 본체 crop 기준**을 잡는다.
- 계획서에는 최소한 다음 정보를 표로 넣는다.
  - 항목: `Figure 1`, `Table 2` 등
  - PDF 페이지
  - 본문 배치 위치
  - 자료가 보여주는 의미
  - crop/HTML 재구성 지시
- 표는 가능한 경우 HTML `<table>`로 재구성하고, 원본 이미지는 `원본 이미지 보기` 버튼이나 `<details>`로 함께 보존하도록 계획한다.
- 이미지 기반 시각자료는 base64만 넣지 말고 반드시 `<img src="data:image/...;base64,...">` 형태로 실제 렌더링되게 해야 한다.
- PDF 내부 이미지 객체가 아닌 벡터/텍스트 기반 그림은 페이지 영역 crop 방식으로 추출한다.

### 14.5 `02_분석리포트.html` 계획 필수 항목

`02_분석리포트.html`은 번역본을 다시 요약하는 파일이 아니라, 논문의 주장·구조·실험·한계·후속 영향까지 분석하는 파일이다. 계획서에는 다음 파트를 포함한다.

- 논문이 해결하려는 문제
- 핵심 방법론과 모델 구조 분석
- 주요 수식과 알고리즘 해설
- 기존 방법과의 비교
- 실험 결과와 ablation 분석
- 강점, 한계, 후속 연구 영향
- 어떤 Figure/Table을 분석 리포트에서 다시 보여줄지에 대한 선별 기준

### 14.6 `03_핵심요약.html` 계획 필수 항목

`03_핵심요약.html`은 빠르게 복습하는 학습용 치트시트다. 계획서에는 다음 파트를 포함한다.

- 논문 한 줄 요약
- 핵심 기여 3개
- 반드시 기억할 키워드
- 모델 구조 한눈에 보기
- 핵심 수식 최소 해설
- 실험 결과 숫자 요약
- 면접/스터디 질문과 짧은 답
- 후속 논문 또는 다음 주차와의 연결

### 14.7 계획서 자체 검수 기준

- `00_계획서.html` 안에서 `01`, `02`, `03` 산출물 작성 계획이 모두 보여야 한다.
- PDF 원본에서 확인한 Figure/Table 개수와 계획서의 매니페스트 개수가 일치해야 한다.
- 계획서에 들어간 crop preview 이미지는 실제 `<img>`로 렌더링되어야 하며, base64 문자열만 노출되면 실패다.
- 누락·잘림·주변 텍스트 섞임 같은 기존 문제를 계획서에 명시하고, 다음 작업자가 어떻게 고칠지까지 적어야 한다.
- 계획서를 만든 뒤에는 최소한 이미지 개수, Figure/Table 번호 포함 여부, `02/03` 계획 섹션 존재 여부를 스크립트 또는 검색으로 재검수한다.

### 14.8 시각자료 완성도 리포트 기준

그림·표를 새로 배치하거나 재작업한 뒤에는 별도 검수 리포트를 만든다. 리포트에는 아래 항목을 퍼센트로 표시한다.

- PDF Figure/Table 대비 실제 렌더링 가능한 `<img>` 표시율
- PDF Table 대비 HTML `<table>` 재구성률
- HTML 표가 있는 항목의 `원본 이미지 보기` 또는 `<details>` 적용률
- base64 이미지 디코딩 오류 수
- 잘림, 주변 본문 섞임, caption 섞임, 누락 항목 수

이미지 기반 표를 HTML 표로 안정적으로 복원할 수 없는 경우에는 원본 캡처 이미지를 유지하고, 캡션과 쉬운 설명을 함께 제공한다. 자동 배치가 불가능한 항목을 임시로 하단에 모을 수는 있지만, 최종 제출물에서는 가능한 한 본문 속 `Figure N`/`Table N` 언급 위치 근처로 옮긴다.

---

*최종 업데이트: 2026-07-02 | 워크스페이스: c:\_proj\study_for_article_of_ai*
