# -*- coding: utf-8 -*-
"""
Word2Vec 논문 (Mikolov et al., 2013) PDF 생성 스크립트
- 한글 번역본
- 분석 리포트
- 핵심 요약
"""

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm, mm
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    HRFlowable, PageBreak, KeepTogether
)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY, TA_RIGHT
import os

# ── 폰트 등록 ──────────────────────────────────────────────────────────────
FONT_PATH = r"C:\Windows\Fonts\malgun.ttf"
FONT_BOLD_PATH = r"C:\Windows\Fonts\malgunbd.ttf"

pdfmetrics.registerFont(TTFont("Malgun", FONT_PATH))
pdfmetrics.registerFont(TTFont("MalgunBd", FONT_BOLD_PATH))

OUTPUT_DIR = r"c:\_proj\study_for_article_of_ai\w1"

# ── 공통 스타일 헬퍼 ──────────────────────────────────────────────────────

def make_styles():
    styles = {}
    base = dict(fontName="Malgun", fontSize=10, leading=18, spaceAfter=6)
    bold_base = dict(fontName="MalgunBd", fontSize=10, leading=18, spaceAfter=6)

    styles["normal"] = ParagraphStyle("KNormal", **base, alignment=TA_JUSTIFY)
    styles["bold"] = ParagraphStyle("KBold", **bold_base)
    styles["h1"] = ParagraphStyle("KH1", fontName="MalgunBd", fontSize=18, leading=26,
                                   spaceAfter=12, spaceBefore=20, textColor=colors.HexColor("#1a3a5c"))
    styles["h2"] = ParagraphStyle("KH2", fontName="MalgunBd", fontSize=14, leading=20,
                                   spaceAfter=8, spaceBefore=14, textColor=colors.HexColor("#1a3a5c"))
    styles["h3"] = ParagraphStyle("KH3", fontName="MalgunBd", fontSize=12, leading=18,
                                   spaceAfter=6, spaceBefore=10, textColor=colors.HexColor("#2e5d8e"))
    styles["h4"] = ParagraphStyle("KH4", fontName="MalgunBd", fontSize=11, leading=16,
                                   spaceAfter=4, spaceBefore=8, textColor=colors.HexColor("#2e5d8e"))
    styles["caption"] = ParagraphStyle("KCaption", fontName="MalgunBd", fontSize=9, leading=14,
                                        alignment=TA_CENTER, textColor=colors.HexColor("#444444"))
    styles["formula"] = ParagraphStyle("KFormula", fontName="Malgun", fontSize=10, leading=16,
                                        leftIndent=40, rightIndent=40, spaceBefore=8, spaceAfter=8,
                                        backColor=colors.HexColor("#f0f4f8"),
                                        borderPad=6, borderColor=colors.HexColor("#bbccdd"),
                                        borderWidth=1, borderRadius=4)
    styles["formula_explain"] = ParagraphStyle("KFormulaEx", fontName="Malgun", fontSize=9,
                                                leading=15, leftIndent=40, rightIndent=20,
                                                textColor=colors.HexColor("#333333"),
                                                spaceAfter=10)
    styles["bullet"] = ParagraphStyle("KBullet", fontName="Malgun", fontSize=10, leading=18,
                                       leftIndent=20, bulletIndent=5, spaceAfter=4,
                                       alignment=TA_JUSTIFY)
    styles["indent"] = ParagraphStyle("KIndent", fontName="Malgun", fontSize=10, leading=18,
                                       leftIndent=20, spaceAfter=4, alignment=TA_JUSTIFY)
    styles["cover_title"] = ParagraphStyle("CoverTitle", fontName="MalgunBd", fontSize=22,
                                            leading=30, alignment=TA_CENTER,
                                            textColor=colors.HexColor("#1a3a5c"), spaceAfter=10)
    styles["cover_sub"] = ParagraphStyle("CoverSub", fontName="MalgunBd", fontSize=14,
                                          leading=20, alignment=TA_CENTER,
                                          textColor=colors.HexColor("#2e5d8e"), spaceAfter=8)
    styles["cover_info"] = ParagraphStyle("CoverInfo", fontName="Malgun", fontSize=10,
                                           leading=18, alignment=TA_CENTER,
                                           textColor=colors.HexColor("#555555"))
    styles["box_title"] = ParagraphStyle("BoxTitle", fontName="MalgunBd", fontSize=11,
                                          leading=16, textColor=colors.HexColor("#1a3a5c"))
    styles["small"] = ParagraphStyle("KSmall", fontName="Malgun", fontSize=9, leading=14,
                                      textColor=colors.HexColor("#555555"), spaceAfter=4)
    styles["highlight"] = ParagraphStyle("KHighlight", fontName="Malgun", fontSize=10,
                                          leading=18, leftIndent=10, rightIndent=10,
                                          backColor=colors.HexColor("#fff9e6"),
                                          borderPad=6, borderColor=colors.HexColor("#e6c000"),
                                          borderWidth=1, spaceAfter=8, spaceBefore=4,
                                          alignment=TA_JUSTIFY)
    return styles

def hr():
    return HRFlowable(width="100%", thickness=1, color=colors.HexColor("#ccddee"), spaceAfter=6)

def make_cover_box(title, subtitle, date_str, doc_type, styles):
    """커버 페이지용 박스 구성 요소 반환"""
    elements = []
    elements.append(Spacer(1, 3*cm))
    # 상단 구분선
    elements.append(HRFlowable(width="100%", thickness=3, color=colors.HexColor("#1a3a5c")))
    elements.append(Spacer(1, 0.5*cm))
    elements.append(Paragraph(doc_type, styles["cover_sub"]))
    elements.append(Spacer(1, 0.4*cm))
    elements.append(Paragraph(title, styles["cover_title"]))
    elements.append(Spacer(1, 0.3*cm))
    elements.append(Paragraph(subtitle, styles["cover_sub"]))
    elements.append(Spacer(1, 0.5*cm))
    elements.append(HRFlowable(width="100%", thickness=3, color=colors.HexColor("#1a3a5c")))
    elements.append(Spacer(1, 1*cm))
    elements.append(Paragraph(date_str, styles["cover_info"]))
    elements.append(Paragraph("원본: arXiv:1310.4546v1 [cs.CL] 16 Oct 2013", styles["cover_info"]))
    elements.append(Paragraph("저자: Tomas Mikolov, Ilya Sutskever, Kai Chen, Greg Corrado, Jeffrey Dean", styles["cover_info"]))
    elements.append(Paragraph("소속: Google Inc.", styles["cover_info"]))
    return elements


# ══════════════════════════════════════════════════════════════════════════════
# 문서 1: 한글 번역
# ══════════════════════════════════════════════════════════════════════════════

