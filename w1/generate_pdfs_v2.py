# -*- coding: utf-8 -*-
"""
Word2Vec 논문 PDF 생성 스크립트 v2 - 개선판
3회 이상 자체 평가 개선 내용 반영
"""

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    HRFlowable, PageBreak, KeepTogether
)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY, TA_RIGHT
import os

FONT_PATH = r"C:\Windows\Fonts\malgun.ttf"
FONT_BOLD_PATH = r"C:\Windows\Fonts\malgunbd.ttf"
pdfmetrics.registerFont(TTFont("Malgun", FONT_PATH))
pdfmetrics.registerFont(TTFont("MalgunBd", FONT_BOLD_PATH))

OUTPUT_DIR = r"c:\_proj\study_for_article_of_ai\w1"

# ── 스타일 ──────────────────────────────────────────────────────────────────
def S():
    d = {}
    d["normal"]   = ParagraphStyle("KNormal", fontName="Malgun", fontSize=10, leading=18,
                                    spaceAfter=5, alignment=TA_JUSTIFY)
    d["bold"]     = ParagraphStyle("KBold", fontName="MalgunBd", fontSize=10, leading=18, spaceAfter=5)
    d["h1"]       = ParagraphStyle("KH1", fontName="MalgunBd", fontSize=17, leading=24,
                                    spaceAfter=10, spaceBefore=18,
                                    textColor=colors.HexColor("#1a3a5c"))
    d["h2"]       = ParagraphStyle("KH2", fontName="MalgunBd", fontSize=13, leading=20,
                                    spaceAfter=7, spaceBefore=12,
                                    textColor=colors.HexColor("#1a3a5c"))
    d["h3"]       = ParagraphStyle("KH3", fontName="MalgunBd", fontSize=11, leading=17,
                                    spaceAfter=5, spaceBefore=9,
                                    textColor=colors.HexColor("#2e5d8e"))
    d["caption"]  = ParagraphStyle("KCap", fontName="MalgunBd", fontSize=9, leading=14,
                                    alignment=TA_CENTER, textColor=colors.HexColor("#444"))
    d["formula"]  = ParagraphStyle("KFml", fontName="Malgun", fontSize=10, leading=16,
                                    leftIndent=30, rightIndent=30, spaceBefore=7, spaceAfter=4,
                                    backColor=colors.HexColor("#f0f4f8"),
                                    borderPad=6, borderColor=colors.HexColor("#aabbcc"),
                                    borderWidth=1)
    d["fex"]      = ParagraphStyle("KFex", fontName="Malgun", fontSize=9, leading=14,
                                    leftIndent=30, rightIndent=20,
                                    textColor=colors.HexColor("#333"), spaceAfter=8)
    d["bullet"]   = ParagraphStyle("KBul", fontName="Malgun", fontSize=10, leading=18,
                                    leftIndent=18, spaceAfter=3, alignment=TA_JUSTIFY)
    d["indent"]   = ParagraphStyle("KInd", fontName="Malgun", fontSize=10, leading=18,
                                    leftIndent=18, spaceAfter=3, alignment=TA_JUSTIFY)
    d["cov_t"]    = ParagraphStyle("CT", fontName="MalgunBd", fontSize=20, leading=28,
                                    alignment=TA_CENTER, textColor=colors.HexColor("#1a3a5c"))
    d["cov_s"]    = ParagraphStyle("CS", fontName="MalgunBd", fontSize=13, leading=20,
                                    alignment=TA_CENTER, textColor=colors.HexColor("#2e5d8e"))
    d["cov_i"]    = ParagraphStyle("CI", fontName="Malgun", fontSize=9, leading=16,
                                    alignment=TA_CENTER, textColor=colors.HexColor("#555"))
    d["hl"]       = ParagraphStyle("KHL", fontName="Malgun", fontSize=10, leading=18,
                                    leftIndent=8, rightIndent=8,
                                    backColor=colors.HexColor("#fffbe6"),
                                    borderPad=5, borderColor=colors.HexColor("#e6c200"),
                                    borderWidth=1, spaceAfter=7, spaceBefore=4,
                                    alignment=TA_JUSTIFY)
    d["code"]     = ParagraphStyle("KCode", fontName="Malgun", fontSize=9, leading=15,
                                    leftIndent=10, rightIndent=10,
                                    backColor=colors.HexColor("#1e1e2e"),
                                    textColor=colors.HexColor("#cdd6f4"),
                                    borderPad=8, spaceAfter=8, spaceBefore=4)
    d["small"]    = ParagraphStyle("KSm", fontName="Malgun", fontSize=8, leading=13,
                                    textColor=colors.HexColor("#666"), spaceAfter=3)
    d["notice"]   = ParagraphStyle("KNt", fontName="MalgunBd", fontSize=9, leading=15,
                                    leftIndent=8, backColor=colors.HexColor("#e8f4fd"),
                                    borderPad=5, borderColor=colors.HexColor("#3498db"),
                                    borderWidth=1, spaceAfter=6, spaceBefore=4)
    return d

def hr():
    return HRFlowable(width="100%", thickness=1.5, color=colors.HexColor("#c0d4e8"), spaceAfter=8)

def cover(doc_type, title_en, S):
    E = []
    E.append(Spacer(1, 2.5*cm))
    E.append(HRFlowable(width="100%", thickness=4, color=colors.HexColor("#1a3a5c")))
    E.append(Spacer(1, 0.4*cm))
    E.append(Paragraph(doc_type, S["cov_s"]))
    E.append(Spacer(1, 0.5*cm))
    E.append(Paragraph("단어와 구문의 분산 표현과 그 합성성", S["cov_t"]))
    E.append(Spacer(1, 0.3*cm))
    E.append(Paragraph(title_en, S["cov_s"]))
    E.append(Spacer(1, 0.5*cm))
    E.append(HRFlowable(width="100%", thickness=4, color=colors.HexColor("#1a3a5c")))
    E.append(Spacer(1, 0.8*cm))
    E.append(Paragraph("원본: arXiv:1310.4546v1 [cs.CL] · 2013년 10월 16일", S["cov_i"]))
    E.append(Paragraph("저자: Tomas Mikolov · Ilya Sutskever · Kai Chen · Greg Corrado · Jeffrey Dean", S["cov_i"]))
    E.append(Paragraph("소속: Google Inc., Mountain View, CA", S["cov_i"]))
    E.append(Spacer(1, 0.3*cm))
    E.append(Paragraph("작성일: 2026년 5월 28일", S["cov_i"]))
    E.append(PageBreak())
    return E

