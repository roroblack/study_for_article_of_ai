import base64
import html
import io
from pathlib import Path

import fitz


ROOT = Path(__file__).resolve().parent
PDF_PATH = ROOT / "attention_is_all_you_need.pdf"
OUT_PATH = ROOT / "00_계획서.html"


VISUALS = [
    {
        "id": "fig1",
        "kind": "Figure",
        "number": "1",
        "page": 3,
        "rect": (196.0, 71.0, 416.0, 396.0),
        "title": "Transformer 모델 아키텍처",
        "section": "3 Model Architecture",
        "caption_en": "The Transformer - model architecture.",
        "caption_ko": "인코더와 디코더가 self-attention, encoder-decoder attention, feed-forward layer, residual connection, layer normalization으로 구성되는 전체 구조.",
        "note": "이미지 본체만 추출한다. Figure 1 캡션과 이후 본문 문장은 crop에 포함하지 않는다.",
    },
    {
        "id": "fig2",
        "kind": "Figure",
        "number": "2",
        "page": 4,
        "rect": (120.0, 65.0, 490.0, 272.0),
        "title": "Scaled Dot-Product Attention과 Multi-Head Attention",
        "section": "3.2 Attention",
        "caption_en": "(left) Scaled Dot-Product Attention. (right) Multi-Head Attention consists of several attention layers running in parallel.",
        "caption_ko": "왼쪽은 QK^T를 스케일링한 뒤 softmax로 가중합을 만드는 과정, 오른쪽은 여러 attention head를 병렬로 돌려 concat/projection하는 과정.",
        "note": "도식 위의 두 제목은 그림 내부 라벨이므로 포함하고, Figure 2 캡션은 제외한다.",
    },
    {
        "id": "tab1",
        "kind": "Table",
        "number": "1",
        "page": 6,
        "rect": (112.0, 112.0, 500.0, 188.0),
        "title": "층 유형별 계산량/순차 연산/최대 경로 길이",
        "section": "4 Why Self-Attention",
        "caption_en": "Maximum path lengths, per-layer complexity and minimum number of sequential operations for different layer types.",
        "caption_ko": "Self-attention, recurrent, convolutional 계열을 계산 복잡도와 병렬화 관점에서 비교하는 표.",
        "note": "표 본체만 crop한다. 01에서는 HTML 표로도 반드시 재구성하고, 원본 이미지 보기 버튼을 제공한다.",
    },
    {
        "id": "tab2",
        "kind": "Table",
        "number": "2",
        "page": 8,
        "rect": (128.0, 95.0, 480.0, 244.0),
        "title": "기계번역 성능과 학습 비용 비교",
        "section": "6.1 Machine Translation",
        "caption_en": "The Transformer achieves better BLEU scores than previous state-of-the-art models at a fraction of the training cost.",
        "caption_ko": "Transformer base/big이 기존 모델과 앙상블보다 높은 BLEU를 더 적은 학습 비용으로 달성함을 보여주는 표.",
        "note": "표 본체만 crop한다. 값이 비어 있는 칸은 원문 그대로 빈칸으로 둔다.",
    },
    {
        "id": "tab3",
        "kind": "Table",
        "number": "3",
        "page": 9,
        "rect": (112.0, 128.0, 505.0, 386.0),
        "title": "Transformer 아키텍처 변형 실험",
        "section": "6.2 Model Variations",
        "caption_en": "Variations on the Transformer architecture.",
        "caption_ko": "head 수, key/value 차원, 모델 크기, dropout, positional encoding 방식이 성능에 미치는 영향을 비교하는 ablation 표.",
        "note": "기존 01에서 누락된 핵심 표다. 01 재작성 때 반드시 HTML 표와 원본 이미지 보기를 모두 넣는다.",
    },
    {
        "id": "tab4",
        "kind": "Table",
        "number": "4",
        "page": 10,
        "rect": (145.0, 92.0, 468.0, 240.0),
        "title": "영어 constituency parsing 일반화 성능",
        "section": "6.3 English Constituency Parsing",
        "caption_en": "The Transformer generalizes well to English constituency parsing.",
        "caption_ko": "Transformer가 번역 외 구조적 NLP 과제에서도 준수한 F1을 보임을 보여주는 표.",
        "note": "표 본체만 crop한다. 모델명과 학습 조건 열이 잘리지 않도록 좌우 여백을 유지한다.",
    },
    {
        "id": "fig3",
        "kind": "Figure",
        "number": "3",
        "page": 13,
        "rect": (108.0, 70.0, 505.0, 306.0),
        "title": "장거리 의존성을 포착한 attention visualization",
        "section": "Appendix Attention Visualizations",
        "caption_en": "An example of the attention mechanism following long-distance dependencies in the encoder self-attention.",
        "caption_ko": "making과 more difficult 사이의 장거리 의존성을 attention head가 어떻게 연결하는지 보여주는 시각화.",
        "note": "PDF 이미지 객체가 아니라 벡터/텍스트 기반 시각화다. 페이지 crop 방식으로만 정확히 추출한다.",
    },
    {
        "id": "fig4",
        "kind": "Figure",
        "number": "4",
        "page": 14,
        "rect": (108.0, 70.0, 506.0, 607.0),
        "title": "대명사 지시 관계를 잡는 attention heads",
        "section": "Appendix Attention Visualizations",
        "caption_en": "Two attention heads apparently involved in anaphora resolution.",
        "caption_ko": "its 같은 대명사가 어느 단어를 가리키는지 attention head가 날카롭게 연결하는 예시.",
        "note": "caption은 제외한다. 여러 패널이 한 Figure에 속하므로 Figure 4 전체 본체를 한 crop으로 유지한다.",
    },
    {
        "id": "fig5",
        "kind": "Figure",
        "number": "5",
        "page": 15,
        "rect": (108.0, 70.0, 505.0, 595.0),
        "title": "문장 구조와 관련된 attention heads",
        "section": "Appendix Attention Visualizations",
        "caption_en": "Many of the attention heads exhibit behaviour that seems related to the structure of the sentence.",
        "caption_ko": "서로 다른 head가 문장 구조와 관련된 서로 다른 관계를 학습했음을 보여주는 attention 시각화.",
        "note": "caption과 페이지 번호는 제외한다. 본체의 네 패널이 모두 보이도록 crop한다.",
    },
]


