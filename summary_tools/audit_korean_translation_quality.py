#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Audit Korean translation readability quality for weekly HTML outputs."""

from __future__ import annotations

import re
from dataclasses import dataclass
from html import unescape
from html.parser import HTMLParser
from pathlib import Path


ROOT = Path(r"c:\_proj\study_for_article_of_ai")
TARGET_WEEKS = [f"w{i}" for i in range(2, 23)]
REPORT_PATH = ROOT / "translation_quality_w2_w22_report.md"

HANGUL_RE = re.compile(r"[\uac00-\ud7a3]")
LATIN_RE = re.compile(r"[A-Za-z][A-Za-z0-9_.+\-/]{2,}")
MOJIBAKE_RE = re.compile(r"[\ufffd\uf900-\ufaff]|[ÃÂ]")

TECH_ALLOWED = {
    "AI",
    "API",
    "BERT",
    "BLEU",
    "CLIP",
    "CPU",
    "DPO",
    "GPU",
    "GPT",
    "HTML",
    "ICLR",
    "ICML",
    "JSON",
    "LLM",
    "LoRA",
    "MathJax",
    "MoE",
    "NLP",
    "PDF",
    "RAG",
    "RLHF",
    "SOTA",
    "Transformer",
    "VQA",
}


@dataclass
class QualityRow:
    week: str
    tr_blocks: int
    empty_blocks: int
    hangul_ratio: float
    mojibake_per_10k: float
    english_token_ratio: float
    suspicious_english_tokens: int
    avg_chars_per_block: float
    score: float
    verdict: str
    notes: str


class TranslationTextParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.in_script = False
        self.in_style = False
        self.capture_depth = 0
        self.current: list[str] = []
        self.blocks: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag == "script":
            self.in_script = True
            return
        if tag == "style":
            self.in_style = True
            return
        if self.in_script or self.in_style:
            return
        attr = dict(attrs)
        classes = set((attr.get("class") or "").split())
        if "tr" in classes:
            self.capture_depth = 1
            self.current = []
        elif self.capture_depth:
            self.capture_depth += 1

    def handle_endtag(self, tag: str) -> None:
        if tag == "script":
            self.in_script = False
            return
        if tag == "style":
            self.in_style = False
            return
        if self.capture_depth:
            self.capture_depth -= 1
            if self.capture_depth == 0:
                text = normalize_text(" ".join(self.current))
                self.blocks.append(text)
                self.current = []

    def handle_data(self, data: str) -> None:
        if self.capture_depth and not self.in_script and not self.in_style:
            self.current.append(data)


def read_text(path: Path) -> str:
    for encoding in ("utf-8-sig", "utf-8", "cp949", "latin1"):
        try:
            return path.read_text(encoding=encoding)
        except UnicodeDecodeError:
            continue
    return path.read_text(encoding="utf-8", errors="ignore")


def normalize_text(text: str) -> str:
    return re.sub(r"\s+", " ", unescape(text)).strip()


def extract_translation_blocks(html_text: str) -> list[str]:
    parser = TranslationTextParser()
    parser.feed(html_text)
    return parser.blocks


def visible_translation_text(blocks: list[str]) -> str:
    return "\n".join(block for block in blocks if block)


def suspicious_english_count(tokens: list[str]) -> int:
    count = 0
    for token in tokens:
        if token in TECH_ALLOWED:
            continue
        if token.upper() in TECH_ALLOWED:
            continue
        if re.fullmatch(r"[A-Z]{2,}[A-Za-z0-9_.+\-/]*", token):
            continue
        count += 1
    return count