def build_translation():
    S = make_styles()
    path = os.path.join(OUTPUT_DIR, "01_한글번역.pdf")
    doc = SimpleDocTemplate(path, pagesize=A4,
                            rightMargin=2.5*cm, leftMargin=2.5*cm,
                            topMargin=2.5*cm, bottomMargin=2.5*cm,
                            title="한글번역 - 단어와 구문의 분산 표현과 합성성",
                            author="GitHub Copilot 번역")
    E = []  # elements

    # ── 표지 ──
    E += make_cover_box(
        "단어와 구문의 분산 표현과 그 합성성",
        "Distributed Representations of Words and Phrases and their Compositionality",
        "작성일: 2026년 5월 28일",
        "【 한글 번역본 】",
        S
    )
    E.append(PageBreak())

    # ── 목차 ──
    E.append(Paragraph("목차", S["h1"]))
    toc_data = [
        ["섹션", "제목", "내용 요약"],
        ["초록", "Abstract", "연구 목적과 주요 기여 요약"],
        ["1절", "서론", "배경, Skip-gram 모델 소개"],
        ["2절", "Skip-gram 모델", "수식 및 학습 방법 설명"],
        ["2.1", "계층적 소프트맥스", "트리 기반 효율적 확률 계산"],
        ["2.2", "부정 샘플링", "NEG 알고리즘 설명"],
        ["2.3", "빈번 단어 서브샘플링", "학습 속도 개선 기법"],
        ["3절", "실험 결과", "모델 성능 비교 표"],
        ["4절", "구문 학습", "구문 탐지 및 벡터 표현"],
        ["4.1", "구문 Skip-gram 결과", "구문 유추 태스크 성능"],
        ["5절", "덧셈 합성성", "벡터 덧셈의 의미론적 특성"],
        ["6절", "기존 연구와 비교", "타 모델 대비 성능 비교"],
        ["7절", "결론", "핵심 기여 및 향후 연구"],
    ]
    t = Table(toc_data, colWidths=[2*cm, 4*cm, 9.5*cm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#1a3a5c")),
        ("TEXTCOLOR", (0,0), (-1,0), colors.white),
        ("FONTNAME", (0,0), (-1,-1), "Malgun"),
        ("FONTNAME", (0,0), (-1,0), "MalgunBd"),
        ("FONTSIZE", (0,0), (-1,-1), 9),
        ("GRID", (0,0), (-1,-1), 0.5, colors.HexColor("#aaaaaa")),
        ("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.HexColor("#f9fafb"), colors.white]),
        ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
        ("TOPPADDING", (0,0), (-1,-1), 6),
        ("BOTTOMPADDING", (0,0), (-1,-1), 6),
        ("LEFTPADDING", (0,0), (-1,-1), 8),
    ]))
    E.append(t)
    E.append(PageBreak())

    # ── 초록 ──
    E.append(Paragraph("초록 (Abstract)", S["h1"]))
    E.append(hr())
    E.append(Paragraph(
        "최근에 소개된 <b>연속 Skip-gram 모델(Continuous Skip-gram Model)</b>은 다수의 정확한 구문론적(syntactic) 및 의미론적(semantic) 단어 관계를 포착하는 고품질 분산 벡터 표현(distributed vector representations)을 효율적으로 학습하는 방법입니다. 본 논문에서는 벡터의 품질과 학습 속도를 모두 향상시키는 여러 확장 기법을 제시합니다.",
        S["normal"]))
    E.append(Paragraph(
        "빈번한 단어의 서브샘플링(subsampling)을 통해 상당한 속도 향상을 얻고, 덜 빈번한 단어의 표현도 더욱 규칙적으로 학습할 수 있습니다. 또한 계층적 소프트맥스(hierarchical softmax)의 간단한 대안으로 <b>부정 샘플링(negative sampling)</b>을 설명합니다.",
        S["normal"]))
    E.append(Paragraph(
        "단어 표현의 본질적인 한계는 단어 순서에 무관하며 관용구(idiomatic phrases)를 표현할 수 없다는 점입니다. 예를 들어 'Canada'와 'Air'의 의미를 단순히 합쳐도 'Air Canada'라는 항공사 이름의 의미를 얻을 수 없습니다. 이러한 문제에 동기를 받아, 텍스트에서 구문(phrases)을 찾는 간단한 방법을 제시하고, 수백만 개의 구문에 대해 좋은 벡터 표현을 학습하는 것이 가능함을 보입니다.",
        S["normal"]))
    E.append(Spacer(1, 0.3*cm))

    # ── 1절 서론 ──
    E.append(Paragraph("1절. 서론 (Introduction)", S["h1"]))
    E.append(hr())
    E.append(Paragraph(
        "벡터 공간에서의 단어 분산 표현(Distributed representations of words)은 유사한 단어들을 그룹화함으로써 자연어 처리(NLP) 태스크에서 학습 알고리즘의 성능을 향상시키는 데 도움이 됩니다. 단어 표현의 초기 사용은 1986년 Rumelhart, Hinton, Williams의 연구로 거슬러 올라갑니다. 이 아이디어는 이후 통계적 언어 모델링에 상당한 성공을 거두며 적용되었습니다.",
        S["normal"]))
    E.append(Paragraph(
        "최근 Mikolov 등은 Skip-gram 모델(Skip-gram Model)을 소개했는데, 이는 대규모 비구조화 텍스트 데이터에서 고품질 단어 벡터 표현을 효율적으로 학습하는 방법입니다. 이전에 사용된 대부분의 신경망 아키텍처와 달리, Skip-gram 모델의 학습은 밀집 행렬 곱셈(dense matrix multiplication)을 포함하지 않습니다. 이로 인해 학습이 매우 효율적입니다: 최적화된 단일 머신 구현은 하루에 1,000억 단어 이상을 학습할 수 있습니다.",
        S["normal"]))
    E.append(Paragraph(
        "신경망을 사용하여 계산된 단어 표현은 학습된 벡터가 많은 언어적 규칙성과 패턴을 명시적으로 인코딩하기 때문에 매우 흥미롭습니다. 놀랍게도 이러한 패턴 중 많은 부분이 선형 변환(linear translations)으로 표현될 수 있습니다. 예를 들어, 벡터 계산 vec('Madrid') − vec('Spain') + vec('France')의 결과는 다른 어떤 단어 벡터보다 vec('Paris')에 더 가깝습니다.",
        S["normal"]))

    E.append(Paragraph(
        "본 논문에서는 원래 Skip-gram 모델의 여러 확장을 제시합니다:",
        S["normal"]))
    E.append(Paragraph("• 학습 중 빈번한 단어의 서브샘플링을 통해 상당한 속도 향상(약 2x~10x)과 덜 빈번한 단어 표현의 정확도 향상",
                        S["bullet"]))
    E.append(Paragraph("• 더 빠른 학습과 빈번한 단어에 대한 더 나은 벡터 표현을 제공하는 노이즈 대조 추정(NCE)의 단순화 변형인 부정 샘플링",
                        S["bullet"]))
    E.append(Paragraph("• 단어 기반에서 구문 기반 모델로의 확장: 구문을 개별 토큰으로 처리하는 방법 제시",
                        S["bullet"]))
    E.append(Spacer(1, 0.3*cm))

    # ── 2절 Skip-gram 모델 ──
    E.append(Paragraph("2절. Skip-gram 모델 (The Skip-gram Model)", S["h1"]))
    E.append(hr())
    E.append(Paragraph(
        "Skip-gram 모델의 학습 목표는 문장이나 문서에서 주변 단어들을 예측하는 데 유용한 단어 표현을 찾는 것입니다. 좀 더 공식적으로, 학습 단어들의 시퀀스 w₁, w₂, w₃, ..., w_T가 주어졌을 때, Skip-gram 모델의 목표는 평균 로그 확률을 최대화하는 것입니다:",
        S["normal"]))

    # 수식 1
    E.append(Paragraph(
        "【 수식 1: Skip-gram 목적 함수 】\n\n"
        "  (1/T) × Σ(t=1 to T) Σ(-c ≤ j ≤ c, j≠0) log p(w(t+j) | w(t))",
        S["formula"]))
    E.append(Paragraph(
        "🔍 수식 설명 (쉬운 말로):\n"
        "T = 전체 학습 단어 수, c = 문맥 창 크기(얼마나 앞뒤 단어를 볼지), "
        "w(t) = 현재 단어, w(t+j) = 현재 단어 앞뒤의 단어.\n"
        "이 수식은 '주어진 단어 w(t)로부터 그 주변 단어들이 나타날 확률의 합계를 최대화하라'는 의미입니다. "
        "쉽게 말해 모델이 한 단어를 보고 그 단어 주변에 어떤 단어들이 오는지 잘 맞추도록 학습시키는 공식입니다.",
        S["formula_explain"]))

    E.append(Paragraph(
        "여기서 c는 학습 문맥의 크기입니다(중심 단어 w_t의 함수가 될 수 있음). c가 클수록 더 많은 학습 예시가 생성되어 더 높은 정확도를 달성할 수 있지만, 학습 시간이 증가합니다. 기본 Skip-gram 공식은 소프트맥스(softmax) 함수를 사용하여 p(w_(t+j)|w_t)를 정의합니다:",
        S["normal"]))

    # 수식 2
    E.append(Paragraph(
        "【 수식 2: 소프트맥스 확률 】\n\n"
        "  p(w_O | w_I) = exp(v'_wO · v_wI) / Σ(w=1 to W) exp(v'_w · v_wI)",
        S["formula"]))
    E.append(Paragraph(
        "🔍 수식 설명 (쉬운 말로):\n"
        "v_w = 단어 w의 '입력' 벡터, v'_w = 단어 w의 '출력' 벡터, W = 어휘 크기.\n"
        "이 수식은 입력 단어 w_I가 주어졌을 때 출력 단어 w_O가 나타날 확률을 계산합니다. "
        "분자(위쪽)는 두 단어가 얼마나 관련 있는지를 나타내고, 분모(아래쪽)는 모든 단어에 대해 같은 값을 더해 확률의 합이 1이 되도록 정규화합니다. "
        "문제는 분모 계산에 전체 어휘(10만~1000만 단어)가 필요해 너무 느리다는 것입니다.",
        S["formula_explain"]))

    # 2.1 계층적 소프트맥스
    E.append(Paragraph("2.1 계층적 소프트맥스 (Hierarchical Softmax)", S["h2"]))
    E.append(Paragraph(
        "전체 소프트맥스의 계산 효율적인 근사법이 계층적 소프트맥스입니다. 신경망 언어 모델의 맥락에서 Morin과 Bengio가 최초로 도입했습니다. 주요 장점은 확률 분포를 얻기 위해 신경망에서 W개의 출력 노드를 평가할 필요 없이 약 log₂(W)개의 노드만 평가하면 된다는 것입니다.",
        S["normal"]))
    E.append(Paragraph(
        "계층적 소프트맥스는 W개의 단어를 잎(leaves)으로 하고, 각 노드가 자식 노드들의 상대적 확률을 명시적으로 표현하는 이진 트리(binary tree) 표현을 출력 레이어로 사용합니다.",
        S["normal"]))

    # 수식 3
    E.append(Paragraph(
        "【 수식 3: 계층적 소프트맥스 확률 】\n\n"
        "  p(w | w_I) = Π(j=1 to L(w)-1) σ( [[n(w,j+1) = ch(n(w,j))]] · v'_n(w,j) · v_wI )",
        S["formula"]))
    E.append(Paragraph(
        "🔍 수식 설명 (쉬운 말로):\n"
        "이진 트리를 나무라고 생각하면, 뿌리(root)에서 출발해서 원하는 단어(잎)까지 내려가는 길이 있습니다. "
        "L(w) = 뿌리에서 단어 w까지의 경로 길이, n(w,j) = 경로 위의 j번째 노드.\n"
        "σ(x) = 1/(1+e^(-x)) 는 시그모이드 함수로, 어떤 값을 0~1 사이의 확률로 변환합니다.\n"
        "[[조건]] 은 조건이 참이면 +1, 거짓이면 -1을 반환합니다.\n"
        "즉, 이 공식은 트리의 각 분기점(왼쪽/오른쪽 선택)에서의 확률을 모두 곱해서 최종 확률을 구합니다. "
        "이렇게 하면 W번 계산할 것을 log₂(W)번만 계산해도 됩니다. (1백만 단어라면 100만번→20번으로 단축)",
        S["formula_explain"]))

    E.append(Paragraph(
        "우리의 연구에서는 이진 허프만 트리(binary Huffman tree)를 사용합니다. 허프만 트리는 빈번한 단어에 짧은 코드를 할당하여 학습이 빠릅니다.",
        S["normal"]))

    # 2.2 부정 샘플링
    E.append(Paragraph("2.2 부정 샘플링 (Negative Sampling)", S["h2"]))
    E.append(Paragraph(
        "계층적 소프트맥스의 대안은 Gutmann과 Hyvarinen이 도입하고 Mnih와 Teh가 언어 모델링에 적용한 노이즈 대조 추정(Noise Contrastive Estimation, NCE)입니다. NCE는 좋은 모델이 로지스틱 회귀(logistic regression)를 통해 데이터를 노이즈와 구별할 수 있어야 한다고 가정합니다.",
        S["normal"]))
    E.append(Paragraph(
        "우리는 NCE를 단순화한 부정 샘플링(NEG)을 다음 목적 함수로 정의합니다:",
        S["normal"]))

    # 수식 4
    E.append(Paragraph(
        "【 수식 4: 부정 샘플링 목적 함수 】\n\n"
        "  log σ(v'_wO · v_wI) + Σ(i=1 to k) E[log σ(-v'_wi · v_wI)]",
        S["formula"]))
    E.append(Paragraph(
        "🔍 수식 설명 (쉬운 말로):\n"
        "k = 부정 샘플(negative sample) 수, P_n(w) = 노이즈 분포(noise distribution).\n"
        "이 공식은 두 부분으로 구성됩니다:\n"
        "  ① log σ(v'_wO · v_wI): 실제로 함께 등장하는 단어 쌍(긍정 샘플)의 확률을 높이는 항\n"
        "  ② Σ log σ(-v'_wi · v_wI): 실제로 함께 등장하지 않는 단어 쌍(부정 샘플, k개)의 확률을 낮추는 항\n"
        "쉽게 말해: 'France'와 'Paris'는 자주 함께 나오니까 가까이 두고, 'France'와 'banana'는 무관하니까 멀리 두도록 학습합니다. "
        "k=5~20이 소규모 데이터셋에, k=2~5가 대규모 데이터셋에 적합합니다.",
        S["formula_explain"]))

    E.append(Paragraph(
        "NCE와 NEG 모두 노이즈 분포 P_n(w)를 자유 파라미터로 가집니다. 유니그램 분포 U(w)를 3/4제곱한 값(U(w)^(3/4)/Z)이 유니그램 및 균등 분포보다 유의미하게 우수한 성능을 보였습니다.",
        S["normal"]))

    # 2.3 빈번 단어 서브샘플링
    E.append(Paragraph("2.3 빈번 단어 서브샘플링 (Subsampling of Frequent Words)", S["h2"]))
    E.append(Paragraph(
        "매우 큰 코퍼스(corpus, 학습 텍스트 집합)에서 가장 빈번한 단어들('in', 'the', 'a' 등)은 수억 번 등장할 수 있습니다. 이러한 단어들은 일반적으로 희귀한 단어들보다 정보 가치가 낮습니다. 예를 들어 Skip-gram 모델은 'France'와 'Paris'의 공출현에서 이득을 얻지만, 'France'와 'the'의 빈번한 공출현에서는 거의 이득을 얻지 못합니다.",
        S["normal"]))

    # 수식 5
    E.append(Paragraph(
        "【 수식 5: 서브샘플링 확률 】\n\n"
        "  P(w_i) = 1 - √(t / f(w_i))",
        S["formula"]))
    E.append(Paragraph(
        "🔍 수식 설명 (쉬운 말로):\n"
        "f(w_i) = 단어 w_i의 출현 빈도(전체 단어 중 비율), t = 임계값(약 10^-5 = 0.00001).\n"
        "이 수식은 단어를 학습에서 제외(버릴)할 확률을 계산합니다. P(w_i)가 클수록 그 단어를 버릴 가능성이 높습니다.\n"
        "예: 'the'처럼 매우 자주 나오는 단어는 f(w_i)가 크면, √(t/f)가 매우 작아지므로 P≈1, 즉 거의 항상 제거됩니다.\n"
        "희귀한 단어는 f(w_i)가 작으면, √(t/f)>1이 되어 P가 음수→P=0, 즉 절대 제거되지 않습니다.\n"
        "효과: 학습 속도를 수배 높이고, 희귀 단어의 표현 정확도도 함께 향상시킵니다.",
        S["formula_explain"]))

    E.append(PageBreak())

    # ── 3절 실험 결과 ──
    E.append(Paragraph("3절. 실험 결과 (Empirical Results)", S["h1"]))
    E.append(hr())
    E.append(Paragraph(
        "이 섹션에서는 계층적 소프트맥스(HS), 노이즈 대조 추정(NCE), 부정 샘플링(NEG), 그리고 학습 단어의 서브샘플링을 평가합니다. Mikolov 등이 소개한 유추 추론(analogical reasoning) 태스크를 사용했습니다. 이 태스크는 'Germany : Berlin :: France : ?'와 같은 유추 문제로 구성되며, vec(x)가 코사인 거리 기준으로 vec('Berlin') - vec('Germany') + vec('France')에 가장 가까운 벡터 x를 찾아 해결합니다.",
        S["normal"]))
    E.append(Paragraph(
        "학습 데이터로는 다양한 뉴스 기사(10억 단어)로 구성된 구글 내부 데이터셋을 사용했습니다. 학습 데이터에서 5회 미만으로 등장한 단어들은 어휘에서 제외하여 692K 크기의 어휘가 만들어졌습니다.",
        S["normal"]))

    # 표 1
    E.append(Paragraph("표 1. 다양한 Skip-gram 300차원 모델의 유추 추론 정확도", S["caption"]))
    table1_data = [
        ["방법 (Method)", "시간 (분)", "구문론적 (%)", "의미론적 (%)", "전체 정확도 (%)"],
        ["NEG-5", "38", "63", "54", "59"],
        ["NEG-15", "97", "63", "58", "61"],
        ["HS-Huffman", "41", "53", "40", "47"],
        ["NCE-5", "38", "60", "45", "53"],
        ["── 서브샘플링(10⁻⁵) 적용 후 ──", "", "", "", ""],
        ["NEG-5 + 서브샘플링", "14", "61", "58", "60"],
        ["NEG-15 + 서브샘플링", "36", "61", "61", "61 ★"],
        ["HS-Huffman + 서브샘플링", "21", "52", "59", "55"],
    ]
    t1 = Table(table1_data, colWidths=[4.5*cm, 2*cm, 2.5*cm, 2.5*cm, 3*cm])
    t1.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#1a3a5c")),
        ("TEXTCOLOR", (0,0), (-1,0), colors.white),
        ("FONTNAME", (0,0), (-1,-1), "Malgun"),
        ("FONTNAME", (0,0), (-1,0), "MalgunBd"),
        ("FONTSIZE", (0,0), (-1,-1), 9),
        ("ALIGN", (1,0), (-1,-1), "CENTER"),
        ("GRID", (0,0), (-1,-1), 0.5, colors.HexColor("#aaaaaa")),
        ("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.HexColor("#f9fafb"), colors.white]),
        ("BACKGROUND", (0,5), (-1,5), colors.HexColor("#e8eef4")),
        ("SPAN", (0,5), (-1,5)),
        ("FONTNAME", (0,5), (-1,5), "MalgunBd"),
        ("ALIGN", (0,5), (-1,5), "CENTER"),
        ("TOPPADDING", (0,0), (-1,-1), 5),
        ("BOTTOMPADDING", (0,0), (-1,-1), 5),
    ]))
    E.append(t1)
    E.append(Spacer(1, 0.3*cm))
    E.append(Paragraph(
        "결과 해석: 부정 샘플링(NEG)이 계층적 소프트맥스(HS)보다 유추 추론 태스크에서 우수한 성능을 보이며, NCE보다도 약간 더 나은 성능을 보입니다. 빈번한 단어의 서브샘플링은 학습 속도를 수배 향상시키고 단어 표현을 더욱 정확하게 만듭니다.",
        S["normal"]))

    E.append(PageBreak())

    # ── 4절 구문 학습 ──
    E.append(Paragraph("4절. 구문 학습 (Learning Phrases)", S["h1"]))
    E.append(hr())
    E.append(Paragraph(
        "앞서 논의했듯이, 많은 구문들은 개별 단어들의 의미를 단순히 합친 것이 아닌 독자적인 의미를 가집니다. 구문의 벡터 표현을 학습하기 위해 먼저 자주 함께 등장하면서 다른 맥락에서는 드물게 등장하는 단어들을 찾습니다. 예를 들어 'New York Times'와 'Toronto Maple Leafs'는 학습 데이터에서 고유 토큰으로 대체되지만, 'this is'와 같은 바이그램은 변경되지 않습니다.",
        S["normal"]))

    # 수식 6
    E.append(Paragraph(
        "【 수식 6: 구문 점수 함수 】\n\n"
        "  score(w_i, w_j) = (count(w_i w_j) - δ) / (count(w_i) × count(w_j))",
        S["formula"]))
    E.append(Paragraph(
        "🔍 수식 설명 (쉬운 말로):\n"
        "count(w_i w_j) = 두 단어 w_i와 w_j가 연속으로 나온 횟수\n"
        "count(w_i) = 단어 w_i가 나온 전체 횟수\n"
        "δ = 할인 계수(discounting coefficient): 매우 드문 단어들로만 이루어진 구문이 과도하게 많이 생기는 것을 방지\n\n"
        "이 점수가 높을수록 두 단어가 '구문'으로 묶일 가능성이 높습니다. "
        "예: 'New York'는 함께 자주 나오고 단독으로도 자주 나오지만, 점수 계산시 함께 나오는 비율이 높아 구문으로 인식됩니다. "
        "임계값(threshold) 이상인 바이그램이 구문으로 사용됩니다. 보통 2~4회 반복 적용하여 더 긴 구문을 형성합니다.",
        S["formula_explain"]))

    E.append(Paragraph("4.1 구문 Skip-gram 결과 (Phrase Skip-Gram Results)", S["h2"]))
    E.append(Paragraph(
        "구문 유추 태스크의 정확도를 최대화하기 위해 약 330억 단어의 데이터셋을 사용했습니다. 계층적 소프트맥스, 1000차원 벡터, 전체 문장을 맥락으로 사용하여 72%의 정확도를 달성했습니다.",
        S["normal"]))

    # 표 3
    E.append(Paragraph("표 3. 구문 유추 데이터셋에서의 Skip-gram 모델 정확도", S["caption"]))
    table3_data = [
        ["방법", "차원수", "서브샘플링 없음 (%)", "10⁻⁵ 서브샘플링 (%)"],
        ["NEG-5", "300", "24", "27"],
        ["NEG-15", "300", "27", "42"],
        ["HS-Huffman", "300", "19", "47 ★"],
    ]
    t3 = Table(table3_data, colWidths=[3.5*cm, 2.5*cm, 4.5*cm, 5*cm])
    t3.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#1a3a5c")),
        ("TEXTCOLOR", (0,0), (-1,0), colors.white),
        ("FONTNAME", (0,0), (-1,-1), "Malgun"),
        ("FONTNAME", (0,0), (-1,0), "MalgunBd"),
        ("FONTSIZE", (0,0), (-1,-1), 9),
        ("ALIGN", (1,0), (-1,-1), "CENTER"),
        ("GRID", (0,0), (-1,-1), 0.5, colors.HexColor("#aaaaaa")),
        ("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.HexColor("#f9fafb"), colors.white]),
        ("TOPPADDING", (0,0), (-1,-1), 5),
        ("BOTTOMPADDING", (0,0), (-1,-1), 5),
    ]))
    E.append(t3)
    E.append(Spacer(1, 0.3*cm))

    E.append(PageBreak())

    # ── 5절 덧셈 합성성 ──
    E.append(Paragraph("5절. 덧셈 합성성 (Additive Compositionality)", S["h1"]))
    E.append(hr())
    E.append(Paragraph(
        "Skip-gram 모델이 학습한 단어 및 구문 표현이 선형 구조를 나타내어 간단한 벡터 산술로 정확한 유추 추론이 가능함을 보였습니다. 흥미롭게도 Skip-gram 표현은 원소별 덧셈(element-wise addition)으로 의미 있게 단어를 결합할 수 있는 또 다른 종류의 선형 구조를 나타냅니다.",
        S["normal"]))
    E.append(Paragraph(
        "벡터의 덧셈 특성은 학습 목표를 검토함으로써 설명될 수 있습니다. 단어 벡터가 소프트맥스 비선형성의 입력과 선형 관계에 있기 때문에, 벡터들은 단어가 등장하는 맥락의 분포를 나타낸다고 볼 수 있습니다. 이 값들은 출력 레이어에서 계산된 확률과 로그 관계에 있으므로, 두 단어 벡터의 합은 두 맥락 분포의 곱에 해당합니다.",
        S["normal"]))

    # 예시 표
    E.append(Paragraph("표 5의 예시: 벡터 덧셈 합성성", S["caption"]))
    table5_data = [
        ["벡터 덧셈", "가장 가까운 결과들"],
        ["Czech + currency\n(체코 + 통화)", "koruna (코루나), Check crown, Polish zolty"],
        ["Vietnam + capital\n(베트남 + 수도)", "Hanoi (하노이), Ho Chi Minh City, Viet Nam"],
        ["Germany + airlines\n(독일 + 항공사)", "airline Lufthansa, carrier Lufthansa, Lufthansa"],
        ["Russian + river\n(러시아 + 강)", "Moscow, Volga River (볼가 강), upriver"],
        ["French + actress\n(프랑스 + 여배우)", "Juliette Binoche, Vanessa Paradis, Charlotte Gainsbourg"],
    ]
    t5 = Table(table5_data, colWidths=[5*cm, 10.5*cm])
    t5.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#1a3a5c")),
        ("TEXTCOLOR", (0,0), (-1,0), colors.white),
        ("FONTNAME", (0,0), (-1,-1), "Malgun"),
        ("FONTNAME", (0,0), (-1,0), "MalgunBd"),
        ("FONTSIZE", (0,0), (-1,-1), 9),
        ("GRID", (0,0), (-1,-1), 0.5, colors.HexColor("#aaaaaa")),
        ("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.HexColor("#f9fafb"), colors.white]),
        ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
        ("TOPPADDING", (0,0), (-1,-1), 6),
        ("BOTTOMPADDING", (0,0), (-1,-1), 6),
    ]))
    E.append(t5)

    # ── 6절 기존 연구와 비교 ──
    E.append(Paragraph("6절. 기존 발표 단어 표현과의 비교 (Comparison to Published Word Representations)", S["h1"]))
    E.append(hr())
    E.append(Paragraph(
        "이전에 신경망 기반 단어 표현 연구를 수행한 많은 저자들이 결과 모델을 공개했습니다. 가장 잘 알려진 저자들로는 Collobert와 Weston, Turian 등, Mnih와 Hinton이 있습니다. Mikolov 등은 이미 단어 유추 태스크에서 이러한 단어 표현들을 평가했으며, Skip-gram 모델이 큰 차이로 최고의 성능을 달성했습니다.",
        S["normal"]))

    E.append(Paragraph(
        "대규모 코퍼스에서 학습된 대형 Skip-gram 모델은 모든 다른 모델을 학습된 표현의 품질에서 눈에 띄게 능가했습니다. 이는 부분적으로 이 모델이 약 300억 단어로 학습되었다는 사실에 기인할 수 있는데, 이는 이전 연구에서 사용된 일반적인 크기보다 2~3 배 이상 많은 데이터입니다. 흥미롭게도 학습 세트가 훨씬 크지만, Skip-gram 모델의 학습 시간은 이전 모델 아키텍처에 필요한 시간 복잡도의 일부에 불과합니다.",
        S["normal"]))

    # ── 7절 결론 ──
    E.append(Paragraph("7절. 결론 (Conclusion)", S["h1"]))
    E.append(hr())
    E.append(Paragraph("이 연구의 주요 기여는 다음과 같습니다:", S["normal"]))
    contributions = [
        "Skip-gram 모델로 단어와 구문의 분산 표현을 학습하는 방법을 제시하고, 이 표현들이 정확한 유추 추론을 가능하게 하는 선형 구조를 가짐을 증명",
        "계산적으로 효율적인 모델 아키텍처 덕분에 이전에 발표된 모델들보다 수십 배 더 많은 데이터로 학습 성공",
        "빈번한 단어의 서브샘플링이 더 빠른 학습과 희귀 단어의 더 나은 표현을 모두 가져온다는 것을 발견",
        "부정 샘플링(Negative Sampling) 알고리즘 제안 - 특히 빈번한 단어에 대해 정확한 표현을 학습하는 매우 간단한 학습 방법",
        "단어 벡터를 단순한 벡터 덧셈으로 의미 있게 결합할 수 있다는 흥미로운 결과 도출",
    ]
    for i, c in enumerate(contributions):
        E.append(Paragraph(f"  {i+1}. {c}", S["bullet"]))
    E.append(Spacer(1, 0.3*cm))
    E.append(Paragraph(
        "학습 알고리즘의 선택과 하이퍼파라미터 선택은 태스크별 결정 사항입니다. 실험에서 성능에 영향을 미치는 가장 중요한 결정은 모델 아키텍처의 선택, 벡터 크기, 서브샘플링 비율, 학습 창 크기입니다.",
        S["normal"]))

    doc.build(E)
    print(f"✅ 번역 PDF 생성 완료: {path}")
    return path