SECTIONS = [
    ("Abstract", "초록", "기존 RNN/CNN 기반 seq2seq의 한계를 지적하고, attention만으로 구성된 Transformer가 병렬화와 품질을 동시에 개선한다는 핵심 주장."),
    ("1 Introduction", "서론", "순차 계산이 긴 시퀀스 학습에서 병목이 되는 이유와, Transformer가 recurrence 없이 전역 의존성을 직접 모델링한다는 문제 설정."),
    ("2 Background", "배경", "Extended Neural GPU, ByteNet, ConvS2S, self-attention, memory network와 비교하며 Transformer의 위치를 정리."),
    ("3 Model Architecture", "모델 구조", "encoder-decoder 틀, encoder/decoder stack, residual connection, layer normalization, masking을 원문 흐름대로 번역."),
    ("3.2 Attention", "어텐션", "Scaled dot-product attention, multi-head attention, attention의 응용 위치를 수식과 함께 설명."),
    ("3.3 Position-wise Feed-Forward Networks", "위치별 FFN", "각 위치마다 같은 2층 MLP를 적용하는 구조와 d_ff=2048 설정을 설명."),
    ("3.4 Embeddings and Softmax", "임베딩과 소프트맥스", "입출력 embedding과 pre-softmax linear transformation의 weight sharing 규칙을 설명."),
    ("3.5 Positional Encoding", "위치 인코딩", "sin/cos 위치 인코딩의 주기 구조와 learned positional embedding과의 비교를 설명."),
    ("4 Why Self-Attention", "왜 self-attention인가", "복잡도, 병렬화 가능성, 장거리 경로 길이를 Table 1과 연결해서 설명."),
    ("5 Training", "학습 설정", "데이터, batching, hardware, optimizer, learning rate schedule, dropout, label smoothing을 빠짐없이 번역."),
    ("6 Results", "결과", "번역 성능, 모델 변형 실험, 구문 분석 실험을 Table 2~4와 함께 설명."),
    ("7 Conclusion", "결론", "Transformer가 recurrent/convolution layer를 대체할 수 있음을 정리하고 향후 확장 방향을 번역."),
    ("References / Appendix", "참고문헌과 부록", "참고문헌은 누락 없이 포함하고, attention visualization Figure 3~5는 원본 이미지를 본문 뒤에 별도 부록 섹션으로 배치."),
]