def audit_week(week: str) -> QualityRow:
    week_dir = ROOT / week
    html_files = sorted(week_dir.glob("01_*.html"))
    if not html_files:
        return QualityRow(week, 0, 0, 0, 999, 100, 999, 0, 0, "FAIL", "01_*.html missing")

    html_text = read_text(html_files[0])
    blocks = extract_translation_blocks(html_text)
    text = visible_translation_text(blocks)
    chars = len(text)
    hangul = len(HANGUL_RE.findall(text))
    mojibake = len(MOJIBAKE_RE.findall(text))
    latin_tokens = LATIN_RE.findall(text)
    words = re.findall(r"[\uac00-\ud7a3]+|[A-Za-z][A-Za-z0-9_.+\-/]{2,}", text)
    empty_blocks = sum(1 for block in blocks if not block.strip())
    suspicious = suspicious_english_count(latin_tokens)

    hangul_ratio = hangul / chars * 100 if chars else 0.0
    mojibake_per_10k = mojibake / chars * 10000 if chars else 999.0
    english_token_ratio = len(latin_tokens) / len(words) * 100 if words else 100.0
    avg_chars = chars / len(blocks) if blocks else 0.0

    score = 100.0
    if hangul_ratio < 45:
        score -= min(30, (45 - hangul_ratio) * 1.2)
    if mojibake_per_10k > 3:
        score -= min(35, (mojibake_per_10k - 3) * 3)
    if english_token_ratio > 22:
        score -= min(20, (english_token_ratio - 22) * 0.8)
    if empty_blocks:
        score -= min(10, empty_blocks * 2)
    if avg_chars < 60:
        score -= 5
    score = max(0.0, min(100.0, score))

    notes: list[str] = []
    if hangul_ratio < 45:
        notes.append("Korean ratio low")
    if mojibake_per_10k > 3:
        notes.append("possible mojibake")
    if english_token_ratio > 22:
        notes.append("English token ratio high")
    if empty_blocks:
        notes.append(f"empty translation blocks={empty_blocks}")
    if not notes:
        notes.append("readability metrics look healthy")

    verdict = "PASS" if score >= 85 and mojibake_per_10k <= 3 and empty_blocks == 0 else "REVIEW"
    if score < 70:
        verdict = "FAIL"

    return QualityRow(
        week=week,
        tr_blocks=len(blocks),
        empty_blocks=empty_blocks,
        hangul_ratio=hangul_ratio,
        mojibake_per_10k=mojibake_per_10k,
        english_token_ratio=english_token_ratio,
        suspicious_english_tokens=suspicious,
        avg_chars_per_block=avg_chars,
        score=score,
        verdict=verdict,
        notes="; ".join(notes),
    )


def render_report(rows: list[QualityRow]) -> str:
    review_rows = [row for row in rows if row.verdict != "PASS"]
    avg_score = sum(row.score for row in rows) / len(rows) if rows else 0.0
    lines = [
        "# w2-w22 Korean translation quality report",
        "",
        "Scope: `w2` through `w22`, `01_*.html` translation text only.",
        "",
        "Checks:",
        "- Korean readability proxy: Hangul character ratio in translated blocks",
        "- Mojibake proxy: replacement characters, compatibility ideographs, and common broken-encoding markers",
        "- English leakage proxy: Latin technical tokens in translated blocks",
        "- Structure proxy: empty `.tr` translation blocks and average translated block length",
        "",
        f"Overall: {len(rows) - len(review_rows)}/{len(rows)} PASS, average score {avg_score:.1f}/100",
        "",
        "| Week | Verdict | Score | Blocks | Empty | Hangul ratio | Mojibake/10k | English token ratio | Avg chars/block | Notes |",
        "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |",
    ]
    for row in rows:
        lines.append(
            f"| {row.week} | {row.verdict} | {row.score:.1f} | {row.tr_blocks} | {row.empty_blocks} | "
            f"{row.hangul_ratio:.1f}% | {row.mojibake_per_10k:.2f} | {row.english_token_ratio:.1f}% | "
            f"{row.avg_chars_per_block:.1f} | {row.notes} |"
        )

    lines.extend(
        [
            "",
            "## Interpretation",
            "",
            "- PASS means the translated Korean text is structurally present and shows no strong encoding/readability warning by these heuristics.",
            "- REVIEW means the file is probably usable but has measurable risk, usually because technical English terms are dense or mojibake-like characters appear.",
            "- This report does not prove semantic faithfulness sentence by sentence; it complements the completeness report, which checks source coverage.",
            "",
        ]
    )
    return "\n".join(lines)


def main() -> None:
    rows = [audit_week(week) for week in TARGET_WEEKS]
    report = render_report(rows)
    REPORT_PATH.write_text(report, encoding="utf-8")
    print(report)


if __name__ == "__main__":
    main()