# ══════════════════════════════════════════════════════════════════════════════
# 문서 2: 분석 리포트
# ══════════════════════════════════════════════════════════════════════════════

def build_analysis():
    S = make_styles()
    path = os.path.join(OUTPUT_DIR, "02_분석리포트.pdf")
    doc = SimpleDocTemplate(path, pagesize=A4,
                            rightMargin=2.5*cm, leftMargin=2.5*cm,
                            topMargin=2.5*cm, bottomMargin=2.5*cm,
                            title="분석 리포트 - Word2Vec 논문",
                            author="GitHub Copilot 분석")
    E = []

    # ── 표지 ──
    E += make_cover_box(
        "논문 분석 리포트",
        "Distributed Representations of Words and Phrases and their Compositionality",
        "작성일: 2026년 5월 28일",
        "【 학술 논문 분석 리포트 】",
        S
    )
    E.append(PageBreak())

    # ── 1. 논문 개요 ──
    E.append(Paragraph("1. 논문 개요", S["h1"]))
    E.append(hr())
    info_data = [
        ["항목", "내용"],
        ["논문 제목", "Distributed Representations of Words and Phrases and their Compositionality"],
        ["저자", "Tomas Mikolov, Ilya Sutskever, Kai Chen, Greg Corrado, Jeffrey Dean"],
        ["소속", "Google Inc., Mountain View"],
        ["게재", "arXiv:1310.4546v1 [cs.CL], 2013년 10월 16일"],
        ["분야", "자연어 처리(NLP), 딥러닝, 단어 임베딩(Word Embedding)"],
        ["핵심 키워드", "Word2Vec, Skip-gram, 부정 샘플링, 분산 표현, 구문 벡터"],
        ["인용 횟수(추정)", "약 20,000회 이상 (AI 분야 최다 인용 논문 중 하나)"],
    ]
    ti = Table(info_data, colWidths=[3.5*cm, 12*cm])
    ti.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#1a3a5c")),
        ("TEXTCOLOR", (0,0), (-1,0), colors.white),
        ("FONTNAME", (0,0), (-1,-1), "Malgun"),
        ("FONTNAME", (0,0), (0,-1), "MalgunBd"),
        ("FONTNAME", (0,0), (-1,0), "MalgunBd"),
        ("FONTSIZE", (0,0), (-1,-1), 9),
        ("GRID", (0,0), (-1,-1), 0.5, colors.HexColor("#aaaaaa")),
        ("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.HexColor("#f9fafb"), colors.white]),
        ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
        ("TOPPADDING", (0,0), (-1,-1), 6),
        ("BOTTOMPADDING", (0,0), (-1,-1), 6),
        ("BACKGROUND", (0,1), (0,-1), colors.HexColor("#e8eef4")),
    ]))
    E.append(ti)
    E.append(Spacer(1, 0.5*cm))

    # ── 2. 연구 배경 및 동기 ──
    E.append(Paragraph("2. 연구 배경 및 동기", S["h1"]))
    E.append(hr())
    E.append(Paragraph("2.1 기존 연구의 한계", S["h2"]))
    E.append(Paragraph(
        "2013년 이전에도 신경망 기반 단어 표현 연구들(Collobert & Weston, Turian et al., Mnih & Hinton 등)이 존재했으나 다음과 같은 한계를 가졌습니다:",
        S["normal"]))
    limits = [
        "계산 복잡도가 높아 대규모 데이터 학습이 어려움 (수 주~수 개월 소요)",
        "단어 수준 표현으로, 관용구나 고유명사 구문을 처리 불가",
        "소프트맥스 계산 시 전체 어휘 크기(W)에 비례하는 비용 발생",
        "대부분 수억 단어 규모에서 학습, 더 큰 데이터 활용 방법 부재",
    ]
    for lim in limits:
        E.append(Paragraph(f"  • {lim}", S["bullet"]))

    E.append(Paragraph("2.2 연구 동기", S["h2"]))
    E.append(Paragraph(
        "Mikolov 등(2013a, [8])의 이전 연구에서 Skip-gram 모델이 이미 소개되었으나, 본 논문은 이를 대폭 개선하여 다음 세 가지 핵심 문제를 해결하고자 했습니다:",
        S["normal"]))
    motives = [
        ("속도 문제", "빈번 단어 서브샘플링으로 2~10배 학습 속도 향상"),
        ("소프트맥스 비용 문제", "계층적 소프트맥스 또는 부정 샘플링으로 전체 소프트맥스 대체"),
        ("구문 표현 문제", "데이터 기반 구문 탐지로 구문 단위 벡터 학습 가능"),
    ]
    for title, desc in motives:
        E.append(Paragraph(f"  • <b>{title}</b>: {desc}", S["bullet"]))

    E.append(PageBreak())

    # ── 3. 핵심 기술 분석 ──
    E.append(Paragraph("3. 핵심 기술 분석", S["h1"]))
    E.append(hr())

    E.append(Paragraph("3.1 Skip-gram 아키텍처 분석", S["h2"]))
    E.append(Paragraph(
        "Skip-gram 모델은 입력-투영-출력(Input-Projection-Output)의 3층 구조를 가지나, 투영 레이어는 모든 단어가 공유하므로 실질적으로는 입력-출력의 2층 구조로 볼 수 있습니다. 핵심은 밀집 행렬 곱셈이 없다는 점으로, 이것이 기존 신경망 언어 모델 대비 극적인 속도 향상을 이끕니다.",
        S["normal"]))
    E.append(Paragraph(
        "학습 패러다임: 중심 단어(center word) → 주변 단어들(context words) 예측\n"
        "• 입력: 원-핫 벡터(one-hot vector) 형태의 중심 단어\n"
        "• 출력: 창 내 주변 단어들의 확률 분포\n"
        "• 학습: 역전파(backpropagation)로 단어 임베딩 행렬 갱신",
        S["indent"]))

    E.append(Paragraph("3.2 부정 샘플링(Negative Sampling)의 혁신성", S["h2"]))
    E.append(Paragraph(
        "NCE에서 NEG로의 단순화는 이론적 엄밀성을 희생하는 대신 실용성을 극대화한 결정입니다. NCE는 노이즈 분포의 확률값도 계산해야 하지만, NEG는 샘플만 필요합니다. 이론적으로 NEG는 소프트맥스 log 확률을 근사 최대화하지 않지만, 실제로는 고품질 벡터 표현을 생성합니다.",
        S["normal"]))

    # 부정 샘플링 설명 박스
    neg_explain = [
        ["단계", "설명"],
        ["1. 긍정 샘플", "실제 문장에서 함께 등장한 단어 쌍 (w_I, w_O) 수집"],
        ["2. 부정 샘플", "노이즈 분포 P_n(w) = U(w)^(3/4)/Z 에서 k개 단어 무작위 추출"],
        ["3. 목표 함수", "긍정 쌍의 점수는 높이고, 부정 샘플들의 점수는 낮추도록 학습"],
        ["4. 효과", "전체 어휘 W 대신 k+1개 단어만 처리 (W=100만일 때 최대 200,000배 효율)"],
        ["5. 최적 k 값", "소규모 데이터: k=5~20, 대규모 데이터: k=2~5"],
    ]
    tn = Table(neg_explain, colWidths=[2.5*cm, 13*cm])
    tn.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#2e5d8e")),
        ("TEXTCOLOR", (0,0), (-1,0), colors.white),
        ("FONTNAME", (0,0), (-1,-1), "Malgun"),
        ("FONTNAME", (0,0), (-1,0), "MalgunBd"),
        ("FONTSIZE", (0,0), (-1,-1), 9),
        ("GRID", (0,0), (-1,-1), 0.5, colors.HexColor("#aaaaaa")),
        ("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.HexColor("#f0f5fb"), colors.white]),
        ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
        ("TOPPADDING", (0,0), (-1,-1), 5),
        ("BOTTOMPADDING", (0,0), (-1,-1), 5),
    ]))
    E.append(tn)
    E.append(Spacer(1, 0.3*cm))

    E.append(Paragraph("3.3 서브샘플링의 이중 효과", S["h2"]))
    E.append(Paragraph(
        "빈번 단어 서브샘플링은 단순한 속도 향상 기법을 넘어 표현 품질 향상에도 기여합니다. 이는 두 가지 메커니즘으로 설명됩니다:",
        S["normal"]))
    E.append(Paragraph(
        "① <b>속도 향상 메커니즘</b>: 'the', 'a', 'in' 같은 불용어(stop word)가 학습 샘플에서 제거되어 실제 학습 데이터 크기가 줄어듭니다. 실험에서 38분 → 14분으로 약 2.7배 속도 향상.",
        S["indent"]))
    E.append(Paragraph(
        "② <b>품질 향상 메커니즘</b>: 빈번 단어가 제거되면 희귀 단어들이 더 다양한 맥락에서 학습될 기회가 생깁니다. 또한 빈번 단어와의 무의미한 공출현이 줄어들어 의미 있는 패턴에 집중할 수 있습니다.",
        S["indent"]))

    E.append(Paragraph("3.4 구문 탐지 알고리즘", S["h2"]))
    E.append(Paragraph(
        "점수 함수 score(w_i, w_j) = (count(w_i w_j) - δ) / (count(w_i) × count(w_j))는 본질적으로 정규화된 점별 상호 정보량(Pointwise Mutual Information, PMI)에 δ를 이용한 라플라스 스무딩(Laplace smoothing)을 적용한 것입니다.",
        S["normal"]))
    E.append(Paragraph(
        "다중 패스(multi-pass) 방식으로 2~4회 반복 적용하면 긴 구문도 형성 가능합니다:\n"
        "  1차 패스: 바이그램(bigram) 구문 탐지 (예: 'New_York', 'San_Francisco')\n"
        "  2차 패스: 트라이그램(trigram) 구문 탐지 (예: 'New_York_Times')\n"
        "  3차 패스: 더 긴 구문 형성",
        S["indent"]))

    E.append(PageBreak())

    # ── 4. 실험 설계 분석 ──
    E.append(Paragraph("4. 실험 설계 분석", S["h1"]))
    E.append(hr())

    E.append(Paragraph("4.1 평가 방법론: 유추 추론 태스크", S["h2"]))
    E.append(Paragraph(
        "본 논문의 핵심 평가 지표는 'A:B::C:D' 형식의 유추 문제 정확도입니다. 이 방식은 벡터 공간의 기하학적 구조를 직접 측정합니다. 평가는 두 카테고리로 나뉩니다:",
        S["normal"]))
    analogy_data = [
        ["카테고리", "예시", "측정 내용"],
        ["구문론적(Syntactic)", "quick:quickly::slow:slowly", "품사 변환, 비교급 등 문법적 관계"],
        ["의미론적(Semantic)", "Germany:Berlin::France:Paris", "국가-수도, 남성-여성 등 개념적 관계"],
    ]
    ta = Table(analogy_data, colWidths=[3.5*cm, 5*cm, 7*cm])
    ta.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#1a3a5c")),
        ("TEXTCOLOR", (0,0), (-1,0), colors.white),
        ("FONTNAME", (0,0), (-1,-1), "Malgun"),
        ("FONTNAME", (0,0), (-1,0), "MalgunBd"),
        ("FONTSIZE", (0,0), (-1,-1), 9),
        ("GRID", (0,0), (-1,-1), 0.5, colors.HexColor("#aaaaaa")),
        ("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.HexColor("#f9fafb"), colors.white]),
        ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
        ("TOPPADDING", (0,0), (-1,-1), 6),
        ("BOTTOMPADDING", (0,0), (-1,-1), 6),
    ]))
    E.append(ta)
    E.append(Spacer(1, 0.3*cm))

    E.append(Paragraph("4.2 실험 결과 심층 분석", S["h2"]))
    findings = [
        ("NEG vs. HS", "부정 샘플링이 계층적 소프트맥스보다 단어 유추에서 우수하지만, 구문 학습에서는 서브샘플링과 결합된 HS가 최고 성능(47%)을 달성. 이는 태스크 특성에 따라 최적 알고리즘이 다름을 시사"),
        ("서브샘플링의 역설", "서브샘플링은 학습 속도를 높이는 동시에 정확도도 향상. 보통 속도와 품질은 트레이드오프 관계이나 여기서는 동시 개선이 관찰됨"),
        ("의미론적 vs. 구문론적", "서브샘플링 적용 시 의미론적 정확도가 더 크게 향상(NEG-15: 58%→61%). 빈번 단어 제거가 의미론적 관계 학습에 특히 효과적"),
        ("학습 시간 효율", "서브샘플링은 NEG-5 기준 38→14분(2.7배), NEG-15 기준 97→36분(2.7배), HS-Huffman 기준 41→21분(약 2배) 속도 향상"),
    ]
    for title, desc in findings:
        E.append(Paragraph(f"<b>• {title}</b>", S["bold"]))
        E.append(Paragraph(f"  {desc}", S["indent"]))
        E.append(Spacer(1, 0.1*cm))

    E.append(PageBreak())

    # ── 5. 학술적 기여 및 한계 ──
    E.append(Paragraph("5. 학술적 기여 및 한계", S["h1"]))
    E.append(hr())

    E.append(Paragraph("5.1 핵심 학술적 기여", S["h2"]))
    contrib_data = [
        ["번호", "기여 내용", "중요도"],
        ["1", "부정 샘플링(NEG) 알고리즘 제안: NCE를 단순화하여 학습 효율 극대화", "★★★★★"],
        ["2", "빈번 단어 서브샘플링: 속도+품질 동시 향상의 반직관적 발견", "★★★★★"],
        ["3", "구문 단위 Skip-gram 확장: 단어→구문 수준의 분산 표현 학습", "★★★★☆"],
        ["4", "덧셈 합성성 증명: vec(러시아)+vec(강)≈vec(볼가강)의 수학적 근거 제시", "★★★★☆"],
        ["5", "대규모(330억 단어) 학습으로 품질-효율 동시 달성", "★★★☆☆"],
    ]
    tc = Table(contrib_data, colWidths=[1*cm, 12*cm, 2.5*cm])
    tc.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#1a3a5c")),
        ("TEXTCOLOR", (0,0), (-1,0), colors.white),
        ("FONTNAME", (0,0), (-1,-1), "Malgun"),
        ("FONTNAME", (0,0), (-1,0), "MalgunBd"),
        ("FONTSIZE", (0,0), (-1,-1), 9),
        ("ALIGN", (0,0), (0,-1), "CENTER"),
        ("ALIGN", (2,0), (2,-1), "CENTER"),
        ("GRID", (0,0), (-1,-1), 0.5, colors.HexColor("#aaaaaa")),
        ("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.HexColor("#f9fafb"), colors.white]),
        ("TOPPADDING", (0,0), (-1,-1), 6),
        ("BOTTOMPADDING", (0,0), (-1,-1), 6),
    ]))
    E.append(tc)
    E.append(Spacer(1, 0.3*cm))

    E.append(Paragraph("5.2 논문의 한계", S["h2"]))
    limits2 = [
        ("단어 순서 무시", "BoW(Bag-of-Words) 기반이므로 '개가 사람을 물었다'와 '사람이 개를 물었다'를 구분 불가. 이후 ELMo, BERT 등으로 해결됨"),
        ("다의어 처리 불가", "한 단어가 하나의 벡터를 가지므로 'bank'(은행/강둑)처럼 여러 의미를 가진 단어 표현 어려움"),
        ("형태소 무시", "'run', 'running', 'runs'를 별개 단어로 취급. FastText가 이후 부분 단어(subword) 방식으로 해결"),
        ("블랙박스 특성", "벡터가 왜 특정 의미를 인코딩하는지 해석하기 어려움 (설명 가능한 AI의 한계)"),
        ("정적 임베딩", "문맥에 관계없이 고정된 벡터. BERT, GPT 등의 동적 임베딩이 이후 해결"),
    ]
    for title, desc in limits2:
        E.append(Paragraph(f"  <b>⚠ {title}</b>: {desc}", S["bullet"]))

    E.append(PageBreak())

    # ── 6. 후속 연구 및 영향 ──
    E.append(Paragraph("6. 후속 연구 및 영향", S["h1"]))
    E.append(hr())
    E.append(Paragraph(
        "이 논문은 자연어 처리 역사에서 가장 영향력 있는 논문 중 하나로, 이후 수많은 연구에 직접적인 영향을 미쳤습니다:",
        S["normal"]))
    followup_data = [
        ["후속 연구/기술", "관계", "주요 개선점"],
        ["GloVe (2014)", "경쟁 방법", "전역 행렬 분해 방식으로 Word2Vec 보완"],
        ["FastText (2017)", "직접 확장", "부분 단어(subword) 기반으로 형태소 정보 포함"],
        ["ELMo (2018)", "패러다임 전환", "문맥 의존적 동적 임베딩 도입"],
        ["BERT (2019)", "혁명적 발전", "양방향 Transformer로 동적 임베딩 극대화"],
        ["GPT 시리즈", "응용 발전", "대규모 언어 모델로 진화"],
        ["doc2vec", "직접 확장", "문서 수준 분산 표현으로 확장"],
    ]
    tf = Table(followup_data, colWidths=[3.5*cm, 3*cm, 9*cm])
    tf.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#1a3a5c")),
        ("TEXTCOLOR", (0,0), (-1,0), colors.white),
        ("FONTNAME", (0,0), (-1,-1), "Malgun"),
        ("FONTNAME", (0,0), (-1,0), "MalgunBd"),
        ("FONTSIZE", (0,0), (-1,-1), 9),
        ("GRID", (0,0), (-1,-1), 0.5, colors.HexColor("#aaaaaa")),
        ("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.HexColor("#f9fafb"), colors.white]),
        ("TOPPADDING", (0,0), (-1,-1), 6),
        ("BOTTOMPADDING", (0,0), (-1,-1), 6),
    ]))
    E.append(tf)
    E.append(Spacer(1, 0.3*cm))

    E.append(Paragraph("6.1 산업 응용", S["h2"]))
    applications = [
        "검색 엔진: 단어 의미 기반 검색 (semantic search)",
        "추천 시스템: 상품/콘텐츠 임베딩 유사도 기반 추천",
        "기계 번역: 다국어 임베딩 공간 구성",
        "감성 분석: 리뷰/댓글 긍정/부정 분류",
        "챗봇 및 QA 시스템: 질문-답변 매칭",
        "생물정보학: 단백질 시퀀스, 유전자 이름 임베딩 (Bio2Vec 등)",
    ]
    for app in applications:
        E.append(Paragraph(f"  • {app}", S["bullet"]))

    E.append(PageBreak())

    # ── 7. 종합 평가 ──
    E.append(Paragraph("7. 종합 평가", S["h1"]))
    E.append(hr())
    E.append(Paragraph(
        "Mikolov 등(2013b)의 이 논문은 단순히 Word2Vec을 개선한 것을 넘어, NLP 분야의 연구 패러다임을 바꾼 기념비적 작품입니다. '단어를 벡터로 표현한다'는 아이디어가 이전에도 있었지만, 이 논문은 그 가능성을 대규모로 실현하는 방법을 제시했습니다.",
        S["normal"]))

    eval_data = [
        ["평가 항목", "점수", "근거"],
        ["독창성 (Novelty)", "★★★★☆", "NEG, 서브샘플링, 구문 확장은 새로운 기여이나 Skip-gram 자체는 기존 연구 확장"],
        ["기술적 엄밀성", "★★★★☆", "수학적 근거가 충분하나 NEG의 이론적 정당화는 다소 경험적"],
        ["실험의 충실성", "★★★★★", "다양한 비교 실험, 명확한 태스크와 데이터셋 설계"],
        ["파급력 (Impact)", "★★★★★", "20,000회 이상 인용, NLP 발전에 결정적 기여"],
        ["재현 가능성", "★★★★★", "코드 공개(word2vec), 다수 재현 사례 존재"],
        ["서술 명확성", "★★★★☆", "수식과 설명이 명확하나 일부 직관적 설명 부족"],
    ]
    te = Table(eval_data, colWidths=[4*cm, 2*cm, 9.5*cm])
    te.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#1a3a5c")),
        ("TEXTCOLOR", (0,0), (-1,0), colors.white),
        ("FONTNAME", (0,0), (-1,-1), "Malgun"),
        ("FONTNAME", (0,0), (-1,0), "MalgunBd"),
        ("FONTSIZE", (0,0), (-1,-1), 9),
        ("ALIGN", (1,0), (1,-1), "CENTER"),
        ("GRID", (0,0), (-1,-1), 0.5, colors.HexColor("#aaaaaa")),
        ("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.HexColor("#f9fafb"), colors.white]),
        ("TOPPADDING", (0,0), (-1,-1), 6),
        ("BOTTOMPADDING", (0,0), (-1,-1), 6),
        ("BACKGROUND", (0,1), (0,-1), colors.HexColor("#e8eef4")),
    ]))
    E.append(te)
    E.append(Spacer(1, 0.3*cm))
    E.append(Paragraph(
        "★ 총평: 이 논문은 효율적인 알고리즘(NEG, 서브샘플링)과 구문 확장을 통해 Word2Vec을 실용적인 도구로 만든 결정적 연구입니다. "
        "단어 임베딩 분야의 표준이 되었으며, 현재 BERT, GPT 등 대형 언어 모델의 전신으로 볼 수 있습니다.",
        S["highlight"]))

    doc.build(E)
    print(f"✅ 분석 리포트 PDF 생성 완료: {path}")
    return path