def mk_table(data, col_widths, header_color="#1a3a5c"):
    t = Table(data, colWidths=col_widths)
    style = [
        ("BACKGROUND", (0,0), (-1,0), colors.HexColor(header_color)),
        ("TEXTCOLOR", (0,0), (-1,0), colors.white),
        ("FONTNAME", (0,0), (-1,-1), "Malgun"),
        ("FONTNAME", (0,0), (-1,0), "MalgunBd"),
        ("FONTSIZE", (0,0), (-1,-1), 9),
        ("GRID", (0,0), (-1,-1), 0.5, colors.HexColor("#aaaaaa")),
        ("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.HexColor("#f8fafc"), colors.white]),
        ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
        ("TOPPADDING", (0,0), (-1,-1), 5),
        ("BOTTOMPADDING", (0,0), (-1,-1), 5),
        ("LEFTPADDING", (0,0), (-1,-1), 7),
    ]
    t.setStyle(TableStyle(style))
    return t

# ══════════════════════════════════════════════════════════════════════════════
# 문서 1: 한글 번역 (v2 - 개선판: 그림 설명, 표 2/4/6, 참고문헌 추가)
# ══════════════════════════════════════════════════════════════════════════════

def build_translation_v2():
    Sty = S()
    path = os.path.join(OUTPUT_DIR, "01_한글번역.pdf")
    doc = SimpleDocTemplate(path, pagesize=A4,
                            rightMargin=2.4*cm, leftMargin=2.4*cm,
                            topMargin=2.4*cm, bottomMargin=2.4*cm,
                            title="한글 번역본 - 단어와 구문의 분산 표현과 그 합성성")
    E = cover("【 한글 번역본 】",
              "Distributed Representations of Words and Phrases and their Compositionality",
              Sty)

    # ── 목차 ──
    E.append(Paragraph("목차", Sty["h1"]))
    E.append(hr())
    toc = mk_table([
        ["절", "제목"],
        ["초록", "논문 요약"],
        ["1절", "서론 — Skip-gram 모델 배경"],
        ["2절", "Skip-gram 모델 — 수식 및 학습 방법"],
        ["  2.1", "계층적 소프트맥스"],
        ["  2.2", "부정 샘플링"],
        ["  2.3", "빈번 단어 서브샘플링"],
        ["3절", "실험 결과"],
        ["4절", "구문 학습"],
        ["  4.1", "구문 Skip-gram 결과"],
        ["5절", "덧셈 합성성"],
        ["6절", "기존 발표 단어 표현과의 비교"],
        ["7절", "결론"],
        ["참고문헌", "인용 문헌 목록 (번역 포함)"],
    ], [2*cm, 13.5*cm])
    E.append(toc)
    E.append(PageBreak())

    # ── 초록 ──
    E.append(Paragraph("초록", Sty["h1"]))
    E.append(hr())
    E.append(Paragraph(
        "최근에 소개된 <b>연속 Skip-gram 모델(Continuous Skip-gram Model)</b>은 대규모의 정확한 "
        "구문론적(syntactic) 및 의미론적(semantic) 단어 관계를 포착하는 고품질 분산 벡터 표현을 "
        "효율적으로 학습하는 방법입니다. 본 논문에서는 벡터의 품질과 학습 속도를 모두 향상시키는 "
        "여러 확장 기법을 제시합니다. 빈번한 단어의 서브샘플링(subsampling)을 통해 상당한 속도 "
        "향상을 얻고, 덜 빈번한 단어의 표현도 더욱 규칙적으로 학습할 수 있습니다. 또한 계층적 "
        "소프트맥스의 간단한 대안으로 <b>부정 샘플링(negative sampling)</b>을 설명합니다.",
        Sty["normal"]))
    E.append(Paragraph(
        "단어 표현의 본질적인 한계는 단어 순서에 무관하며 관용구(idiomatic phrases)를 표현할 수 "
        "없다는 점입니다. 예를 들어 'Canada'와 'Air'의 의미를 단순히 합쳐도 'Air Canada'(항공사)라는 "
        "의미를 얻을 수 없습니다. 이러한 문제에 동기를 받아, 텍스트에서 구문(phrases)을 찾는 간단한 "
        "방법을 제시하고, 수백만 개의 구문에 대해 좋은 벡터 표현을 학습하는 것이 가능함을 보입니다.",
        Sty["normal"]))
    E.append(Spacer(1, 0.2*cm))

    # ── 1절 서론 ──
    E.append(Paragraph("1. 서론 (Introduction)", Sty["h1"]))
    E.append(hr())
    E.append(Paragraph(
        "벡터 공간에서의 단어 분산 표현은 유사한 단어들을 그룹화함으로써 자연어 처리(NLP) 태스크에서 "
        "학습 알고리즘의 성능을 향상시킵니다. 단어 표현의 초기 사용은 1986년 Rumelhart, Hinton, "
        "Williams의 연구[13]로 거슬러 올라갑니다. 이 아이디어는 이후 통계적 언어 모델링[1]에 상당한 "
        "성공을 거두며 적용되었고, 자동 음성 인식, 기계 번역[14, 7], 다양한 NLP 태스크[2, 20, 15, 3, "
        "18, 19, 9]에 응용되었습니다.",
        Sty["normal"]))
    E.append(Paragraph(
        "최근 Mikolov 등[8]은 Skip-gram 모델을 소개했습니다. 이는 대규모 비구조화 텍스트 데이터에서 "
        "고품질 단어 벡터 표현을 효율적으로 학습하는 방법입니다. 이전에 사용된 대부분의 신경망 "
        "아키텍처와 달리, Skip-gram 모델의 학습은 <b>밀집 행렬 곱셈(dense matrix multiplication)을 "
        "포함하지 않습니다.</b> 이로 인해 학습이 극히 효율적입니다: 최적화된 단일 머신 구현은 하루에 "
        "1,000억 단어 이상을 학습할 수 있습니다.",
        Sty["normal"]))
    E.append(Paragraph(
        "신경망으로 계산된 단어 표현은 학습된 벡터가 많은 언어적 규칙성과 패턴을 명시적으로 인코딩하기 "
        "때문에 매우 흥미롭습니다. 많은 패턴이 선형 변환(linear translations)으로 표현될 수 있습니다. "
        "예를 들어, <b>vec('Madrid') − vec('Spain') + vec('France')</b>의 결과는 다른 어떤 단어 벡터보다 "
        "<b>vec('Paris')</b>에 더 가깝습니다[9, 8].",
        Sty["normal"]))
    E.append(Paragraph(
        "본 논문은 원래 Skip-gram 모델의 여러 확장을 제시합니다: (1) 학습 중 빈번한 단어 서브샘플링으로 "
        "약 2x~10x 속도 향상, (2) NCE[4]의 단순화 변형인 부정 샘플링, (3) 단어 기반에서 구문 기반 "
        "모델로의 확장. 최종적으로 단순한 벡터 덧셈으로도 의미 있는 결과를 얻는 흥미로운 특성을 기술합니다.",
        Sty["normal"]))

    E.append(Paragraph("▶ 그림 1 설명: Skip-gram 모델 구조", Sty["h3"]))
    E.append(Paragraph(
        "그림 1은 Skip-gram 모델 아키텍처를 나타냅니다. 입력(Input)으로 현재 단어 w(t)가 주어지면, "
        "투영 레이어(Projection Layer)를 거쳐 출력(Output)으로 주변 단어들 w(t-2), w(t-1), w(t+1), "
        "w(t+2)를 예측합니다. 투영 레이어는 단어 임베딩 행렬로, 각 단어를 고차원 벡터로 변환합니다. "
        "학습 목표는 '주어진 단어 주변에 어떤 단어들이 올지 잘 예측하는 벡터 표현을 찾는 것'입니다.",
        Sty["indent"]))
    E.append(Spacer(1, 0.2*cm))

    # ── 2절 ──
    E.append(Paragraph("2. Skip-gram 모델 (The Skip-gram Model)", Sty["h1"]))
    E.append(hr())
    E.append(Paragraph(
        "Skip-gram 모델의 학습 목표는 문장이나 문서에서 주변 단어들을 예측하는 데 유용한 단어 표현을 "
        "찾는 것입니다. 학습 단어 시퀀스 w₁, w₂, ..., w_T가 주어졌을 때, 평균 로그 확률을 최대화합니다:",
        Sty["normal"]))
    E.append(Paragraph(
        "【 수식 1: Skip-gram 목적 함수 】\n"
        "  (1/T) × Σ(t=1→T) Σ(-c ≤ j ≤ c, j≠0) log p(w(t+j) | w(t))",
        Sty["formula"]))
    E.append(Paragraph(
        "📌 수식 해설: T=전체 단어 수, c=문맥 창 크기, t=현재 단어 위치, j=주변 단어까지의 거리.\n"
        "이 수식은 '각 단어(w_t)를 보고 그 주변 단어들(w_(t+j))이 나타날 확률을 모두 더해 최대화하라'는 의미. "
        "c가 클수록 더 넓은 문맥을 보지만 학습 시간이 증가합니다.",
        Sty["fex"]))
    E.append(Paragraph(
        "기본 Skip-gram 공식은 소프트맥스(softmax) 함수를 사용하여 p(w_(t+j)|w_t)를 정의합니다:",
        Sty["normal"]))
    E.append(Paragraph(
        "【 수식 2: 소프트맥스 확률 】\n"
        "  p(w_O | w_I) = exp(v'_wO ⊤ v_wI) / Σ(w=1→W) exp(v'_w ⊤ v_wI)",
        Sty["formula"]))
    E.append(Paragraph(
        "📌 수식 해설: v_w=단어 w의 입력벡터, v'_w=출력벡터, W=어휘 크기(약 10만~1000만).\n"
        "분자: 두 단어가 관련 있을수록 커지는 값. 분모: 모든 단어에 대해 같은 값을 더해 확률 합=1로 정규화.\n"
        "문제: 분모 계산에 전체 어휘 크기에 비례하는 비용 발생 → 대안 필요!",
        Sty["fex"]))

    E.append(Paragraph("2.1 계층적 소프트맥스 (Hierarchical Softmax)", Sty["h2"]))
    E.append(Paragraph(
        "전체 소프트맥스의 계산 효율적인 근사법으로, Morin과 Bengio[12]가 신경망 언어 모델에 최초 도입했습니다. "
        "W개 출력 노드 대신 약 log₂(W)개 노드만 평가하면 됩니다.",
        Sty["normal"]))
    E.append(Paragraph(
        "계층적 소프트맥스는 W개의 단어를 잎으로 하는 이진 트리를 사용합니다. "
        "각 단어 w는 루트에서 해당 단어까지의 경로 n(w,1)=루트, ..., n(w,L(w))=w로 도달됩니다:",
        Sty["normal"]))
    E.append(Paragraph(
        "【 수식 3: 계층적 소프트맥스 】\n"
        "  p(w|w_I) = Π(j=1→L(w)-1) σ( [[n(w,j+1)=ch(n(w,j))]] · v'_n(w,j) ⊤ v_wI )",
        Sty["formula"]))
    E.append(Paragraph(
        "📌 수식 해설: σ(x)=1/(1+e^(-x)) 시그모이드 함수(값을 0~1 확률로 변환). "
        "[[조건]]=조건이 참이면 +1, 거짓이면 -1. L(w)=경로 길이, 평균적으로 log₂(W).\n"
        "비유: '뿌리'에서 '단어'까지 내려가는 이진 결정 트리. 각 분기(왼쪽/오른쪽)에서 확률을 곱합니다.\n"
        "효과: 1백만 단어라면 1,000,000번 계산 → 약 20번만 계산 (2^20≈1,000,000).",
        Sty["fex"]))
    E.append(Paragraph(
        "우리는 이진 허프만 트리를 사용합니다. 허프만 트리는 빈번한 단어에 짧은 코드를 부여하므로 학습이 빠릅니다.",
        Sty["normal"]))

    E.append(Paragraph("2.2 부정 샘플링 (Negative Sampling)", Sty["h2"]))
    E.append(Paragraph(
        "계층적 소프트맥스의 대안으로 Gutmann과 Hyvarinen[4]의 노이즈 대조 추정(NCE)을 적용한 "
        "부정 샘플링(NEG)을 정의합니다. Skip-gram 모델은 소프트맥스의 log 확률을 정확히 최대화할 필요가 없고, "
        "고품질 벡터 표현을 학습하는 것만이 목표이므로 NCE를 단순화할 수 있습니다:",
        Sty["normal"]))
    E.append(Paragraph(
        "【 수식 4: 부정 샘플링 목적 함수 】\n"
        "  log σ(v'_wO ⊤ v_wI) + Σ(i=1→k) E[w_i ~ P_n(w)][log σ(-v'_wi ⊤ v_wI)]",
        Sty["formula"]))
    E.append(Paragraph(
        "📌 수식 해설: k=부정 샘플 수, P_n(w)=노이즈 분포.\n"
        "① 첫 번째 항: 실제 함께 등장하는 단어 쌍(긍정 샘플)의 점수를 높임\n"
        "② 두 번째 항: 무작위로 선택된 k개의 관련 없는 단어(부정 샘플)의 점수를 낮춤\n"
        "NCE와의 차이: NCE는 노이즈 분포의 확률값도 필요하지만, NEG는 샘플만 필요 → 더 단순.\n"
        "최적 k값: 소규모 학습 데이터 k=5~20, 대규모 데이터 k=2~5.",
        Sty["fex"]))
    E.append(Paragraph(
        "노이즈 분포 P_n(w)로는 유니그램 분포 U(w)를 3/4제곱한 U(w)^(3/4)/Z가 가장 효과적임을 발견했습니다. "
        "이 분포는 빈도가 낮은 단어들을 더 자주 부정 샘플로 선택하게 하여 희귀 단어 표현 학습을 돕습니다.",
        Sty["normal"]))

    E.append(Paragraph("2.3 빈번 단어 서브샘플링 (Subsampling of Frequent Words)", Sty["h2"]))
    E.append(Paragraph(
        "대규모 코퍼스에서 'in', 'the', 'a' 같은 단어들은 수억 번 등장할 수 있습니다. 이런 단어들은 "
        "정보 가치가 낮습니다. 예를 들어 Skip-gram은 'France'와 'Paris'의 공출현에서 이득을 얻지만, "
        "'France'와 'the'의 빈번한 공출현에서는 거의 이득을 얻지 못합니다. 이를 해결하기 위해:",
        Sty["normal"]))
    E.append(Paragraph(
        "【 수식 5: 서브샘플링 제거 확률 】\n"
        "  P(w_i) = 1 − √(t / f(w_i))",
        Sty["formula"]))
    E.append(Paragraph(
        "📌 수식 해설: f(w_i)=단어 w_i의 출현 빈도(전체 단어 중 비율), t=임계값(약 10⁻⁵=0.00001).\n"
        "이 확률로 단어를 학습에서 제외합니다:\n"
        "  • 매우 빈번한 단어 (f >> t): P≈1 → 거의 항상 제외\n"
        "  • 중간 빈도 단어 (f=t): P=0 → 제외 안 됨\n"
        "  • 희귀 단어 (f << t): √(t/f)>1이면 P<0 → 제외 안 됨\n"
        "효과: 학습 속도 2~10배 향상 + 희귀 단어 표현 정확도 향상 (이중 효과).",
        Sty["fex"]))
    E.append(PageBreak())

    # ── 3절 ──
    E.append(Paragraph("3. 실험 결과 (Empirical Results)", Sty["h1"]))
    E.append(hr())
    E.append(Paragraph(
        "계층적 소프트맥스(HS), 노이즈 대조 추정(NCE), 부정 샘플링(NEG), 서브샘플링을 평가합니다. "
        "Mikolov 등[8]이 소개한 유추 추론 태스크를 사용: 'Germany':'Berlin'::'France':? 형식의 문제를 "
        "vec(x)가 코사인 거리 기준으로 vec('Berlin')−vec('Germany')+vec('France')에 가장 가깝도록 해결합니다. "
        "학습 데이터: 10억 단어 뉴스 기사, 어휘 크기 692K (5회 미만 등장 단어 제외).",
        Sty["normal"]))

    E.append(Paragraph("표 1. Skip-gram 300차원 모델의 유추 추론 정확도", Sty["caption"]))
    t1 = mk_table([
        ["방법", "시간(분)", "구문론적 정확도", "의미론적 정확도", "전체 정확도"],
        ["NEG-5", "38", "63%", "54%", "59%"],
        ["NEG-15", "97", "63%", "58%", "61%"],
        ["HS-Huffman", "41", "53%", "40%", "47%"],
        ["NCE-5", "38", "60%", "45%", "53%"],
        ["── 서브샘플링(10⁻⁵) 이후 ──", "", "", "", ""],
        ["NEG-5 + 서브샘플", "14", "61%", "58%", "60%"],
        ["NEG-15 + 서브샘플", "36", "61%", "61%", "61% ★최고"],
        ["HS-Huffman + 서브샘플", "21", "52%", "59%", "55%"],
    ], [3.5*cm, 1.8*cm, 3.3*cm, 3.3*cm, 3.6*cm])
    E.append(t1)
    E.append(Spacer(1, 0.2*cm))
    E.append(Paragraph(
        "핵심 결과: (1) NEG가 HS보다 유추 태스크 성능 우수, (2) 서브샘플링으로 학습 시간이 줄면서 "
        "정확도도 향상 (반직관적 발견), (3) Skip-gram의 선형성이 선형 유추 추론에 적합함을 시사.",
        Sty["normal"]))
    E.append(PageBreak())

    # ── 4절 ──
    E.append(Paragraph("4. 구문 학습 (Learning Phrases)", Sty["h1"]))
    E.append(hr())
    E.append(Paragraph(
        "많은 구문들은 개별 단어 의미의 단순 합성이 아닌 독자적인 의미를 가집니다. 'New York Times'나 "
        "'Toronto Maple Leafs'(아이스하키 팀)는 학습 데이터에서 고유 토큰으로 대체되지만, 'this is' 같은 "
        "바이그램은 변경되지 않습니다. 구문 탐지를 위한 점수 함수:",
        Sty["normal"]))
    E.append(Paragraph(
        "【 수식 6: 구문 점수 함수 】\n"
        "  score(w_i, w_j) = (count(w_i w_j) − δ) / (count(w_i) × count(w_j))",
        Sty["formula"]))
    E.append(Paragraph(
        "📌 수식 해설: count(w_i w_j)=두 단어가 연속으로 나온 횟수, δ=할인 계수(희귀 단어 쌍 과적합 방지).\n"
        "점수가 높을수록 두 단어가 '구문'으로 묶일 가능성 높음. 임계값 이상인 바이그램이 구문으로 사용됩니다.\n"
        "다중 패스: 2~4회 반복 적용으로 더 긴 구문 형성 가능 (예: 'New_York' → 'New_York_Times').",
        Sty["fex"]))

    E.append(Paragraph("표 2. 구문 유추 태스크 예시 (총 3,218개)", Sty["caption"]))
    t2 = mk_table([
        ["카테고리", "단어 A", "단어 B", "단어 C", "단어 D (정답)"],
        ["신문사", "New York", "New York Times", "Baltimore", "Baltimore Sun"],
        ["신문사", "San Jose", "San Jose Mercury News", "Cincinnati", "Cincinnati Enquirer"],
        ["NHL 팀", "Boston", "Boston Bruins", "Montreal", "Montreal Canadiens"],
        ["NHL 팀", "Phoenix", "Phoenix Coyotes", "Nashville", "Nashville Predators"],
        ["NBA 팀", "Detroit", "Detroit Pistons", "Toronto", "Toronto Raptors"],
        ["NBA 팀", "Oakland", "Golden State Warriors", "Memphis", "Memphis Grizzlies"],
        ["항공사", "Austria", "Austrian Airlines", "Spain", "Spainair"],
        ["항공사", "Belgium", "Brussels Airlines", "Greece", "Aegean Airlines"],
        ["회사 임원", "Steve Ballmer", "Microsoft", "Larry Page", "Google"],
        ["회사 임원", "Samuel J. Palmisano", "IBM", "Werner Vogels", "Amazon"],
    ], [2.5*cm, 2.8*cm, 4*cm, 2.5*cm, 3.7*cm])
    E.append(t2)
    E.append(Spacer(1, 0.2*cm))
    E.append(Paragraph(
        "태스크 방식: 처음 세 단어로 네 번째 단어를 예측. 예: vec('Montreal Canadiens') − vec('Montreal') "
        "+ vec('Toronto') ≈ vec('Toronto Maple Leafs'). 최고 모델 정확도: 72%.",
        Sty["normal"]))

    E.append(Paragraph("4.1 구문 Skip-gram 결과", Sty["h2"]))
    E.append(Paragraph("표 3. 구문 유추 데이터셋에서의 Skip-gram 정확도", Sty["caption"]))
    t3 = mk_table([
        ["방법", "차원", "서브샘플링 없음", "10⁻⁵ 서브샘플링"],
        ["NEG-5", "300", "24%", "27%"],
        ["NEG-15", "300", "27%", "42%"],
        ["HS-Huffman", "300", "19%", "47% ★"],
    ], [3*cm, 2*cm, 4.5*cm, 6*cm])
    E.append(t3)
    E.append(Spacer(1, 0.2*cm))
    E.append(Paragraph(
        "놀라운 결과: 서브샘플링 없이는 NEG-15가 최고(27%)였으나, 서브샘플링 적용 후에는 "
        "HS-Huffman이 47%로 최고 성능을 달성. 단어 유추와 구문 유추에서 최적 알고리즘이 다름을 시사합니다.",
        Sty["normal"]))
    E.append(Paragraph(
        "최고 성능 달성: 약 330억 단어 + HS + 1000차원 + 전체 문장 문맥 → <b>72% 정확도</b>.",
        Sty["hl"]))
    E.append(PageBreak())

    # ── 5절 ──
    E.append(Paragraph("5. 덧셈 합성성 (Additive Compositionality)", Sty["h1"]))
    E.append(hr())
    E.append(Paragraph(
        "Skip-gram 표현의 흥미로운 특성: 원소별 벡터 덧셈(element-wise addition)으로 단어들을 의미 있게 결합 가능.",
        Sty["normal"]))

    E.append(Paragraph("▶ 표 4. 두 모델에서 주어진 구문과 가장 가까운 엔티티 예시", Sty["h3"]))
    t4 = mk_table([
        ["기준 구문", "NEG-15 + 서브샘플 결과", "HS + 서브샘플 결과"],
        ["Vasco de Gama\n(바스코 다 가마)", "Lingsugur", "Italian explorer\n(이탈리아 탐험가)"],
        ["Lake Baikal\n(바이칼 호수)", "Great Rift Valley\n(동아프리카 지구대)", "Aral Sea\n(아랄 해)"],
        ["Alan Bean\n(달 걸음 우주인)", "Rebbeca Naomi", "moonwalker\n(달 보행자)"],
        ["Ionian Sea\n(이오니아 해)", "Ruegen (섬)", "Ionian Islands\n(이오니아 제도)"],
        ["chess master\n(체스 마스터)", "chess grandmaster\n(체스 그랜드마스터)", "Garry Kasparov\n(가리 카스파로프)"],
    ], [3.5*cm, 5.5*cm, 6.5*cm])
    E.append(t4)
    E.append(Spacer(1, 0.2*cm))
    E.append(Paragraph(
        "관찰: HS+서브샘플 모델이 더 의미론적으로 정확한 결과를 제공합니다 (이탈리아 탐험가→바스코 다 가마, "
        "달 보행자→알란 빈, 가리 카스파로프→체스 마스터).",
        Sty["normal"]))

    E.append(Paragraph("▶ 표 5. 벡터 덧셈 합성성 예시", Sty["h3"]))
    t5 = mk_table([
        ["벡터 덧셈", "가장 가까운 단어/구문들 (상위 4개)"],
        ["Czech + currency (체코 + 통화)", "koruna, Check crown, Polish zolty, CTK"],
        ["Vietnam + capital (베트남 + 수도)", "Hanoi, Ho Chi Minh City, Viet Nam, Vietnamese"],
        ["German + airlines (독일 + 항공사)", "airline Lufthansa, carrier Lufthansa, flag carrier Lufthansa, Lufthansa"],
        ["Russian + river (러시아 + 강)", "Moscow, Volga River, upriver, Russia"],
        ["French + actress (프랑스 + 여배우)", "Juliette Binoche, Vanessa Paradis, Charlotte Gainsbourg, Cecile De"],
    ], [4.5*cm, 11*cm])
    E.append(t5)
    E.append(Spacer(1, 0.2*cm))
    E.append(Paragraph(
        "수학적 근거: 단어 벡터들은 소프트맥스 비선형성의 입력과 선형 관계에 있습니다. 두 벡터의 합은 "
        "두 맥락 분포의 곱에 해당합니다. 이것은 AND 함수처럼 작동합니다: 두 단어 벡터 모두에게 높은 "
        "확률을 부여받는 단어가 높은 점수를 얻습니다.",
        Sty["normal"]))

    # ── 6절 ──
    E.append(Paragraph("6. 기존 발표 단어 표현과의 비교", Sty["h1"]))
    E.append(hr())
    E.append(Paragraph(
        "비교 대상: Collobert & Weston[2], Turian 등[17], Mnih & Hinton[10]의 공개 모델들.",
        Sty["normal"]))

    E.append(Paragraph("▶ 표 6. 다양한 모델에서 단어와 가장 가까운 토큰 비교", Sty["h3"]))
    t6 = mk_table([
        ["모델 (학습시간)", "Redmond", "Havel", "ninjutsu", "graffiti", "capitulate"],
        ["Collobert 50d\n(2개월)", "conyers\nlubbock\nkeene", "plauen\ndzerzhinsky\nosterreich",
         "reiki\nkohona\nkarate", "cheesecake\ngossip\ndioramas", "abdicate\naccede\nrearm"],
        ["Turian 200d\n(수 주)", "McCarthy\nAlston\nCousins", "Jewell\nArzu\nOvitz",
         "-\n-\n-", "gunfire\nemotion\nimpunity", "-\n-\n-"],
        ["Mnih 100d\n(7일)", "Podhurst\nHarlang\nAgarwal", "Pontiff\nPinochet\nRodionov",
         "-\n-\n-", "anaesthetics\nmonkeys\nJews", "Mavericks\nplanning\nhesitated"],
        ["Skip-Phrase 1000d\n(1일)", "Redmond Wash.\nRedmond Washington\nMicrosoft",
         "Vaclav Havel\npresident Vaclav Havel\nVelvet Revolution",
         "ninja\nmartial arts\nswordsmanship", "spray paint\ngrafitti\ntaggers",
         "capitulation\ncapitulated\ncapitulating"],
    ], [2.5*cm, 2.7*cm, 2.7*cm, 2.5*cm, 2.5*cm, 2.6*cm])
    E.append(t6)
    E.append(Spacer(1, 0.2*cm))
    E.append(Paragraph(
        "결과 해석: Skip-Phrase 모델이 모든 단어에서 더 정확하고 의미론적으로 관련성 높은 결과를 제공합니다. "
        "'Redmond'에 대해 경쟁 모델들은 무관한 지역명을 반환하지만, Skip-gram은 'Microsoft'처럼 "
        "실제로 관련된 단어를 찾습니다. 이 모델은 약 300억 단어로 학습되었는데, 이는 이전 연구보다 "
        "2~3 배 이상 더 많은 데이터입니다.",
        Sty["normal"]))
    E.append(PageBreak())

    # ── 7절 ──
    E.append(Paragraph("7. 결론 (Conclusion)", Sty["h1"]))
    E.append(hr())
    contributions = [
        "Skip-gram 모델로 단어와 구문의 분산 표현을 학습하고, 이 표현들이 정확한 유추 추론을 가능하게 하는 선형 구조를 가짐을 증명",
        "계산 효율적인 모델 아키텍처로 이전 모델보다 수십 배 많은 데이터로 학습 성공",
        "빈번 단어 서브샘플링: 더 빠른 학습과 희귀 단어의 더 나은 표현을 동시에 달성",
        "부정 샘플링(NEG) 알고리즘: 매우 간단하면서도 효과적인 학습 방법, 특히 빈번한 단어에 정확한 표현 학습",
        "단어 벡터를 단순한 벡터 덧셈으로 의미 있게 결합할 수 있음을 발견",
        "성능에 영향을 미치는 핵심 하이퍼파라미터: 모델 아키텍처 선택, 벡터 크기, 서브샘플링 비율, 학습 창 크기",
    ]
    for i, c in enumerate(contributions):
        E.append(Paragraph(f"  {i+1}. {c}", Sty["bullet"]))
    E.append(Spacer(1, 0.2*cm))
    E.append(Paragraph(
        "코드 공개: code.google.com/p/word2vec 에서 학습 코드를 오픈소스로 제공합니다.",
        Sty["hl"]))
    E.append(PageBreak())

    # ── 참고문헌 ──
    E.append(Paragraph("참고문헌 (References)", Sty["h1"]))
    E.append(hr())
    refs = [
        ("[1]", "Yoshua Bengio et al. (2003). 신경 확률 언어 모델. Journal of Machine Learning Research, 3:1137–1155."),
        ("[2]", "Ronan Collobert & Jason Weston (2008). 멀티태스크 학습을 이용한 자연어 처리 통합 아키텍처. ICML."),
        ("[3]", "Xavier Glorot et al. (2011). 대규모 감성 분류를 위한 도메인 적응: 딥러닝 접근법. ICML."),
        ("[4]", "Gutmann & Hyvarinen (2012). 정규화되지 않은 통계 모델의 노이즈 대조 추정. JMLR, 13:307–361."),
        ("[5]", "Mikolov et al. (2011). 순환 신경망 언어 모델의 확장. ICASSP."),
        ("[6]", "Mikolov et al. (2011). 대규모 신경망 언어 모델 학습 전략. ASRU."),
        ("[7]", "Mikolov (2012). 신경망 기반 통계 언어 모델. 박사 논문, 브르노 공과대학교."),
        ("[8]", "Mikolov, Chen, Corrado & Dean (2013). 벡터 공간에서 단어 표현의 효율적인 추정. ICLR Workshop."),
        ("[9]", "Mikolov, Yih & Zweig (2013). 연속 공간 단어 표현의 언어 규칙성. NAACL HLT."),
        ("[10]", "Mnih & Hinton (2009). 확장 가능한 계층적 분산 언어 모델. NIPS, 21:1081–1088."),
        ("[11]", "Mnih & Teh (2012). 신경 확률 언어 모델 학습을 위한 빠르고 간단한 알고리즘. arXiv:1206.6426."),
        ("[12]", "Morin & Bengio (2005). 계층적 확률 신경망 언어 모델. AI & Statistics Workshop."),
        ("[13]", "Rumelhart, Hinton & Williams (1986). 오류 역전파로 표현 학습. Nature, 323(6088):533–536."),
        ("[14]", "Holger Schwenk (2007). 연속 공간 언어 모델. Computer Speech and Language, vol. 21."),
        ("[15]", "Richard Socher et al. (2011). 순환 신경망으로 자연 장면과 자연어 파싱. ICML."),
        ("[16]", "Richard Socher et al. (2012). 순환 행렬-벡터 공간을 통한 의미론적 합성성. EMNLP."),
        ("[17]", "Joseph Turian et al. (2010). 단어 표현: 반지도 학습을 위한 간단하고 일반적인 방법. ACL."),
        ("[18]", "Turney & Pantel (2010). 빈도에서 의미로: 의미론의 벡터 공간 모델. JAIR, 37:141-188."),
        ("[19]", "Peter D. Turney (2013). 단어를 넘어선 분포 의미론: 유추와 패러프레이즈의 지도 학습. TACL."),
        ("[20]", "Weston, Bengio & Usunier (2011). WSABIE: 대규모 어휘 이미지 주석으로의 확장. IJCAI."),
    ]
    ref_data = [["번호", "참고문헌"]] + list(refs)
    tref = mk_table(ref_data, [1.2*cm, 14.3*cm])
    E.append(tref)

    doc.build(E)
    print(f"✅ [v2] 번역 PDF 생성 완료: {path}")
    return path


# ══════════════════════════════════════════════════════════════════════════════
# 문서 2: 분석 리포트 v2 (CBOW 비교, 코드 예시, 알고리즘 흐름도 추가)
# ══════════════════════════════════════════════════════════════════════════════

def build_analysis_v2():
    Sty = S()
    path = os.path.join(OUTPUT_DIR, "02_분석리포트.pdf")
    doc = SimpleDocTemplate(path, pagesize=A4,
                            rightMargin=2.4*cm, leftMargin=2.4*cm,
                            topMargin=2.4*cm, bottomMargin=2.4*cm,
                            title="분석 리포트 - Word2Vec 논문")
    E = cover("【 학술 논문 분석 리포트 】",
              "Distributed Representations of Words and Phrases and their Compositionality",
              Sty)

    # 1. 논문 개요
    E.append(Paragraph("1. 논문 개요", Sty["h1"]))
    E.append(hr())
    info = mk_table([
        ["항목", "내용"],
        ["제목", "Distributed Representations of Words and Phrases and their Compositionality"],
        ["저자", "Tomas Mikolov, Ilya Sutskever, Kai Chen, Greg Corrado, Jeffrey Dean (Google)"],
        ["발표", "arXiv:1310.4546v1, 2013년 10월 16일 (NIPS 2013 게재)"],
        ["분야", "자연어처리(NLP), 딥러닝, 표현 학습(Representation Learning)"],
        ["키워드", "Word2Vec, Skip-gram, 부정 샘플링, 분산 표현, 구문 벡터, 합성성"],
        ["데이터셋", "10억 단어 뉴스 기사(단어 유추), 330억 단어(구문 유추)"],
        ["영향력", "약 20,000회 이상 인용 (AI 역사상 최다 인용 논문 중 하나)"],
    ], [3*cm, 12.5*cm])
    E.append(info)
    E.append(Spacer(1, 0.3*cm))

    # 2. 연구 배경
    E.append(Paragraph("2. 연구 배경 및 동기 분석", Sty["h1"]))
    E.append(hr())
    E.append(Paragraph("2.1 기존 연구의 한계", Sty["h2"]))
    E.append(Paragraph(
        "본 논문의 전작([8], Mikolov et al. 2013a)에서 기본 Word2Vec이 소개되었으나, 이 논문([본 논문])은 "
        "다음 세 가지 핵심 한계를 개선합니다:",
        Sty["normal"]))
    lims = mk_table([
        ["한계", "기존 상태", "이 논문의 해결책"],
        ["계산 속도", "소프트맥스 계산에 O(W) 비용 (W=어휘 크기)", "NEG: O(k), HS: O(log₂W)로 감소"],
        ["불용어 문제", "빈번 단어가 학습 신호를 희석", "서브샘플링으로 불용어 제거"],
        ["구문 표현", "단어 단위만 학습 가능, 구문 표현 불가", "데이터 기반 구문 탐지 후 구문 토큰화"],
    ], [3*cm, 5.5*cm, 7*cm])
    E.append(lims)

    E.append(Paragraph("2.2 CBOW vs. Skip-gram 비교", Sty["h2"]))
    E.append(Paragraph(
        "이전 논문[8]에서 소개된 CBOW와 이 논문의 초점인 Skip-gram의 근본적 차이:",
        Sty["normal"]))
    cbow_sg = mk_table([
        ["특성", "CBOW", "Skip-gram"],
        ["예측 방향", "문맥 → 중심 단어", "중심 단어 → 문맥"],
        ["학습 속도", "빠름 (문맥 평균화 사용)", "느림 (각 문맥 단어 개별 처리)"],
        ["품질(의미론)", "보통", "우수"],
        ["희귀 단어 처리", "상대적으로 열세", "우수 (더 많은 업데이트 기회)"],
        ["이 논문의 초점", "부수적 언급", "주 연구 대상"],
        ["적합 상황", "대규모 데이터, 속도 중시", "소규모 데이터, 품질 중시"],
    ], [3*cm, 5.5*cm, 7*cm])
    E.append(cbow_sg)
    E.append(PageBreak())

    # 3. 핵심 기술 분석
    E.append(Paragraph("3. 핵심 기술 분석", Sty["h1"]))
    E.append(hr())

    E.append(Paragraph("3.1 부정 샘플링(NEG) 심층 분석", Sty["h2"]))
    E.append(Paragraph(
        "NEG의 혁신은 이론적 엄밀성을 포기하고 실용성을 극대화한 결정입니다. "
        "NCE는 소프트맥스 log 확률을 근사 최대화하지만, NEG는 이 성질을 포기합니다. "
        "그럼에도 실험적으로 NEG가 더 나은 결과를 보이는 이유:",
        Sty["normal"]))
    E.append(Paragraph(
        "① 이진 분류의 단순성: 각 단계에서 '진짜 vs. 가짜' 이진 문제만 해결 → 명확한 학습 신호\n"
        "② 파라미터 업데이트 집중: 소수의 단어만 업데이트 → 중요한 단어 쌍에 더 집중\n"
        "③ 노이즈 분포 최적화: U(w)^(3/4)는 빈도 순위를 보존하면서 희귀 단어를 더 자주 샘플링",
        Sty["indent"]))

    E.append(Paragraph("3.2 Skip-gram 학습 알고리즘 단계별 흐름도", Sty["h2"]))
    flow_data = [
        ["단계", "작업", "세부 내용"],
        ["1", "전처리", "텍스트 정제 → 구문 탐지 → 서브샘플링 적용"],
        ["2", "배치 생성", "중심 단어 선택 → 창(window) 내 (w_I, w_O) 쌍 추출"],
        ["3", "긍정 샘플 처리", "v_wI와 v'_wO의 내적 계산 → 시그모이드 적용 → 손실 계산"],
        ["4", "부정 샘플 생성", "P_n(w)=U(w)^(3/4)/Z에서 k개 단어 무작위 추출"],
        ["5", "부정 샘플 처리", "v_wI와 k개 v'_wi의 내적 계산 → 부정 손실 계산"],
        ["6", "역전파", "총 손실(수식 4)로 v_wI, v'_wO, k개 v'_wi 동시 업데이트"],
        ["7", "반복", "전체 코퍼스에 대해 1~6 반복 (통상 1~5 에폭)"],
    ]
    tf = mk_table(flow_data, [1*cm, 3*cm, 11.5*cm])
    E.append(tf)

    E.append(Paragraph("3.3 허프만 트리 vs. 균형 이진 트리", Sty["h2"]))
    E.append(Paragraph(
        "계층적 소프트맥스에서 허프만 트리를 사용하는 것은 중요한 선택입니다.",
        Sty["normal"]))
    tree_cmp = mk_table([
        ["특성", "균형 이진 트리", "허프만 트리"],
        ["구조", "모든 단어가 동일한 깊이", "빈번한 단어는 얕게, 희귀 단어는 깊게"],
        ["평균 경로 길이", "항상 log₂(W)", "빈도 가중 평균 < log₂(W)"],
        ["학습 속도", "예측 가능하지만 최적이 아님", "빈번 단어 처리 시 더 빠름"],
        ["적합성", "이론적 보장 있음", "실용적 효율 높음"],
    ], [3*cm, 5.5*cm, 7*cm])
    E.append(tree_cmp)
    E.append(PageBreak())

    # 4. 실험 설계 분석
    E.append(Paragraph("4. 실험 설계 분석", Sty["h1"]))
    E.append(hr())

    E.append(Paragraph("4.1 유추 추론 태스크 평가 방법론", Sty["h2"]))
    E.append(Paragraph(
        "평가 수식: x = argmax_{v ≠ w_a, w_b, w_c} cos(v, w_b - w_a + w_c)\n"
        "즉, 'A:B::C:D'에서 D = argmax cos-sim(v, vec(B) - vec(A) + vec(C)).\n"
        "단, A, B, C는 검색에서 제외합니다.",
        Sty["indent"]))
    E.append(Paragraph(
        "이 평가 방법의 의의: 단순히 '비슷한 단어 찾기'가 아니라, 벡터 공간의 기하학적 관계(방향성)가 "
        "의미론적 관계를 인코딩하는지 직접 측정합니다. 'king - man + woman = queen'처럼 의미의 "
        "덧셈과 뺄셈이 성립하는지 검증합니다.",
        Sty["normal"]))

    E.append(Paragraph("4.2 실험 결과 심층 분석", Sty["h2"]))
    findings = [
        ("서브샘플링의 역설적 효과",
         "서브샘플링은 학습 데이터를 줄이는데도 불구하고 정확도가 올라갑니다. "
         "NEG-15 기준 의미론적 정확도: 58% → 61% (서브샘플링 후). "
         "이는 불필요한 공출현(노이즈)을 제거함으로써 실질적인 의미 신호에 집중할 수 있기 때문입니다."),
        ("알고리즘별 특성",
         "단어 유추: NEG ≥ NCE > HS. 구문 유추(서브샘플링): HS > NEG. "
         "이 차이는 단어와 구문 데이터의 분포 차이와 관련이 있을 것으로 추정됩니다."),
        ("차원수와 학습 데이터의 중요성",
         "300차원에서 10억 단어로 61%, 1000차원에서 330억 단어로 72% (구문 유추). "
         "데이터 크기 축소(33B→6B)시 72%→66%로 하락. 대규모 데이터가 핵심임을 시사."),
        ("학습 시간 효율",
         "하루에 1,000억 단어 학습 가능 (최적화된 구현). "
         "330억 단어 1000차원 모델도 1일 내 학습. "
         "이전 모델들(수 주~수 개월)과 극적인 대비."),
    ]
    for title, desc in findings:
        E.append(Paragraph(f"<b>• {title}</b>", Sty["bold"]))
        E.append(Paragraph(f"  {desc}", Sty["indent"]))
        E.append(Spacer(1, 0.1*cm))
    E.append(PageBreak())

    # 5. 실용적 활용
    E.append(Paragraph("5. 실용적 활용: Gensim으로 Word2Vec 사용하기", Sty["h1"]))
    E.append(hr())
    E.append(Paragraph(
        "이 논문의 기법은 Python gensim 라이브러리를 통해 쉽게 활용할 수 있습니다:",
        Sty["normal"]))
    E.append(Paragraph("▶ 기본 사용 예시", Sty["h3"]))
    E.append(Paragraph(
        "# gensim으로 Word2Vec 학습\n"
        "from gensim.models import Word2Vec\n\n"
        "# 문장 데이터 (각 문장은 단어 리스트)\n"
        "sentences = [['king', 'queen', 'man', 'woman'], ...]\n\n"
        "# 모델 학습 (논문 설정과 유사)\n"
        "model = Word2Vec(\n"
        "    sentences=sentences,\n"
        "    vector_size=300,   # 벡터 차원수\n"
        "    window=5,          # 문맥 창 크기 (c)\n"
        "    min_count=5,       # 최소 출현 빈도\n"
        "    sg=1,              # 1=Skip-gram, 0=CBOW\n"
        "    negative=15,       # 부정 샘플 수 (k)\n"
        "    sample=1e-5,       # 서브샘플링 임계값 (t)\n"
        "    workers=4          # 병렬 처리 스레드\n"
        ")",
        Sty["code"]))
    E.append(Paragraph("▶ 유추 추론 및 유사도 계산", Sty["h3"]))
    E.append(Paragraph(
        "# 유사 단어 찾기\n"
        "model.wv.most_similar('paris')  # → [('london', 0.85), ...]\n\n"
        "# 유추 추론: king - man + woman = ?\n"
        "model.wv.most_similar(\n"
        "    positive=['king', 'woman'],\n"
        "    negative=['man']\n"
        ")  # → [('queen', 0.78), ...]\n\n"
        "# 두 단어의 코사인 유사도\n"
        "model.wv.similarity('france', 'paris')  # → 0.76\n\n"
        "# 불용어 찾기 (의미론적으로 다른 단어)\n"
        "model.wv.doesnt_match(['france', 'germany', 'banana'])\n"
        "# → 'banana'",
        Sty["code"]))
    E.append(Paragraph(
        "⚡ 주의사항: gensim의 기본값(negative=5, sample=0.001)은 논문 권장값과 다릅니다. "
        "최고 성능을 위해 negative=15, sample=1e-5, vector_size=300 이상 권장.",
        Sty["notice"]))
    E.append(PageBreak())

    # 6. 학술적 기여 및 한계
    E.append(Paragraph("6. 학술적 기여 및 한계 분석", Sty["h1"]))
    E.append(hr())
    E.append(Paragraph("6.1 핵심 학술적 기여 및 중요도", Sty["h2"]))
    contrib = mk_table([
        ["기여", "내용", "중요도"],
        ["부정 샘플링(NEG)", "NCE 단순화, O(W)→O(k) 계산 복잡도 감소", "★★★★★"],
        ["서브샘플링", "속도+품질 동시 향상의 반직관적 발견", "★★★★★"],
        ["구문 벡터", "데이터 기반 구문 탐지, 단어→구문 확장", "★★★★☆"],
        ["덧셈 합성성", "벡터 덧셈의 의미론적 근거 수학적 설명", "★★★★☆"],
        ["대규모 학습", "330억 단어, 1일 내 학습 실증", "★★★☆☆"],
    ], [3.5*cm, 8*cm, 3*cm])
    E.append(contrib)

    E.append(Paragraph("6.2 논문의 한계 및 이후 해결된 문제들", Sty["h2"]))
    limits = mk_table([
        ["한계", "문제 설명", "해결 연구"],
        ["정적 임베딩", "문맥 무관 고정 벡터 → 'bank'(은행/강둑) 구분 불가", "ELMo, BERT (2018~2019)"],
        ["단어 순서 무시", "BoW 기반 → '개가 사람을 물다'≡'사람이 개를 물다'", "RNN, Transformer"],
        ["다의어 처리", "한 단어 = 하나의 벡터, 다중 의미 표현 불가", "BERT, ELMo의 맥락 벡터"],
        ["형태소 무시", "'run'/'running'/'runs' 별개 단어로 취급", "FastText (subword)"],
        ["블랙박스", "벡터가 왜 그 의미를 인코딩하는지 설명 불가", "해석 가능 AI 연구 진행 중"],
    ], [2.5*cm, 6*cm, 7*cm])
    E.append(limits)
    E.append(PageBreak())

    # 7. 역사적 위치 및 영향
    E.append(Paragraph("7. 역사적 위치 및 AI 발전에 미친 영향", Sty["h1"]))
    E.append(hr())
    E.append(Paragraph(
        "이 논문은 'Pre-training의 시대'를 열었다고 평가받습니다. "
        "단어를 의미 있는 벡터로 표현한다는 아이디어가 이후 문장, 문단, 문서 수준으로 확장되었고, "
        "결국 BERT, GPT 같은 대형 언어 모델(LLM)로 이어지는 핵심 기반이 되었습니다.",
        Sty["normal"]))
    timeline = mk_table([
        ["연도", "사건/연구", "Word2Vec과의 관계"],
        ["2013", "Word2Vec v1 [8]", "Skip-gram, CBOW 기본 모델 제안"],
        ["2013", "Word2Vec v2 [본 논문]", "NEG, 서브샘플링, 구문 벡터 추가"],
        ["2014", "GloVe (Pennington et al.)", "전역 행렬 분해로 Word2Vec 보완"],
        ["2015", "doc2vec, GloVe 확장", "문서 수준 임베딩으로 확장"],
        ["2017", "FastText (Bojanowski et al.)", "부분 단어(subword) 기반으로 형태소 처리"],
        ["2018", "ELMo (Peters et al.)", "양방향 LSTM으로 동적 임베딩 도입"],
        ["2018", "BERT (Devlin et al.)", "양방향 Transformer, 전이학습 혁명"],
        ["2019~", "GPT-2/3, T5, RoBERTa 등", "Word2Vec의 사전학습 패러다임을 계승·발전"],
        ["2022~", "ChatGPT, GPT-4, Llama 등", "Word2Vec → BERT → GPT의 진화 최종 결과"],
    ], [1.5*cm, 4.5*cm, 9.5*cm])
    E.append(timeline)
    E.append(Spacer(1, 0.3*cm))
    E.append(Paragraph(
        "★ 핵심 메시지: Word2Vec(2013)은 현재 ChatGPT, Claude, Gemini 등 대형 언어 모델의 원조 기술입니다. "
        "'단어를 벡터로, 유사한 단어를 가깝게'라는 이 논문의 아이디어가 오늘날 AI의 언어 이해 능력의 출발점입니다.",
        Sty["hl"]))
    E.append(PageBreak())

    # 8. 종합 평가
    E.append(Paragraph("8. 종합 평가", Sty["h1"]))
    E.append(hr())
    eval_data = mk_table([
        ["평가 항목", "점수", "근거 및 설명"],
        ["독창성", "★★★★☆", "NEG, 서브샘플링, 구문 확장이 새로운 기여. Skip-gram 자체는 기존 연구 확장"],
        ["기술적 엄밀성", "★★★★☆", "수식 증명 충분. NEG의 이론적 정당화는 다소 경험적"],
        ["실험 충실성", "★★★★★", "다양한 방법 비교, 명확한 평가 태스크, 재현 가능한 설계"],
        ["파급력", "★★★★★", "20,000+ 인용, NLP 패러다임 전환에 결정적 기여"],
        ["재현 가능성", "★★★★★", "코드 공개(word2vec), 수백 개의 재현 사례"],
        ["서술 명확성", "★★★★☆", "수식과 결과가 명확. 일부 직관적 설명 부족"],
        ["종합", "★★★★★", "AI 역사의 이정표 논문. 기술적 우수성과 실용성의 완벽한 조화"],
    ], [3*cm, 2*cm, 10.5*cm])
    E.append(eval_data)
    E.append(Spacer(1, 0.3*cm))
    E.append(Paragraph(
        "최종 평가: 이 논문은 단순한 '알고리즘 개선' 논문을 넘어 자연어 처리의 패러다임을 바꾼 기념비적 작품입니다. "
        "효율적인 알고리즘과 대규모 실험을 통해 단어 의미를 벡터로 표현하는 것이 실용적으로 가능함을 증명했으며, "
        "이는 현대 대형 언어 모델의 토대가 되었습니다.",
        Sty["normal"]))

    doc.build(E)
    print(f"✅ [v2] 분석 리포트 PDF 생성 완료: {path}")
    return path


# ══════════════════════════════════════════════════════════════════════════════
# 문서 3: 핵심 요약 v2 (현대 AI 연결, 인포그래픽 강화, 퀵 레퍼런스 카드)
# ══════════════════════════════════════════════════════════════════════════════

def build_summary_v2():
    Sty = S()
    path = os.path.join(OUTPUT_DIR, "03_핵심요약.pdf")
    doc = SimpleDocTemplate(path, pagesize=A4,
                            rightMargin=2.4*cm, leftMargin=2.4*cm,
                            topMargin=2.4*cm, bottomMargin=2.4*cm,
                            title="핵심 요약 - Word2Vec 논문")
    E = cover("【 핵심 요약 】",
              "Distributed Representations of Words and Phrases and their Compositionality",
              Sty)

    # ── 0. 왜 이 논문인가 ──
    E.append(Paragraph("왜 이 논문인가? — 1분 개요", Sty["h1"]))
    E.append(hr())
    E.append(Paragraph(
        "이 논문 전에는: 컴퓨터가 단어를 단순한 숫자 코드(예: 'dog'=1, 'cat'=2)로만 처리했습니다. "
        "'dog'와 'cat'이 '개'와 '고양이'로 비슷한 동물이라는 것을 컴퓨터는 알지 못했습니다.",
        Sty["normal"]))
    E.append(Paragraph(
        "이 논문 이후: 컴퓨터가 단어를 300개의 숫자(벡터)로 표현하기 시작했고, "
        "비슷한 의미의 단어들은 비슷한 벡터를 갖게 되었습니다. "
        "vec('dog') ≈ vec('puppy'), vec('king') - vec('man') + vec('woman') ≈ vec('queen')",
        Sty["normal"]))
    E.append(Paragraph(
        "ChatGPT, Claude, Gemini와의 연결: 오늘날 AI가 인간 언어를 이해하는 것은 "
        "이 논문에서 시작된 '단어를 벡터로' 아이디어의 직접적인 발전 결과입니다. "
        "Word2Vec → GloVe → ELMo → BERT → GPT → ChatGPT의 진화 계보입니다.",
        Sty["hl"]))

    # ── 1. 핵심 아이디어 5줄 요약 ──
    E.append(Paragraph("5줄로 이해하는 핵심 아이디어", Sty["h1"]))
    E.append(hr())
    five_lines = [
        ("1", "단어를 벡터로", "각 단어를 300개 숫자의 리스트로 표현 → 컴퓨터가 단어 의미를 처리 가능"),
        ("2", "이웃 단어로 학습", "주변에 비슷한 단어가 나오는 단어들은 비슷한 벡터를 갖게 됨"),
        ("3", "빠른 학습 기법", "부정 샘플링(NEG) + 서브샘플링으로 하루 1,000억 단어 처리 가능"),
        ("4", "구문도 학습 가능", "'New York Times'처럼 하나의 단위로 인식되는 구문도 벡터로 표현"),
        ("5", "벡터 수학이 성립", "vec(파리) = vec(수도) + vec(프랑스), 의미론적 수학이 실현됨"),
    ]
    five_tbl = mk_table(
        [["번호", "핵심", "설명"]] + [[n, k, d] for n, k, d in five_lines],
        [1*cm, 3.5*cm, 11*cm]
    )
    E.append(five_tbl)
    E.append(PageBreak())

    # ── 2. 주요 기술 카드 ──
    E.append(Paragraph("주요 기술 빠른 참조 카드", Sty["h1"]))
    E.append(hr())

    techs = [
        {
            "title": "Skip-gram 모델",
            "icon": "🎯",
            "one_liner": "중심 단어 → 주변 단어 예측",
            "how": "각 단어를 보고 앞뒤 c개 단어가 무엇인지 맞추도록 학습",
            "formula": "(1/T)ΣΣ log p(w(t+j)|w(t))",
            "param": "c=창 크기 (보통 5~10), 클수록 정확하지만 느림",
            "result": "하루 1,000억 단어 처리 가능",
        },
        {
            "title": "부정 샘플링 (NEG)",
            "icon": "⚡",
            "one_liner": "전체 어휘 대신 k개 '틀린 답'으로 학습",
            "how": "실제 문맥 단어(+1개)와 무관한 단어(k개)를 구별하도록 이진 분류 학습",
            "formula": "log σ(v'_wO·v_wI) + Σ log σ(-v'_wi·v_wI)",
            "param": "k=부정 샘플 수 (소규모:5~20, 대규모:2~5)",
            "result": "계산 비용 O(W) → O(k), 약 10,000~100,000배 효율화",
        },
        {
            "title": "서브샘플링",
            "icon": "🎲",
            "one_liner": "빈번 단어를 일정 확률로 제거",
            "how": "P(w)=1-√(t/f(w)) 확률로 'the', 'a' 같은 단어를 학습에서 건너뜀",
            "formula": "P(w_i) = 1 - √(t / f(w_i))",
            "param": "t=임계값 (약 10⁻⁵ = 0.00001)",
            "result": "학습 속도 2~10배 향상 + 정확도 동시 향상",
        },
        {
            "title": "구문 탐지",
            "icon": "🔗",
            "one_liner": "자주 함께 나오는 단어 쌍을 하나의 구문으로 인식",
            "how": "score(w_i,w_j) 점수가 임계값 이상인 바이그램을 구문 토큰으로 변환",
            "formula": "score = (count(w_i w_j) - δ) / (count(w_i)×count(w_j))",
            "param": "δ=할인계수, 2~4회 패스로 긴 구문도 형성",
            "result": "구문 유추 태스크 72% 정확도 달성",
        },
        {
            "title": "계층적 소프트맥스 (HS)",
            "icon": "🌲",
            "one_liner": "이진 트리로 소프트맥스 계산 최적화",
            "how": "허프만 트리에서 뿌리→단어 경로의 각 분기 확률의 곱으로 계산",
            "formula": "p(w|w_I) = Π σ([[n(w,j+1)=ch(n(w,j))]·v'_n(w,j)·v_wI)",
            "param": "허프만 트리 사용 (빈번 단어에 짧은 경로)",
            "result": "O(W) → O(log₂W), 구문 유추에서 최고 성능",
        },
    ]
    for tech in techs:
        E.append(Paragraph(f"{tech['icon']} {tech['title']}", Sty["h3"]))
        tch = mk_table([
            ["한 줄 요약", tech["one_liner"]],
            ["작동 원리", tech["how"]],
            ["핵심 수식", tech["formula"]],
            ["주요 파라미터", tech["param"]],
            ["실험 결과", tech["result"]],
        ], [2.5*cm, 13*cm], header_color="#2e5d8e")
        tch.setStyle(TableStyle([
            ("FONTNAME", (0,0), (-1,-1), "Malgun"),
            ("FONTNAME", (0,0), (0,-1), "MalgunBd"),
            ("FONTSIZE", (0,0), (-1,-1), 9),
            ("GRID", (0,0), (-1,-1), 0.5, colors.HexColor("#ccddee")),
            ("BACKGROUND", (0,0), (0,0), colors.HexColor("#fff3cd")),
            ("BACKGROUND", (0,1), (0,1), colors.HexColor("#d4edda")),
            ("BACKGROUND", (0,2), (0,2), colors.HexColor("#d1ecf1")),
            ("BACKGROUND", (0,3), (0,3), colors.HexColor("#e8d5f5")),
            ("BACKGROUND", (0,4), (0,4), colors.HexColor("#fde8e8")),
            ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
            ("TOPPADDING", (0,0), (-1,-1), 5),
            ("BOTTOMPADDING", (0,0), (-1,-1), 5),
            ("LEFTPADDING", (0,0), (-1,-1), 7),
        ]))
        E.append(tch)
        E.append(Spacer(1, 0.25*cm))

    E.append(PageBreak())

    # ── 3. 수식 요약표 ──
    E.append(Paragraph("수식 요약 및 직관적 해석", Sty["h1"]))
    E.append(hr())
    formula_summary = mk_table([
        ["번호", "수식", "핵심 역할", "쉬운 한 줄 설명"],
        ["수식 1", "(1/T)ΣΣ log p(w(t+j)|w(t))", "학습 목표 함수", "주변 단어를 잘 맞출수록 높은 점수"],
        ["수식 2", "exp(v'·v) / Σ exp(v'·v)", "소프트맥스 확률", "전체 어휘 비교 확률 계산 (느림)"],
        ["수식 3", "Π σ([[n=ch(n)]·v'·v)", "계층적 소프트맥스", "트리 경로로 log₂(W)번만 계산"],
        ["수식 4", "log σ(v'·v) + Σlog σ(-v'·v)", "부정 샘플링 목표", "진짜는 가깝게, 가짜는 멀게"],
        ["수식 5", "P(w)=1-√(t/f(w))", "서브샘플링 확률", "빈번 단어 제거 확률 계산"],
        ["수식 6", "(count(ww)-δ)/(count(w)×count(w))", "구문 점수", "함께 많이 나오면 구문으로 묶음"],
    ], [1.5*cm, 4.5*cm, 3.5*cm, 6*cm])
    E.append(formula_summary)
    E.append(PageBreak())

    # ── 4. 실험 결과 ──
    E.append(Paragraph("실험 결과 한눈에 보기", Sty["h1"]))
    E.append(hr())
    E.append(Paragraph("단어 유추 태스크 성능 (300차원, 10억 단어, 692K 어휘)", Sty["h2"]))
    result_tbl = mk_table([
        ["방법", "시간", "구문론적", "의미론적", "전체", "비고"],
        ["NEG-5", "38분", "63%", "54%", "59%", "기준"],
        ["NEG-15", "97분", "63%", "58%", "61%", "고품질"],
        ["HS-Huffman", "41분", "53%", "40%", "47%", ""],
        ["NCE-5", "38분", "60%", "45%", "53%", ""],
        ["NEG-5 +서브샘플", "14분", "61%", "58%", "60%", "⭐속도"],
        ["NEG-15 +서브샘플", "36분", "61%", "61%", "61%", "⭐최고"],
        ["HS +서브샘플", "21분", "52%", "59%", "55%", ""],
    ], [3.5*cm, 1.8*cm, 2.5*cm, 2.5*cm, 2*cm, 3.2*cm])
    E.append(result_tbl)
    E.append(Spacer(1, 0.2*cm))
    E.append(Paragraph("구문 유추 태스크 성능 (300차원, 10억 단어)", Sty["h2"]))
    phrase_tbl = mk_table([
        ["방법", "서브샘플 없음", "서브샘플 10⁻⁵", "변화"],
        ["NEG-5", "24%", "27%", "+3%"],
        ["NEG-15", "27%", "42%", "+15%"],
        ["HS-Huffman", "19%", "47% ★", "+28%"],
    ], [3*cm, 4*cm, 4.5*cm, 4*cm])
    E.append(phrase_tbl)
    E.append(Spacer(1, 0.2*cm))
    E.append(Paragraph(
        "핵심 발견: 서브샘플링 적용 시 HS-Huffman의 성능이 가장 크게 향상(+28%). "
        "구문 학습에서는 서브샘플링이 특히 중요함.",
        Sty["notice"]))
    E.append(PageBreak())

    # ── 5. 용어 사전 (확장) ──
    E.append(Paragraph("전문 용어 완전 사전", Sty["h1"]))
    E.append(hr())
    terms = [
        ("분산 표현 (Distributed Representation)",
         "단어를 여러 숫자로 이루어진 벡터(예: 300개 숫자)로 표현. '고양이'=[0.2,-0.5,0.8,...]. "
         "'분산'이란 의미가 여러 차원에 나뉘어 저장된다는 뜻."),
        ("Word2Vec",
         "2013년 Google이 개발한 단어를 벡터로 변환하는 알고리즘. "
         "Skip-gram과 CBOW 두 방식 포함. '단어2벡터'의 의미."),
        ("Skip-gram 모델",
         "중심 단어를 보고 그 주변 단어들을 예측하는 신경망 모델. "
         "'skip'은 입력→투영→출력에서 중간 레이어를 건너뜀을 의미."),
        ("CBOW (Continuous Bag-of-Words)",
         "Skip-gram의 반대: 주변 단어들로 중심 단어를 예측. 빠르지만 Skip-gram보다 품질 낮음."),
        ("소프트맥스 (Softmax)",
         "숫자들을 0~1 사이의 확률로 변환하되 전체 합=1인 함수. "
         "예: [3,1,2] → [0.67,0.09,0.24]"),
        ("시그모이드 (Sigmoid/σ)",
         "임의의 숫자를 0~1 사이로 변환하는 함수. σ(x)=1/(1+e^(-x)). "
         "0 입력→0.5, 큰 양수→1에 가까움, 큰 음수→0에 가까움."),
        ("계층적 소프트맥스 (Hierarchical Softmax)",
         "이진 트리 구조로 소프트맥스를 근사. O(W)→O(log₂W)로 계산 감소. "
         "1백만 단어: 1,000,000번→20번으로 단축."),
        ("부정 샘플링 (Negative Sampling)",
         "전체 어휘 대신 k개의 '가짜' 단어와 비교해 학습. "
         "빠르고 효과적. 소규모 k=5~20, 대규모 k=2~5."),
        ("서브샘플링 (Subsampling)",
         "'the', '은', '가' 같은 매우 자주 나오는 단어를 학습에서 일정 확률로 제외. "
         "학습 속도 2~10배 향상 + 품질도 향상."),
        ("허프만 코드/트리 (Huffman Code/Tree)",
         "자주 나오는 항목에 짧은 코드(경로)를, 드물게 나오는 항목에 긴 코드를 부여. "
         "'the'같은 빈번한 단어는 트리 맨 위(짧은 경로), 희귀 단어는 깊은 곳."),
        ("코사인 유사도 (Cosine Similarity)",
         "두 벡터가 같은 방향을 가리키는 정도. -1~1 사이. "
         "1=완전히 같은 방향(유사), 0=무관, -1=반대."),
        ("유추 추론 (Analogical Reasoning)",
         "'A:B::C:?'(A의 B는 C의 무엇?). 'Germany:Berlin::France:?' = Paris. "
         "vec(Berlin)-vec(Germany)+vec(France)로 계산."),
        ("바이그램 (Bigram)",
         "연속된 두 단어. 'New York', 'machine learning'. 두 단어 이상 구문."),
        ("PMI (Pointwise Mutual Information)",
         "두 사건이 우연히 함께 일어나는 것보다 얼마나 더 자주 함께 일어나는지. "
         "PMI 높음 = 강한 연관성."),
        ("임베딩 (Embedding)",
         "고차원 데이터(단어, 이미지 등)를 낮은 차원의 조밀한 벡터로 변환하는 과정 또는 결과."),
        ("어휘 (Vocabulary)",
         "모델이 학습한 모든 단어의 목록. 이 논문: 692,000개 (5회 미만 단어 제외)."),
        ("코퍼스 (Corpus)",
         "학습에 사용되는 텍스트 데이터 집합. 이 논문: 10억~330억 단어의 뉴스 기사."),
        ("노이즈 분포 (Noise Distribution, P_n)",
         "부정 샘플링에서 '가짜' 단어를 뽑는 확률 분포. "
         "유니그램 분포 U(w)의 3/4제곱이 최적임을 실험으로 확인."),
    ]
    term_data = [["용어", "설명"]] + [[t, d] for t, d in terms]
    tterm = mk_table(term_data, [4*cm, 11.5*cm])
    tterm.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#1a3a5c")),
        ("TEXTCOLOR", (0,0), (-1,0), colors.white),
        ("FONTNAME", (0,0), (-1,-1), "Malgun"),
        ("FONTNAME", (0,0), (-1,0), "MalgunBd"),
        ("FONTNAME", (0,1), (0,-1), "MalgunBd"),
        ("FONTSIZE", (0,0), (-1,-1), 9),
        ("GRID", (0,0), (-1,-1), 0.5, colors.HexColor("#aaaaaa")),
        ("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.HexColor("#f8fafc"), colors.white]),
        ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
        ("TOPPADDING", (0,0), (-1,-1), 5),
        ("BOTTOMPADDING", (0,0), (-1,-1), 5),
        ("BACKGROUND", (0,1), (0,-1), colors.HexColor("#e8f0f8")),
    ]))
    E.append(tterm)
    E.append(PageBreak())

    # ── 6. ChatGPT와의 연결 ──
    E.append(Paragraph("Word2Vec에서 ChatGPT까지 — 10년의 진화", Sty["h1"]))
    E.append(hr())
    E.append(Paragraph(
        "Word2Vec(2013)이 없었다면 오늘날의 ChatGPT, Claude, Gemini도 없었을 것입니다. "
        "이 논문이 현대 AI 언어 이해의 씨앗을 심었습니다.",
        Sty["hl"]))
    E.append(Spacer(1, 0.2*cm))
    evolution = mk_table([
        ["연도", "기술", "핵심 아이디어", "Word2Vec과의 연결"],
        ["2013", "Word2Vec", "단어 → 고정 벡터 (정적 임베딩)", "이 논문"],
        ["2014", "GloVe", "전역 통계 기반 임베딩", "Word2Vec 보완"],
        ["2017", "FastText", "부분 단어(subword) 임베딩", "형태소 처리 추가"],
        ["2018", "ELMo", "문맥 의존 동적 임베딩", "정적 → 동적 임베딩으로 진화"],
        ["2018", "BERT", "양방향 Transformer + 사전학습", "Word2Vec의 사전학습 개념 확장"],
        ["2019", "GPT-2", "자기회귀적 언어 모델링", "거대 규모의 언어 패턴 학습"],
        ["2022", "ChatGPT", "GPT-3.5 + RLHF 강화학습", "Word2Vec 아이디어의 1000배 확장"],
        ["2024~", "GPT-4, Gemini 등", "멀티모달, 초대규모 LLM", "진화의 정점 (현재 진행 중)"],
    ], [1.3*cm, 2.2*cm, 4.5*cm, 7.5*cm])
    E.append(evolution)
    E.append(Spacer(1, 0.3*cm))
    E.append(Paragraph(
        "핵심 공통점: 모든 현대 언어 AI는 '언어 패턴을 학습하여 벡터 공간에 의미를 인코딩'한다는 "
        "Word2Vec의 핵심 아이디어를 계승합니다. 규모가 달라졌을 뿐(300차원 → 수만 차원, "
        "10억 단어 → 수조 단어), 근본 철학은 같습니다.",
        Sty["normal"]))

    doc.build(E)
    print(f"✅ [v2] 핵심 요약 PDF 생성 완료: {path}")
    return path


# ══════════════════════════════════════════════════════════════════════════════
# 실행
# ══════════════════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    print("PDF v2 (개선판) 생성 시작...")
    p1 = build_translation_v2()
    p2 = build_analysis_v2()
    p3 = build_summary_v2()
    print("\n✅ 모든 PDF v2 생성 완료!")
    print(f"  - {p1}")
    print(f"  - {p2}")
    print(f"  - {p3}")