FORMULAS = [
    ("Scaled Dot-Product Attention", r"Attention(Q,K,V)=softmax\left(\frac{QK^T}{\sqrt{d_k}}\right)V", "Q는 현재 위치가 찾는 query, K는 비교 대상 key, V는 실제로 섞어 가져올 value다. QK^T는 query와 key의 유사도이고, sqrt(d_k)로 나눠 softmax가 과도하게 뾰족해지는 것을 막는다."),
    ("Multi-Head Attention", r"MultiHead(Q,K,V)=Concat(head_1,\ldots,head_h)W^O", "여러 head가 서로 다른 표현 부분공간에서 attention을 병렬 계산한 뒤 이어 붙이고 W^O로 다시 섞는다. 한 head가 평균내며 잃는 정보를 여러 관점으로 보완한다."),
    ("각 head", r"head_i=Attention(QW_i^Q,KW_i^K,VW_i^V)", "각 head는 Q, K, V를 자기 전용 선형 변환으로 투영한 뒤 attention을 계산한다. W_i^Q, W_i^K, W_i^V는 head별 학습 파라미터다."),
    ("Position-wise FFN", r"FFN(x)=max(0,xW_1+b_1)W_2+b_2", "각 토큰 위치에 독립적으로 같은 2층 feed-forward network를 적용한다. 첫 선형층, ReLU, 두 번째 선형층으로 구성된다."),
    ("Sinusoidal PE", r"PE_{(pos,2i)}=\sin(pos/10000^{2i/d_{model}}),\quad PE_{(pos,2i+1)}=\cos(pos/10000^{2i/d_{model}})", "pos는 토큰 위치, i는 차원 인덱스다. 짝수 차원은 sin, 홀수 차원은 cos를 써서 위치마다 다른 주파수의 신호를 만든다."),
    ("Learning Rate Schedule", r"lrate=d_{model}^{-0.5}\cdot min(step\_num^{-0.5}, step\_num\cdot warmup\_steps^{-1.5})", "초반 warmup 동안 학습률을 올린 뒤, 이후 step 수의 역제곱근에 비례해 줄인다. 큰 모델 차원일수록 기본 학습률을 낮추는 효과가 있다."),
]


REPORT_PLAN = [
    (
        "논문이 해결하려는 문제",
        "RNN/CNN 기반 sequence transduction의 순차 계산 병목, 장거리 의존성 학습 어려움, 병렬화 한계를 정리한다.",
        "Introduction, Background, Table 1",
    ),
    (
        "Transformer 구조 분석",
        "Encoder/Decoder stack, self-attention, encoder-decoder attention, FFN, residual connection, layer normalization, masking을 구조도와 함께 분석한다.",
        "Figure 1, Section 3",
    ),
    (
        "핵심 수식 해설",
        "Scaled dot-product attention, multi-head attention, positional encoding, learning-rate schedule을 변수 단위로 풀고 직관적 의미를 설명한다.",
        "Equations 1~3",
    ),
    (
        "왜 self-attention인가",
        "계산 복잡도, sequential operation, maximum path length를 RNN/CNN과 비교하고 Table 1을 중심으로 해석한다.",
        "Section 4, Table 1",
    ),
    (
        "실험 결과와 ablation",
        "WMT 번역 성능, 학습 비용, 모델 변형 실험, parsing 일반화 결과를 Table 2~4 기준으로 분석한다.",
        "Section 6, Table 2~4",
    ),
    (
        "영향과 한계",
        "Transformer가 이후 BERT/GPT 계열에 준 영향, 논문 당시 한계, 긴 시퀀스/비텍스트 modality 확장 가능성을 비판적으로 정리한다.",
        "Conclusion, 후속 연구 연결",
    ),
]