# ══════════════════════════════════════════════════════════════════════════════
# 문서 3: 핵심 요약
# ══════════════════════════════════════════════════════════════════════════════

def build_summary():
    S = make_styles()
    path = os.path.join(OUTPUT_DIR, "03_핵심요약.pdf")
    doc = SimpleDocTemplate(path, pagesize=A4,
                            rightMargin=2.5*cm, leftMargin=2.5*cm,
                            topMargin=2.5*cm, bottomMargin=2.5*cm,
                            title="핵심 요약 - Word2Vec 논문",
                            author="GitHub Copilot 요약")
    E = []

    # ── 표지 ──
    E += make_cover_box(
        "논문 핵심 요약",
        "Distributed Representations of Words and Phrases and their Compositionality",
        "작성일: 2026년 5월 28일",
        "【 핵심 요약 】",
        S
    )
    E.append(PageBreak())

    # ── 한눈에 보는 요약 ──
    E.append(Paragraph("한눈에 보는 Word2Vec 논문 요약", S["h1"]))
    E.append(hr())

    E.append(Paragraph("이 논문이 답하는 핵심 질문", S["h2"]))
    E.append(Paragraph(
        "컴퓨터가 단어의 '의미'를 숫자(벡터)로 표현할 수 있을까? 그리고 그 숫자들을 더하고 빼면 새로운 의미가 나올까?",
        S["highlight"]))

    E.append(Paragraph("쉬운 비유: 단어를 지도 좌표로 표현한다", S["h2"]))
    E.append(Paragraph(
        "이 논문의 아이디어를 초등학생에게 설명한다면: "
        "지도에서 '서울'과 '부산' 사이의 거리처럼, 단어들 사이의 '의미적 거리'를 숫자로 나타낼 수 있습니다. "
        "예를 들어 '왕'과 '남자'의 숫자에서 '여자'의 숫자를 뺀 뒤 '여자'를 더하면 '여왕'이 나옵니다. "
        "이처럼 단어의 의미를 수학으로 계산할 수 있는 표현 방법(벡터)을 만드는 것이 이 논문의 핵심입니다.",
        S["normal"]))

    E.append(Spacer(1, 0.3*cm))

    # ── 5가지 핵심 기여 ──
    E.append(Paragraph("5가지 핵심 기여", S["h1"]))
    E.append(hr())

    key_points = [
        {
            "num": "01",
            "title": "Skip-gram 모델 개선",
            "emoji": "🚀",
            "simple": "한 단어를 보고 그 주변 단어를 맞추는 게임을 반복하며 단어의 의미를 학습",
            "tech": "연속 Skip-gram 모델로 대규모 비구조화 텍스트에서 고품질 단어 벡터 학습",
            "result": "최적화 구현으로 하루 1,000억 단어 이상 처리 가능",
        },
        {
            "num": "02",
            "title": "부정 샘플링 (Negative Sampling)",
            "emoji": "⚡",
            "simple": "모든 단어를 확인하는 대신 '이건 아니다' 싶은 단어 몇 개만 골라 학습하는 방법",
            "tech": "전체 어휘 소프트맥스 대신 k개 부정 샘플과의 이진 분류 문제로 변환",
            "result": "계산 비용을 O(W)→O(k)로 대폭 감소, 빈번 단어 표현 품질 향상",
        },
        {
            "num": "03",
            "title": "빈번 단어 서브샘플링",
            "emoji": "🎯",
            "simple": "'은', '는', '이', '가'처럼 너무 자주 나와서 도움이 안 되는 단어를 일부 제외하고 학습",
            "tech": "P(w_i) = 1 - √(t/f(w_i)) 확률로 빈번 단어를 학습에서 제외 (t≈10⁻⁵)",
            "result": "학습 속도 2~10배 향상, 희귀 단어 표현 정확도 동시 향상",
        },
        {
            "num": "04",
            "title": "구문(Phrase) 벡터 학습",
            "emoji": "🔗",
            "simple": "'뉴욕타임스'는 '뉴욕'+'타임스'가 아니라 하나의 신문 이름. 이런 구문도 하나의 단어처럼 학습",
            "tech": "점수 함수로 자주 함께 등장하는 단어 쌍을 구문으로 탐지 후 단일 토큰으로 처리",
            "result": "구문 유추 태스크 72% 정확도 달성 (33B 단어 학습, 1000차원)",
        },
        {
            "num": "05",
            "title": "벡터 덧셈의 의미론적 합성",
            "emoji": "➕",
            "simple": "vec(러시아) + vec(강) = vec(볼가강). 단어 벡터를 더하면 새로운 의미가 나타남",
            "tech": "원소별 벡터 덧셈이 맥락 분포의 곱(AND 연산)에 해당함을 수학적으로 설명",
            "result": "vec(독일)+vec(항공사) ≈ 루프트한자, vec(프랑스)+vec(여배우) ≈ 쥘리에트 비노쉬",
        },
    ]

    for kp in key_points:
        kp_data = [
            [f"{kp['emoji']} {kp['num']}. {kp['title']}", ""],
            ["쉬운 설명", kp["simple"]],
            ["기술적 설명", kp["tech"]],
            ["결과/효과", kp["result"]],
        ]
        kt = Table(kp_data, colWidths=[2.5*cm, 13*cm])
        kt.setStyle(TableStyle([
            ("SPAN", (0,0), (1,0)),
            ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#2e5d8e")),
            ("TEXTCOLOR", (0,0), (-1,0), colors.white),
            ("FONTNAME", (0,0), (-1,-1), "Malgun"),
            ("FONTNAME", (0,0), (-1,0), "MalgunBd"),
            ("FONTSIZE", (0,0), (0,-1), 9),
            ("FONTSIZE", (0,0), (-1,0), 11),
            ("FONTNAME", (0,1), (0,-1), "MalgunBd"),
            ("GRID", (0,0), (-1,-1), 0.5, colors.HexColor("#aaaaaa")),
            ("BACKGROUND", (0,1), (0,1), colors.HexColor("#fff3cd")),
            ("BACKGROUND", (0,2), (0,2), colors.HexColor("#d4edda")),
            ("BACKGROUND", (0,3), (0,3), colors.HexColor("#d1ecf1")),
            ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
            ("TOPPADDING", (0,0), (-1,-1), 6),
            ("BOTTOMPADDING", (0,0), (-1,-1), 6),
            ("LEFTPADDING", (0,0), (-1,-1), 8),
        ]))
        E.append(kt)
        E.append(Spacer(1, 0.3*cm))

    E.append(PageBreak())

    # ── 수식 정리 ──
    E.append(Paragraph("수식 완전 정복: 초등학생도 이해하는 수식 해설", S["h1"]))
    E.append(hr())

    formulas = [
        {
            "num": "수식 1",
            "name": "Skip-gram 목적 함수",
            "formula": "(1/T) × Σ Σ log p(w(t+j) | w(t))",
            "explain_simple": "마치 퀴즈처럼: '이 단어 주변에 어떤 단어들이 올까?'를 맞추는 점수를 최대한 높여라!",
            "explain_tech": "T개 단어 시퀀스에서 중심 단어 w(t)가 주어졌을 때 창 c 내 단어들의 평균 로그 확률 최대화",
            "variables": "T=전체 단어 수, c=창 크기, t=현재 단어 위치, j=오프셋",
        },
        {
            "num": "수식 2",
            "name": "소프트맥스 확률",
            "formula": "p(w_O|w_I) = exp(v'_wO·v_wI) / Σ exp(v'_w·v_wI)",
            "explain_simple": "두 단어가 얼마나 비슷한지를 0~1 사이의 확률로 바꾸는 공식. 단, 계산이 너무 느려서 대안이 필요!",
            "explain_tech": "입력/출력 벡터의 내적(dot product)을 지수화하여 확률 분포 생성. W개 단어 전체 계산 필요",
            "variables": "v_w=입력벡터, v'_w=출력벡터, W=어휘크기",
        },
        {
            "num": "수식 3",
            "name": "계층적 소프트맥스",
            "formula": "p(w|w_I) = Π σ([[n(w,j+1)=ch(n(w,j))]·v'_n(w,j)·v_wI)",
            "explain_simple": "단어들을 나무(tree)에 배치하고 뿌리에서 단어까지 내려가는 '예/아니오' 선택의 곱으로 확률 계산!",
            "explain_tech": "허프만 이진 트리에서 루트→단어 경로의 각 노드에서 시그모이드 확률의 곱. O(W)→O(log₂W) 복잡도",
            "variables": "L(w)=경로길이, n(w,j)=j번째노드, ch(n)=왼쪽자식, σ=시그모이드함수",
        },
        {
            "num": "수식 4",
            "name": "부정 샘플링 목적 함수",
            "formula": "log σ(v'_wO·v_wI) + Σᵢ E[log σ(-v'_wi·v_wI)]",
            "explain_simple": "진짜 이웃 단어(+)는 가깝게, 관계없는 단어들(-)은 멀게 만드는 공식. k개의 '틀린 답'과 비교!",
            "explain_tech": "긍정 샘플의 시그모이드 로그확률 최대화 + k개 부정 샘플의 부정 시그모이드 로그확률 최대화",
            "variables": "k=부정샘플수, P_n(w)=노이즈분포 U(w)^(3/4)/Z",
        },
        {
            "num": "수식 5",
            "name": "서브샘플링 확률",
            "formula": "P(w_i) = 1 - √(t / f(w_i))",
            "explain_simple": "자주 등장하는 단어일수록 '학습에서 건너뛸' 확률이 높아지는 공식. 'the'같은 단어는 거의 제외!",
            "explain_tech": "출현 빈도 f(w_i)가 임계값 t보다 높을수록 제거 확률 증가. 단조 감소 함수로 빈도 순위 보존",
            "variables": "f(w_i)=단어빈도비율, t=임계값≈10⁻⁵",
        },
        {
            "num": "수식 6",
            "name": "구문 점수 함수",
            "formula": "score(w_i,w_j) = (count(w_i w_j) - δ) / (count(w_i)×count(w_j))",
            "explain_simple": "두 단어가 '구문(단어 묶음)'인지 점수를 매기는 공식. 함께 자주, 따로는 드물게 나오면 높은 점수!",
            "explain_tech": "정규화된 PMI에 라플라스 스무딩 적용. δ는 희귀 단어 쌍의 과적합 방지",
            "variables": "count()=출현횟수, δ=할인계수(과적합방지)",
        },
    ]

    for fm in formulas:
        E.append(Paragraph(f"{fm['num']}: {fm['name']}", S["h3"]))
        E.append(Paragraph(f"수식: {fm['formula']}", S["formula"]))
        fm_tbl_data = [
            ["쉬운 설명 💡", fm["explain_simple"]],
            ["기술적 설명 🔬", fm["explain_tech"]],
            ["변수 설명 📖", fm["variables"]],
        ]
        ftbl = Table(fm_tbl_data, colWidths=[3*cm, 12.5*cm])
        ftbl.setStyle(TableStyle([
            ("FONTNAME", (0,0), (-1,-1), "Malgun"),
            ("FONTNAME", (0,0), (0,-1), "MalgunBd"),
            ("FONTSIZE", (0,0), (-1,-1), 9),
            ("GRID", (0,0), (-1,-1), 0.5, colors.HexColor("#ccddee")),
            ("BACKGROUND", (0,0), (0,0), colors.HexColor("#fff3cd")),
            ("BACKGROUND", (0,1), (0,1), colors.HexColor("#d4edda")),
            ("BACKGROUND", (0,2), (0,2), colors.HexColor("#d1ecf1")),
            ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
            ("TOPPADDING", (0,0), (-1,-1), 5),
            ("BOTTOMPADDING", (0,0), (-1,-1), 5),
        ]))
        E.append(ftbl)
        E.append(Spacer(1, 0.3*cm))

    E.append(PageBreak())

    # ── 결과 요약 ──
    E.append(Paragraph("실험 결과 한눈에 보기", S["h1"]))
    E.append(hr())

    E.append(Paragraph("단어 유추 태스크 성능 비교 (300차원, 10억 단어)", S["h2"]))
    result_data = [
        ["방법", "학습시간", "구문론적", "의미론적", "전체", "평가"],
        ["NEG-5", "38분", "63%", "54%", "59%", "기본"],
        ["NEG-15", "97분", "63%", "58%", "61%", "좋음"],
        ["HS-Huffman", "41분", "53%", "40%", "47%", "보통"],
        ["NCE-5", "38분", "60%", "45%", "53%", "보통"],
        ["NEG-5+서브샘플", "14분⭐", "61%", "58%", "60%", "효율적"],
        ["NEG-15+서브샘플", "36분", "61%", "61%", "61%⭐", "최고"],
        ["HS+서브샘플", "21분", "52%", "59%", "55%", "좋음"],
    ]
    tr = Table(result_data, colWidths=[3.5*cm, 2*cm, 2.5*cm, 2.5*cm, 2*cm, 3*cm])
    tr.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#1a3a5c")),
        ("TEXTCOLOR", (0,0), (-1,0), colors.white),
        ("FONTNAME", (0,0), (-1,-1), "Malgun"),
        ("FONTNAME", (0,0), (-1,0), "MalgunBd"),
        ("FONTSIZE", (0,0), (-1,-1), 9),
        ("ALIGN", (1,0), (-1,-1), "CENTER"),
        ("GRID", (0,0), (-1,-1), 0.5, colors.HexColor("#aaaaaa")),
        ("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.HexColor("#f9fafb"), colors.white]),
        ("BACKGROUND", (0,6), (-1,6), colors.HexColor("#d4edda")),
        ("TOPPADDING", (0,0), (-1,-1), 5),
        ("BOTTOMPADDING", (0,0), (-1,-1), 5),
    ]))
    E.append(tr)
    E.append(Spacer(1, 0.2*cm))
    E.append(Paragraph("⭐ 핵심 발견: 서브샘플링 적용 시 학습 시간은 줄고 정확도는 올라가는 두 마리 토끼를 잡을 수 있습니다.", S["small"]))

    E.append(Spacer(1, 0.4*cm))
    E.append(Paragraph("벡터 합성성 예시", S["h2"]))
    comp_data = [
        ["벡터 계산", "결과 (가장 가까운 단어)"],
        ["vec(Madrid) - vec(Spain) + vec(France)", "vec(Paris) ✓"],
        ["vec(Montreal Canadiens) - vec(Montreal) + vec(Toronto)", "vec(Toronto Maple Leafs) ✓"],
        ["vec(Russia) + vec(river)", "vec(Volga River) ✓"],
        ["vec(Germany) + vec(capital)", "vec(Berlin) ✓"],
        ["vec(King) - vec(Man) + vec(Woman)", "vec(Queen) ✓ (유사 논문)"],
    ]
    tcomp = Table(comp_data, colWidths=[8*cm, 7.5*cm])
    tcomp.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#2e5d8e")),
        ("TEXTCOLOR", (0,0), (-1,0), colors.white),
        ("FONTNAME", (0,0), (-1,-1), "Malgun"),
        ("FONTNAME", (0,0), (-1,0), "MalgunBd"),
        ("FONTSIZE", (0,0), (-1,-1), 9),
        ("GRID", (0,0), (-1,-1), 0.5, colors.HexColor("#aaaaaa")),
        ("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.HexColor("#f0f5fb"), colors.HexColor("#fafbfc")]),
        ("TOPPADDING", (0,0), (-1,-1), 5),
        ("BOTTOMPADDING", (0,0), (-1,-1), 5),
    ]))
    E.append(tcomp)

    E.append(PageBreak())

    # ── 용어 사전 ──
    E.append(Paragraph("전문 용어 사전", S["h1"]))
    E.append(hr())
    terms = [
        ("분산 표현 (Distributed Representation)",
         "단어를 수백 개의 숫자로 이루어진 벡터(vector)로 나타내는 방식. '고양이'=[0.2, -0.5, 0.8, ...]처럼 표현됨."),
        ("Skip-gram 모델",
         "주어진 단어(중심 단어)를 보고 그 주변 단어들을 예측하는 신경망 모델. 반대로 주변 단어로 중심 단어를 예측하는 CBOW와 쌍을 이룸."),
        ("Word2Vec",
         "Mikolov 등이 개발한 단어를 벡터로 변환하는 알고리즘 모음. Skip-gram과 CBOW 두 가지 방식을 포함하며, 이 논문이 그 두 번째 버전."),
        ("소프트맥스 (Softmax)",
         "여러 숫자를 0~1 사이의 확률로 변환하되, 전체 합이 1이 되도록 만드는 수학 함수."),
        ("계층적 소프트맥스 (Hierarchical Softmax)",
         "소프트맥스 계산을 이진 트리 구조로 근사하여 계산 속도를 O(W)→O(log₂W)로 크게 줄이는 기법."),
        ("부정 샘플링 (Negative Sampling, NEG)",
         "실제로 함께 등장하는 단어 쌍(긍정 샘플)과 무작위로 선택된 관계없는 단어 쌍(부정 샘플)을 구별하도록 학습하는 방법."),
        ("서브샘플링 (Subsampling)",
         "너무 자주 등장하는 단어(불용어)를 학습 과정에서 일정 확률로 건너뛰는 기법. 학습 속도와 품질을 동시에 향상시킴."),
        ("유추 추론 (Analogical Reasoning)",
         "'A:B::C:D' 형식의 문제. 'Germany:Berlin::France:?'의 답이 'Paris'가 되도록 벡터를 학습하는 것."),
        ("코사인 거리 (Cosine Distance/Similarity)",
         "두 벡터가 얼마나 같은 방향을 가리키는지 측정하는 지표. 1에 가까울수록 유사, 0에 가까울수록 무관, -1이면 정반대."),
        ("바이그램 (Bigram)",
         "연속된 두 단어의 묶음. 'New York', 'machine learning' 등."),
        ("PMI (Pointwise Mutual Information, 점별 상호 정보량)",
         "두 단어가 우연보다 얼마나 더 자주 함께 등장하는지 측정하는 지표."),
        ("허프만 코드 (Huffman Code)",
         "자주 등장하는 항목에 짧은 코드를, 드물게 등장하는 항목에 긴 코드를 부여하는 압축 방식."),
        ("벡터 (Vector)",
         "여러 숫자를 순서 있게 나열한 것. [1, 2, 3]처럼. 단어 벡터는 단어의 의미를 수백 개 숫자의 배열로 나타낸 것."),
        ("임베딩 (Embedding)",
         "데이터(단어, 문장, 이미지 등)를 고정된 크기의 벡터로 변환하는 과정 또는 그 결과물."),
        ("어휘 (Vocabulary)",
         "모델이 알고 있는 모든 단어의 목록. 이 논문에서는 692,000개 단어를 사용."),
    ]
    term_data = [["용어", "설명"]] + [[t, d] for t, d in terms]
    tterm = Table(term_data, colWidths=[4.5*cm, 11*cm])
    tterm.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#1a3a5c")),
        ("TEXTCOLOR", (0,0), (-1,0), colors.white),
        ("FONTNAME", (0,0), (-1,-1), "Malgun"),
        ("FONTNAME", (0,0), (-1,0), "MalgunBd"),
        ("FONTNAME", (0,1), (0,-1), "MalgunBd"),
        ("FONTSIZE", (0,0), (-1,-1), 9),
        ("GRID", (0,0), (-1,-1), 0.5, colors.HexColor("#aaaaaa")),
        ("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.HexColor("#f9fafb"), colors.white]),
        ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
        ("TOPPADDING", (0,0), (-1,-1), 5),
        ("BOTTOMPADDING", (0,0), (-1,-1), 5),
        ("BACKGROUND", (0,1), (0,-1), colors.HexColor("#e8eef4")),
    ]))
    E.append(tterm)

    doc.build(E)
    print(f"✅ 핵심 요약 PDF 생성 완료: {path}")
    return path


# ══════════════════════════════════════════════════════════════════════════════
# 실행
# ══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    print("PDF 생성 시작...")
    p1 = build_translation()
    p2 = build_analysis()
    p3 = build_summary()
    print("\n모든 PDF 생성 완료!")
    print(f"  - {p1}")
    print(f"  - {p2}")
    print(f"  - {p3}")
