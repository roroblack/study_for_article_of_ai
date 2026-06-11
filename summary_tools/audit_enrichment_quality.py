#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Audit enrichment quality for w2-w22 using w1-w7 as baseline."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path


ROOT = Path(r"c:\_proj\study_for_article_of_ai")
BASELINE_WEEKS = [f"w{i}" for i in range(1, 8)]
TARGET_WEEKS = [f"w{i}" for i in range(2, 23)]
REPORT_PATH = ROOT / "w2_w22_enrichment_quality_report.md"


@dataclass
class WeekMetrics:
    week: str
    f01_formula: int
    f01_easy: int
    f01_term: int
    f01_one_line: int
    f03_formula: int
    f03_explain: int
    f03_one_line: int
    pdf_figures: int
    pdf_tables: int
    html_figure_blocks: int
    html_table_blocks: int
    formula_ratio: float
    explain_ratio: float
    summary_ratio: float
    figure_coverage: float | None
    table_coverage: float | None
    figure_missing: float | None
    table_missing: float | None


def read_text(path: Path) -> str:
    for encoding in ("utf-8-sig", "utf-8", "cp949", "latin1"):
        try:
            return path.read_text(encoding=encoding)
        except UnicodeDecodeError:
            continue
    return path.read_text(encoding="utf-8", errors="ignore")


def strip_nonvisible(html_text: str) -> str:
    text = re.sub(r"<script[\s\S]*?</script>", " ", html_text, flags=re.IGNORECASE)
    text = re.sub(r"<style[\s\S]*?</style>", " ", text, flags=re.IGNORECASE)
    text = re.sub(r"<[^>]+>", " ", text)
    return re.sub(r"\s+", " ", text)


def count_opening_tags(html_text: str, class_name: str) -> int:
    pattern = rf'<(?:div|section)[^>]*class=["\'][^"\']*\b{re.escape(class_name)}\b[^"\']*["\']'
    return len(re.findall(pattern, html_text, flags=re.IGNORECASE))


def count_any_tags(html_text: str, tag_name: str) -> int:
    return len(re.findall(rf"<{tag_name}\b", html_text, flags=re.IGNORECASE))


def unique_caption_numbers(text: str, label: str) -> set[str]:
    pattern = rf"\b{label}\s*([A-Za-z]?\d+)\b"
    return set(re.findall(pattern, text, flags=re.IGNORECASE))


def count_pdf_caption_items(extracted_text: str, label: str) -> int:
    numbers = unique_caption_numbers(extracted_text, label)
    if numbers:
        return len(numbers)
    return len(re.findall(rf"\b{label}\b", extracted_text, flags=re.IGNORECASE))


def find_file(week_dir: Path, prefix: str) -> Path | None:
    files = sorted(week_dir.glob(f"{prefix}_*.html"))
    return files[0] if files else None


def collect_raw_counts(week: str) -> dict[str, int]:
    week_dir = ROOT / week
    html01_path = find_file(week_dir, "01")
    html02_path = find_file(week_dir, "02")
    html03_path = find_file(week_dir, "03")
    html01 = read_text(html01_path) if html01_path else ""
    html02 = read_text(html02_path) if html02_path else ""
    html03 = read_text(html03_path) if html03_path else ""
    visible01 = strip_nonvisible(html01)
    visible_all = strip_nonvisible(html01 + html02 + html03)
    visible03 = strip_nonvisible(html03)
    extracted_files = sorted(week_dir.glob("*.extracted.txt")) or sorted(week_dir.glob("extracted*.txt"))
    extracted_text = "\n".join(read_text(path) for path in extracted_files)

    counts = {
        "f01_formula": count_opening_tags(html01, "formula-box"),
        "f01_easy": count_opening_tags(html01, "easy-box"),
        "f01_term": count_opening_tags(html01, "term-box"),
        "f01_one_line": len(re.findall(r"한\s*줄\s*요약|한\s*줄로", visible01)),
        "f03_formula": (
            count_opening_tags(html03, "formula-full")
            + count_opening_tags(html03, "formula-card")
            + count_opening_tags(html03, "fml")
        ),
        "f03_explain": (
            count_opening_tags(html03, "summary-final")
            + count_opening_tags(html03, "idea")
            + count_opening_tags(html03, "qa-item")
            + count_opening_tags(html03, "term-row")
            + count_opening_tags(html03, "flow-box")
        ),
        "f03_one_line": (
            len(re.findall(r"한\s*눈에\s*보는|한\s*줄", visible03))
            + count_opening_tags(html03, "tagline")
        ),
        "pdf_figures": count_pdf_caption_items(extracted_text, "Figure"),
        "pdf_tables": count_pdf_caption_items(extracted_text, "Table"),
        "html_figure_blocks": (
            count_opening_tags(html01, "figure-desc")
            + len(re.findall(r"\bFigure\s*[A-Za-z]?\d+\b", visible_all, flags=re.IGNORECASE))
            + len(re.findall(r"\b그림\s*\d+\b", visible_all))
        ),
        "html_table_blocks": (
            count_any_tags(html01 + html02 + html03, "table")
            + len(re.findall(r"\bTable\s*[A-Za-z]?\d+\b", visible_all, flags=re.IGNORECASE))
            + len(re.findall(r"\b표\s*\d+\b", visible_all))
        ),
    }
    return counts