SUMMARY_PLAN = [
    (
        "첫 화면 치트시트",
        "논문 한 줄 요약, 핵심 기여 3개, 반드시 기억할 키워드 6~8개를 카드형으로 정리한다.",
    ),
    (
        "Transformer 구조 한눈에 보기",
        "Encoder/Decoder 흐름, Q/K/V, multi-head, positional encoding을 간단한 시각 흐름도로 정리한다.",
    ),
    (
        "수식 최소 해설",
        "Attention(Q,K,V), MultiHead, PE 수식을 외워야 할 형태와 직관으로 나누어 짧게 설명한다.",
    ),
    (
        "실험 결과 숫자 요약",
        "28.4 BLEU, 41.8 BLEU, 12시간/3.5일, Table 2~4 핵심 수치를 한눈에 보이게 정리한다.",
    ),
    (
        "면접/스터디 질문",
        "왜 sqrt(d_k)로 나누는가, 왜 position encoding이 필요한가, self-attention의 장단점은 무엇인가 같은 질문과 답을 넣는다.",
    ),
    (
        "후속 논문 연결",
        "BERT, GPT, ViT, long-context model로 이어지는 연결선을 짧게 배치해 다음 주차 학습과 이어지게 한다.",
    ),
]


def crop_to_data_uri(doc: fitz.Document, visual: dict) -> str:
    page = doc[visual["page"] - 1]
    rect = fitz.Rect(*visual["rect"])
    pix = page.get_pixmap(matrix=fitz.Matrix(2.4, 2.4), clip=rect, alpha=False)
    data = pix.tobytes("jpeg", jpg_quality=82)
    return "data:image/jpeg;base64," + base64.b64encode(data).decode("ascii")


def visual_card(v: dict) -> str:
    coords = ", ".join(f"{n:.1f}" for n in v["rect"])
    img = v["data_uri"]
    return f"""
      <article class="visual-card" data-kind="{v['kind']}" data-number="{v['number']}">
        <div class="visual-head">
          <strong>{v['kind']} {v['number']}. {html.escape(v['title'])}</strong>
          <span>PDF p.{v['page']} / crop ({coords})</span>
        </div>
        <p><b>배치 위치:</b> {html.escape(v['section'])}</p>
        <p><b>쉬운 설명:</b> {html.escape(v['caption_ko'])}</p>
        <p><b>추출 규칙:</b> {html.escape(v['note'])}</p>
        <details open>
          <summary>원본 crop 미리보기</summary>
          <img src="{img}" alt="{v['kind']} {v['number']} 원본 crop">
        </details>
      </article>
    """


def section_row(item) -> str:
    en, ko, summary = item
    return f"<tr><td>{html.escape(en)}</td><td>{html.escape(ko)}</td><td>{html.escape(summary)}</td></tr>"


def formula_card(item) -> str:
    title, formula, desc = item
    return f"""
      <article class="formula-card">
        <h3>{html.escape(title)}</h3>
        <p class="math">\\[{formula}\\]</p>
        <p>{html.escape(desc)}</p>
      </article>
    """


