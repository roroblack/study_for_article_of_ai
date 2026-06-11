# -*- coding: utf-8 -*-
"""Add GUIDE-standard boxes (term-box / formula-box / easy-box) where missing.

Per-folder audit (01_*.html) showed real content gaps, not mere renames:
  w13: no term-box / formula-box / easy-box   -> add all three
  w16: missing term-box                       -> add term-box
  w19: missing term-box                       -> add term-box
  w20: missing formula-box                    -> add formula-box

Boxes are display-only; they carry no data-tr ids, so the originals-data
coverage (already PASS) is untouched. CSS is injected before </style>;
content is inserted right after the first <h2> of the anchor section.
"""
from __future__ import annotations
import re, glob, os

ROOT = r"c:\_proj\study_for_article_of_ai"

CSS = """
/* GUIDE 표준 박스 (term/formula/easy) */
.term-box{background:#f0fdfa;border:1px solid #a7f3d0;border-radius:8px;padding:12px 14px;margin:10px 0;}
.term-box .tb-title{font-weight:700;color:#0d9488;margin-bottom:4px;}
.formula-box{background:#f8faff;border:2px solid #bfdbfe;border-radius:10px;padding:18px 20px;margin:14px 0;}
.formula-box .fb-title{font-weight:700;color:#1d4ed8;margin-bottom:8px;}
.formula-box .fb-explain{margin-top:10px;font-size:.95rem;color:#334155;}
.formula-box .fb-simple{margin-top:8px;background:#eff6ff;border-radius:6px;padding:8px 12px;color:#1e3a8a;}
.easy-box{background:#fffbeb;border:1px solid #fde68a;border-radius:8px;padding:14px;margin:10px 0;}
.easy-box .eb-title{font-weight:700;color:#b45309;margin-bottom:4px;}
"""

# ---------------------------------------------------------------- content -----
W13 = """
<div class="term-box">
  <div class="tb-title">📘 핵심 용어</div>
  <ul>
    <li><b>Chain-of-Thought / CoT (사고의 연쇄)</b>: 최종 답만 내놓는 대신, 답에 이르는 중간 추론 단계를 차례로 적어 내려가도록 유도하는 프롬프팅 기법.</li>
    <li><b>Few-shot Prompting (퓨샷 프롬프팅)</b>: 모델 파라미터를 갱신하지 않고, 프롬프트에 몇 개의 시연 예시만 넣어 과제를 풀게 하는 방법.</li>
    <li><b>Emergent Ability (창발적 능력)</b>: 모델 규모가 일정 임계점(약 100B 파라미터)을 넘을 때 갑자기 나타나는 능력. CoT 효과도 대형 모델에서만 두드러진다.</li>
  </ul>
</div>
<div class="formula-box">
  <div class="fb-title">📐 수식 1 — 추론 사슬에 대한 주변화(marginalization)</div>
  <div class="formula-content">$$ p(a \\mid q) = \\sum_{z} p(a \\mid z, q)\\, p(z \\mid q) $$</div>
  <div class="fb-explain">
    <b>기호 설명:</b>
    <ul>
      <li>$q$: 질문(prompt), $a$: 최종 답</li>
      <li>$z$: 중간 추론 사슬(reasoning chain) — CoT가 명시적으로 생성하는 부분</li>
      <li>$p(z\\mid q)$: 질문으로부터 그럴듯한 풀이 과정을 만들어낼 확률</li>
    </ul>
  </div>
  <div class="fb-simple">💡 표준 프롬프팅은 $z$를 건너뛰고 곧장 $a$를 추정하지만, CoT는 $z$를 먼저 적어 어려운 문제를 작은 단계들로 쪼갠다. 풀이를 적게 하니 더 잘 맞힌다.</div>
</div>
<div class="easy-box">
  <div class="eb-title">🌱 쉬운 설명</div>
  수학 시험에서 "답: 27" 한 줄만 쓰면 틀리기 쉽지만, "처음에 23개, 20개를 쓰면 3개, 거기에 6개를 더 사면 9개" 처럼 <b>풀이 과정을 또박또박 적으면</b> 실수가 줄어든다. CoT는 AI에게 바로 이 "풀이 과정 적기"를 시키는 방법이다.
</div>
"""