def avg(values: list[float]) -> float:
    return sum(values) / len(values) if values else 0.0


def make_metrics(week: str, baseline: dict[str, float]) -> WeekMetrics:
    counts = collect_raw_counts(week)
    formula_total = counts["f01_formula"] + counts["f03_formula"]
    explain_total = counts["f01_easy"] + counts["f01_term"] + counts["f03_explain"]
    summary_total = counts["f01_one_line"] + counts["f03_one_line"]

    formula_ratio = (formula_total / baseline["formula_total"] * 100.0) if baseline["formula_total"] else 0.0
    explain_ratio = (explain_total / baseline["explain_total"] * 100.0) if baseline["explain_total"] else 0.0
    summary_ratio = (summary_total / baseline["summary_total"] * 100.0) if baseline["summary_total"] else 0.0

    def coverage(html_count: int, pdf_count: int) -> float | None:
        if pdf_count <= 0:
            return None
        return min(html_count, pdf_count) / pdf_count * 100.0

    figure_coverage = coverage(counts["html_figure_blocks"], counts["pdf_figures"])
    table_coverage = coverage(counts["html_table_blocks"], counts["pdf_tables"])
    figure_missing = None if figure_coverage is None else 100.0 - figure_coverage
    table_missing = None if table_coverage is None else 100.0 - table_coverage

    return WeekMetrics(
        week=week,
        f01_formula=counts["f01_formula"],
        f01_easy=counts["f01_easy"],
        f01_term=counts["f01_term"],
        f01_one_line=counts["f01_one_line"],
        f03_formula=counts["f03_formula"],
        f03_explain=counts["f03_explain"],
        f03_one_line=counts["f03_one_line"],
        pdf_figures=counts["pdf_figures"],
        pdf_tables=counts["pdf_tables"],
        html_figure_blocks=counts["html_figure_blocks"],
        html_table_blocks=counts["html_table_blocks"],
        formula_ratio=formula_ratio,
        explain_ratio=explain_ratio,
        summary_ratio=summary_ratio,
        figure_coverage=figure_coverage,
        table_coverage=table_coverage,
        figure_missing=figure_missing,
        table_missing=table_missing,
    )


def grade(ratio: float) -> str:
    if ratio >= 110:
        return "baseline 이상"
    if ratio >= 85:
        return "baseline 근접"
    if ratio >= 60:
        return "보강 필요"
    return "많이 부족"


def fmt_pct(value: float | None) -> str:
    if value is None:
        return "N/A"
    return f"{value:.1f}%"