def plan_row(item) -> str:
    if len(item) == 3:
        title, desc, source = item
        return f"<tr><td>{html.escape(title)}</td><td>{html.escape(desc)}</td><td>{html.escape(source)}</td></tr>"
    title, desc = item
    return f"<tr><td>{html.escape(title)}</td><td>{html.escape(desc)}</td></tr>"


def build_html() -> str:
    doc = fitz.open(PDF_PATH)
    for visual in VISUALS:
        visual["data_uri"] = crop_to_data_uri(doc, visual)

    section_rows = "\n".join(section_row(s) for s in SECTIONS)
    formula_cards = "\n".join(formula_card(f) for f in FORMULAS)
    visual_cards = "\n".join(visual_card(v) for v in VISUALS)
    report_rows = "\n".join(plan_row(item) for item in REPORT_PLAN)
    summary_rows = "\n".join(plan_row(item) for item in SUMMARY_PLAN)
    visual_rows = "\n".join(
        f"<tr><td>{v['kind']} {v['number']}</td><td>p.{v['page']}</td><td>{html.escape(v['section'])}</td><td>{html.escape(v['title'])}</td><td>{html.escape(v['note'])}</td></tr>"
        for v in VISUALS
    )

    return f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>W3 재작성 계획서 - Attention Is All You Need</title>