W16 = """
<div class="term-box">
  <div class="tb-title">📘 핵심 용어</div>
  <ul>
    <li><b>DPO — Direct Preference Optimization (직접 선호 최적화)</b>: 별도의 보상 모델(RM)과 강화학습(PPO) 없이, 선호 데이터로 정책(언어모델)을 직접 최적화하는 방법.</li>
    <li><b>Bradley-Terry 모델</b>: 두 응답 중 어느 쪽이 선호되는지를 보상 차이의 시그모이드로 표현하는 고전적 선호 확률 모델.</li>
    <li><b>Reference Policy (참조 정책 $\\pi_{ref}$)</b>: 보통 SFT 모델. DPO는 이 정책에서 너무 멀어지지 않도록 KL 제약을 둔다.</li>
    <li><b>Implicit Reward (암묵적 보상)</b>: DPO가 명시적 RM 없이도 $\\beta\\log\\frac{\\pi_\\theta}{\\pi_{ref}}$ 형태로 내부에 보상을 품고 있다는 개념.</li>
  </ul>
</div>
"""

W19 = """
<div class="term-box">
  <div class="tb-title">📘 핵심 용어</div>
  <ul>
    <li><b>Self-RAG (자기 성찰 검색증강생성)</b>: 모델이 스스로 "언제 검색할지·검색 결과가 유용한지·생성이 근거에 부합하는지"를 판단하며 검색과 생성을 제어하는 프레임워크.</li>
    <li><b>Reflection Token (성찰 토큰)</b>: 생성 과정에 끼워 넣는 특수 토큰. <b>Retrieve</b>(검색 여부), <b>IsRel</b>(관련성), <b>IsSup</b>(근거 지지), <b>IsUse</b>(유용성) 네 종류.</li>
    <li><b>Critic / Critique (비평기)</b>: 생성물의 사실성·근거성을 자체 평가하는 구성요소. Self-RAG에서는 별도 모델 대신 토큰으로 내재화된다.</li>
    <li><b>Segment-level Beam (세그먼트 단위 빔서치)</b>: 성찰 토큰 점수를 반영해 문장/구간 단위로 후보를 고르는 디코딩 방식.</li>
  </ul>
</div>
"""

W20 = """
<div class="formula-box">
  <div class="fb-title">📐 수식 1 — 다중 에이전트 대화의 형식화</div>
  <div class="formula-content">$$ m_{t+1} = A_{r}\\big(\\,\\text{ctx}_t\\,\\big), \\qquad \\text{ctx}_{t+1} = \\text{ctx}_t \\cup \\{m_{t+1}\\} $$</div>
  <div class="fb-explain">
    <b>기호 설명:</b>
    <ul>
      <li>$A_r$: 역할 $r$을 맡은 ConversableAgent(LLM·사람·도구를 백엔드로 가질 수 있음)</li>
      <li>$\\text{ctx}_t$: 시점 $t$까지 누적된 대화 맥락(메시지 이력)</li>
      <li>$m_{t+1}$: 에이전트가 맥락을 보고 생성한 다음 메시지(자연어 또는 코드)</li>
    </ul>
  </div>
  <div class="fb-simple">💡 AutoGen은 하나의 거대한 모델 호출 대신, 여러 에이전트가 <b>맥락을 주고받으며 메시지를 이어 붙이는 대화</b>로 문제를 푼다. 위 식은 "각 차례마다 한 에이전트가 지금까지의 대화를 보고 다음 발화를 더한다"는 뜻이다.</div>
</div>
"""

PLAN = {
    13: ('<div class="paper-section" id="abstract">', W13),
    16: ('<div class="paper-section" id="dpo-abs">',   W16),
    19: ('<div class="paper-section" id="abstract">',  W19),
    20: ('<div class="sec" id="ag-info">',             W20),
}


def insert_after_first_h2(t: str, anchor: str, block: str) -> str:
    ai = t.find(anchor)
    if ai == -1:
        raise RuntimeError(f"anchor not found: {anchor}")
    h2_close = t.find("</h2>", ai)
    if h2_close == -1:
        raise RuntimeError("no </h2> after anchor")
    pos = h2_close + len("</h2>")
    return t[:pos] + "\n" + block + t[pos:]


def main():
    log = []
    for i, (anchor, block) in PLAN.items():
        f = sorted(glob.glob(os.path.join(ROOT, f"w{i}", "01_*.html")))[0]
        t = open(f, encoding="utf-8", errors="ignore").read()
        before = (".term-box" in t, ".formula-box" in t, ".easy-box" in t)
        # inject CSS once
        if "/* GUIDE 표준 박스" not in t:
            t = t.replace("</style>", CSS + "</style>", 1)
        t = insert_after_first_h2(t, anchor, block)
        open(f, "w", encoding="utf-8").write(t)
        after = ("term-box" in t, "formula-box" in t, "easy-box" in t)
        log.append(f"w{i}: term/formula/easy now = {after} (file {os.path.basename(f)})")
    print("\n".join(log))


if __name__ == "__main__":
    main()