def render_report(metrics: list[WeekMetrics], baseline: dict[str, float]) -> str:
    lines = [
        "# w2-w22 보강 요소 품질 검수 리포트",
        "",
        "기준:",
        "- 기준선은 `w1~w7`의 평균 구조 밀도",
        "- 수식 품질 대용 지표: `01_한글번역` 수식 박스 + `03_핵심요약` 수식 카드 수",
        "- 이해 보조 대용 지표: `easy-box`, `term-box`, `idea`, `summary-final`, `qa-item`, `flow-box` 수",
        "- 한줄요약 대용 지표: `한 줄 요약`, `한 줄로`, `한눈에` 문구와 `tagline` 존재량",
        "- 그림/표 누락률: PDF 추출 텍스트의 `Figure/Table` 개수 대비 HTML 산출물의 노출 개수",
        "",
        "기준선 평균(`w1~w7`):",
        f"- 수식 요소 평균: {baseline['formula_total']:.2f}",
        f"- 이해 보조 요소 평균: {baseline['explain_total']:.2f}",
        f"- 한줄요약 요소 평균: {baseline['summary_total']:.2f}",
        "",
        "| Week | 수식비율 | 판정 | 이해보조비율 | 판정 | 한줄요약비율 | 판정 | Figure 커버리지 | Figure 누락 | Table 커버리지 | Table 누락 |",
        "| --- | ---: | --- | ---: | --- | ---: | --- | ---: | ---: | ---: | ---: |",
    ]

    for row in metrics:
        lines.append(
            f"| {row.week} | {row.formula_ratio:.1f}% | {grade(row.formula_ratio)} | "
            f"{row.explain_ratio:.1f}% | {grade(row.explain_ratio)} | "
            f"{row.summary_ratio:.1f}% | {grade(row.summary_ratio)} | "
            f"{fmt_pct(row.figure_coverage)} | {fmt_pct(row.figure_missing)} | "
            f"{fmt_pct(row.table_coverage)} | {fmt_pct(row.table_missing)} |"
        )

    weak_formula = [m.week for m in metrics if m.formula_ratio < 60]
    weak_explain = [m.week for m in metrics if m.explain_ratio < 60]
    weak_summary = [m.week for m in metrics if m.summary_ratio < 60]
    high_figure_missing = [m.week for m in metrics if (m.figure_missing or 0) >= 40]
    high_table_missing = [m.week for m in metrics if (m.table_missing or 0) >= 40]

    lines.extend(
        [
            "",
            "## 요약",
            "",
            "이 리포트는 내용의 정답성보다는 `구조적 충실도`를 보는 검수입니다. 즉, w1~w7에서 보이던 수식 박스, 쉬운 설명, 한줄요약, 표/그림 반영 정도가 이후 주차에도 비슷한 밀도로 구현되었는지를 보는 용도입니다.",
            "",
            f"- 수식 요소가 기준선보다 많이 부족한 주차: {', '.join(weak_formula) if weak_formula else '없음'}",
            f"- 이해 보조 요소가 기준선보다 많이 부족한 주차: {', '.join(weak_explain) if weak_explain else '없음'}",
            f"- 한줄요약 요소가 기준선보다 많이 부족한 주차: {', '.join(weak_summary) if weak_summary else '없음'}",
            f"- Figure 누락률이 40% 이상인 주차: {', '.join(high_figure_missing) if high_figure_missing else '없음'}",
            f"- Table 누락률이 40% 이상인 주차: {', '.join(high_table_missing) if high_table_missing else '없음'}",
            "",
            "## 상세 수치",
            "",
            "| Week | 01 수식 | 01 easy | 01 term | 01 한줄 | 03 수식 | 03 설명블록 | 03 한줄 | PDF Figure | HTML Figure | PDF Table | HTML Table |",
            "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
        ]
    )

    for row in metrics:
        lines.append(
            f"| {row.week} | {row.f01_formula} | {row.f01_easy} | {row.f01_term} | {row.f01_one_line} | "
            f"{row.f03_formula} | {row.f03_explain} | {row.f03_one_line} | "
            f"{row.pdf_figures} | {row.html_figure_blocks} | {row.pdf_tables} | {row.html_table_blocks} |"
        )

    lines.extend(
        [
            "",
            "## 해석 시 주의",
            "",
            "- 이 수치는 내용의 정확도 자체보다 `구성 요소가 얼마나 들어갔는가`를 보는 정량 검수입니다.",
            "- Figure/Table 개수는 PDF 추출 텍스트의 `Figure N`, `Table N` 패턴을 기준으로 세므로, 원문 PDF의 OCR 상태나 캡션 표기 방식에 따라 일부 오차가 있을 수 있습니다.",
            "- HTML 쪽도 실제 이미지를 넣지 않고 설명 블록이나 캡션만 남긴 경우가 있어, 본 리포트의 그림/표 커버리지는 보수적으로 해석하는 편이 맞습니다.",
            "",
        ]
    )
    return "\n".join(lines)


def main() -> None:
    baseline_counts = [collect_raw_counts(week) for week in BASELINE_WEEKS]
    baseline = {
        "formula_total": avg([row["f01_formula"] + row["f03_formula"] for row in baseline_counts]),
        "explain_total": avg([row["f01_easy"] + row["f01_term"] + row["f03_explain"] for row in baseline_counts]),
        "summary_total": avg([row["f01_one_line"] + row["f03_one_line"] for row in baseline_counts]),
    }
    metrics = [make_metrics(week, baseline) for week in TARGET_WEEKS]
    report = render_report(metrics, baseline)
    REPORT_PATH.write_text(report, encoding="utf-8")
    print(report)


if __name__ == "__main__":
    main()