<script>
MathJax = {{ tex: {{ inlineMath: [['$','$'], ['\\\\(','\\\\)']], displayMath: [['\\\\[','\\\\]'], ['$$','$$']] }} }};
</script>
<script src="https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-mml-chtml.js"></script>
<style>
* {{ box-sizing: border-box; }}
body {{ margin: 0; font-family: "Malgun Gothic", "Apple SD Gothic Neo", Arial, sans-serif; color: #172033; background: #f5f7fb; line-height: 1.72; }}
header {{ background: #0f766e; color: white; padding: 42px 28px 34px; border-top: 8px solid #0b4f49; }}
header .wrap, main {{ max-width: 1180px; margin: 0 auto; }}
h1 {{ margin: 0 0 10px; font-size: 2.1rem; letter-spacing: 0; }}
.subtitle {{ margin: 0; font-size: 1rem; opacity: .95; }}
.meta {{ display: flex; flex-wrap: wrap; gap: 8px; margin-top: 18px; }}
.meta span {{ border: 1px solid rgba(255,255,255,.45); padding: 5px 10px; border-radius: 4px; font-size: .88rem; }}
main {{ padding: 28px 20px 48px; }}
section {{ background: white; border: 1px solid #dde5ef; border-radius: 8px; padding: 24px; margin: 0 0 18px; }}
h2 {{ margin: 0 0 14px; color: #0b4f49; font-size: 1.32rem; }}
h3 {{ margin: 16px 0 8px; color: #17324d; font-size: 1.05rem; }}
p {{ margin: 8px 0; }}
.notice {{ background: #eefdf8; border-left: 5px solid #0f766e; padding: 14px 16px; border-radius: 6px; }}
.danger {{ background: #fff7ed; border-left: 5px solid #ea580c; padding: 14px 16px; border-radius: 6px; }}
table {{ width: 100%; border-collapse: collapse; margin-top: 10px; font-size: .92rem; }}
th, td {{ border: 1px solid #d7e1ec; padding: 9px 10px; vertical-align: top; text-align: left; }}
th {{ background: #0f766e; color: white; }}
tbody tr:nth-child(even) td {{ background: #f8fbfd; }}
.grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 12px; }}
.card, .formula-card {{ border: 1px solid #d7e1ec; background: #fbfdff; border-radius: 8px; padding: 15px; }}
.formula-card .math {{ overflow-x: auto; padding: 8px 0; }}
.checklist li {{ margin: 7px 0; }}
.visual-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(330px, 1fr)); gap: 14px; }}
.visual-card {{ border: 1px solid #cbd5e1; border-radius: 8px; padding: 14px; background: #fbfdff; }}
.visual-head {{ display: flex; justify-content: space-between; gap: 10px; align-items: baseline; border-bottom: 1px solid #e2e8f0; padding-bottom: 8px; margin-bottom: 10px; }}
.visual-head span {{ color: #5d6b7a; font-size: .82rem; white-space: nowrap; }}
summary {{ cursor: pointer; color: #0f766e; font-weight: 800; margin-top: 8px; }}
img {{ width: 100%; height: auto; display: block; border: 1px solid #d7e1ec; background: white; margin-top: 8px; }}
code {{ background: #edf2f7; border-radius: 4px; padding: 2px 5px; }}
.status {{ display: inline-block; background: #dcfce7; color: #166534; border: 1px solid #86efac; border-radius: 4px; padding: 2px 7px; font-weight: 800; }}
footer {{ max-width: 1180px; margin: 0 auto; padding: 0 20px 28px; color: #667085; font-size: .86rem; }}
</style>
</head>
<body>
<header>
  <div class="wrap">
    <h1>W3 00_계획서 재작성본</h1>
    <p class="subtitle">Attention Is All You Need · Vaswani et al. (2017) · 01_한글번역.html 재작업을 위한 기준 문서</p>
    <div class="meta">
      <span>작업 대상: w3/00_계획서.html</span>
      <span>다음 대상: w3/01_한글번역.html</span>
      <span>PDF: attention_is_all_you_need.pdf</span>
      <span>검수 기준: 원문 구조 보존 + 번역 + 해설 + 정확한 시각자료</span>
    </div>
  </div>
</header>

<main>
  <section>
    <h2>0. 목적</h2>
    <div class="notice">
      이 파일은 w3의 <code>01_한글번역.html</code>을 처음부터 다시 만들기 위한 실행 계획서다. 다음 작업자는 이 문서만 보고도 원문 PDF 구조를 따라가며 한국어 번역, 파트 전환 요약, 수식 해설, 표/그림 원본 배치를 빠짐없이 진행해야 한다.
    </div>
    <p>핵심 원칙은 세 가지다. 첫째, 논문의 원래 페이지/섹션 흐름을 최대한 보존한다. 둘째, 본문은 자연스러운 한국어로 번역하되 전문용어는 원어를 병기한다. 셋째, Figure와 Table은 주변 설명 문장이나 캡션이 섞이지 않도록 본체만 정확히 crop해서 본문 적정 위치에 보여준다.</p>
  </section>

  <section>
    <h2>1. 현재 w3 01 파일에서 바로잡아야 할 문제</h2>
    <ul class="checklist">
      <li>기존 <code>01_한글번역.html</code>에는 Figure 1, 2, 3, 4, 5와 Table 1, 2, 4 원본 이미지는 있으나 <strong>Table 3 원본 이미지가 누락</strong>되어 있다.</li>
      <li>일부 시각자료 crop은 본체보다 넓게 잡혀 주변 설명 글자, caption, 페이지 텍스트가 섞일 위험이 있다.</li>
      <li>표는 가능하면 HTML 표로 재구성해야 하지만, 원본 이미지도 <code>원본 이미지 보기</code> 버튼으로 반드시 남겨야 한다.</li>
      <li>PDF에서 추출된 무공백 원문은 그대로 본문에 크게 노출하지 말고, 원문 토글 또는 알아볼 수 없는 원문 접기 영역으로 축소한다.</li>
    </ul>
  </section>

  <section>
    <h2>2. 01_한글번역.html의 원문 구조</h2>
    <p>번역 파일은 아래 순서를 따른다. 각 파트가 시작될 때는 <strong>파트 요약 박스</strong>를 넣고, 파트가 끝날 때는 <strong>어려운 내용/수식 풀이 박스</strong>를 넣는다.</p>
    <table>
      <thead><tr><th>원문 파트</th><th>한글 제목</th><th>파트 시작 요약</th></tr></thead>
      <tbody>
        {section_rows}
      </tbody>
    </table>
  </section>

  <section>
    <h2>3. 번역 작성 규칙</h2>
    <div class="grid">
      <div class="card"><h3>원문 구조 보존</h3><p>Abstract부터 Appendix까지 원문 순서를 바꾸지 않는다. Figure/Table은 처음 언급되는 위치 또는 해당 섹션 끝에 배치한다.</p></div>
      <div class="card"><h3>한국어 번역</h3><p>문장은 자연스러운 한국어로 옮긴다. Transformer, self-attention, residual connection처럼 핵심 용어는 첫 등장 시 한글+영문을 병기한다.</p></div>
      <div class="card"><h3>파트 전환 요약</h3><p>섹션 제목 바로 아래에 “이 파트는 무엇을 설명하는가”를 2~4문장으로 정리한다. 이전 파트와 다음 파트의 연결도 짧게 적는다.</p></div>
      <div class="card"><h3>파트 하단 풀이</h3><p>수식, 표, 실험 결과가 있는 파트 끝에는 변수 의미와 직관적 해석을 넣는다. 어려운 내용은 초심자용 비유를 1개 이상 둔다.</p></div>
      <div class="card"><h3>원문 토글</h3><p>모든 번역 문단에는 <code>class="tr"</code>와 <code>data-tr</code>를 부여하고, 하단 <code>originals-data</code>에 원문을 1:1로 연결한다.</p></div>
      <div class="card"><h3>노이즈 접기</h3><p>PDF 추출 과정에서 생긴 무공백 긴 문자열, 깨진 토큰, 뒤집힌 attention visualization 텍스트는 본문을 어지럽히지 않게 <code>details</code>로 접는다.</p></div>
    </div>
  </section>

  <section>
    <h2>4. 반드시 풀어야 할 수식과 변수 설명</h2>
    <p>아래 수식은 01 번역 파일에 수식 박스로 넣고, 각 변수의 의미와 수식이 만들어지는 흐름을 함께 설명한다.</p>
    <div class="grid">
      {formula_cards}
    </div>
  </section>

  <section>
    <h2>5. PDF Figure/Table 추출 매니페스트</h2>
    <div class="danger">
      시각자료는 총 <strong>9개</strong>다. Figure 1~5와 Table 1~4를 모두 포함해야 하며, Table 3은 기존 파일에서 빠져 있었으므로 반드시 보강한다. crop 기준은 아래 좌표를 우선 사용하고, 실제 브라우저 확인에서 잘림이 보이면 caption이 아닌 본체 방향으로만 조정한다.
    </div>
    <table>
      <thead><tr><th>항목</th><th>PDF 쪽</th><th>배치 위치</th><th>내용</th><th>추출/재구성 지시</th></tr></thead>
      <tbody>
        {visual_rows}
      </tbody>
    </table>
  </section>

  <section>
    <h2>6. 원본 crop 미리보기</h2>
    <p>아래 이미지는 이 계획서 생성 시 PDF 원본에서 직접 렌더링한 crop이다. 다음 작업자는 01 파일에 같은 범위의 원본 이미지를 넣고, 표는 가능한 경우 HTML 표를 추가로 재구성한다.</p>
    <div class="visual-grid">
      {visual_cards}
    </div>
  </section>

  <section>
    <h2>7. 01 파일 완성 체크리스트</h2>
    <ul class="checklist">
      <li><span class="status">필수</span> 원문 섹션 순서: Abstract, 1~7, References, Appendix 순서가 유지되어야 한다.</li>
      <li><span class="status">필수</span> 모든 본문 번역 문단은 원문 토글이 가능해야 한다.</li>
      <li><span class="status">필수</span> Figure 1~5와 Table 1~4 총 9개 원본 crop 이미지가 모두 보여야 한다.</li>
      <li><span class="status">필수</span> Table 1~4는 가능하면 HTML 표로 재구성하고, 각 표 아래에 원본 이미지 보기 버튼을 둔다.</li>
      <li><span class="status">필수</span> 각 Figure/Table에는 쉬운 설명을 넣어 “무엇을 보여주는 자료인지” 바로 이해되게 한다.</li>
      <li><span class="status">필수</span> Attention, MultiHead, PE, learning rate schedule 수식은 변수 설명과 직관적 풀이를 포함한다.</li>
      <li><span class="status">검수</span> 브라우저에서 이미지가 실제로 보이는지 확인한다. base64 문자열만 있고 <code>&lt;img src="data:image..."&gt;</code>가 없으면 실패다.</li>
      <li><span class="status">검수</span> PDF 원문과 비교해 표가 잘리거나 주변 본문이 섞이지 않았는지 확인한다.</li>
    </ul>
  </section>

  <section>
    <h2>8. 02_분석리포트.html 작성 계획</h2>
    <p><code>02_분석리포트.html</code>은 번역본을 다시 요약하는 파일이 아니라, 논문의 주장·구조·실험·한계·후속 영향까지 분석하는 파일로 만든다. 01에서 정리한 원문 번역과 Figure/Table을 근거로 삼되, 독자가 “왜 이 논문이 Transformer의 출발점인지”를 이해하도록 해석 중심으로 작성한다.</p>
    <table>
      <thead><tr><th>분석 파트</th><th>작성 내용</th><th>근거 자료</th></tr></thead>
      <tbody>
        {report_rows}
      </tbody>
    </table>
    <div class="notice">
      02에는 최소한 구조 분석 다이어그램, Table 1 복잡도 비교 해석, Table 2~4 실험 결과 해석, 강점/한계/후속 영향 평가가 들어가야 한다. 원문 Figure/Table 이미지는 필요한 곳에 다시 보여주되, 01과 달리 분석 문맥에 필요한 핵심 자료만 선별 배치한다.
    </div>
  </section>

  <section>
    <h2>9. 03_핵심요약.html 작성 계획</h2>
    <p><code>03_핵심요약.html</code>은 빠르게 복습하는 치트시트다. 길게 설명하기보다 Transformer를 기억하는 데 필요한 구조, 수식, 숫자, 질문을 압축해서 보여준다. 모바일에서도 한 화면씩 읽히도록 짧은 카드와 표 중심으로 만든다.</p>
    <table>
      <thead><tr><th>요약 파트</th><th>작성 내용</th></tr></thead>
      <tbody>
        {summary_rows}
      </tbody>
    </table>
    <div class="notice">
      03은 “처음 보는 사람도 10분 안에 논문 핵심을 복습할 수 있는 파일”을 목표로 한다. 단, 마케팅형 랜딩 페이지가 아니라 실제 학습용 요약 화면이어야 하며, 핵심 구조와 수식은 반드시 포함한다.
    </div>
  </section>

  <section>
    <h2>10. 최종 검수 결과</h2>
    <p>이 00 계획서는 PDF 원본에서 직접 확인한 Figure/Table 목록을 기준으로 재작성되었다. 포함된 crop preview 수는 <strong>{len(VISUALS)}/9</strong>이고, 다음 01 재작성 작업에 필요한 원문 구조, 번역 규칙, 파트 요약 규칙, 수식 풀이 규칙, 시각자료 추출 기준을 모두 포함한다.</p>
    <p>추가로 02 분석리포트와 03 핵심요약의 작성 방향을 하단에 복원했으므로, w3 전체 산출물 흐름은 <code>00 계획서 → 01 한글번역 → 02 분석리포트 → 03 핵심요약</code> 순서로 이어진다.</p>
  </section>
</main>

<footer>
  생성 기준: attention_is_all_you_need.pdf · W3 재작성 계획서 · 표/그림 crop은 caption 제외 본체 기준
</footer>
</body>
</html>
"""


if __name__ == "__main__":
    OUT_PATH.write_text(build_html(), encoding="utf-8")
    print(OUT_PATH)
