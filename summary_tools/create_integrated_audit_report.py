#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Create an integrated audit report for w2-w22 outputs."""

from __future__ import annotations

import importlib.util
import re
import sys
from pathlib import Path


ROOT = Path(r"c:\_proj\study_for_article_of_ai")
TARGET_WEEKS = [f"w{i}" for i in range(2, 23)]
REPORT_PATH = ROOT / "w2_w22_integrated_audit_report.md"


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Cannot load module: {path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def pct(numerator: int | float, denominator: int | float) -> str:
    if denominator <= 0:
        return "N/A"
    return f"{min(numerator, denominator) / denominator * 100:.1f}%"


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="ignore")


def collect_image_table_rows() -> list[dict[str, int | str]]:
    rows = []
    for week in TARGET_WEEKS:
        html_path = next((ROOT / week).glob("01_*.html"))
        html = read_text(html_path)
        figures = len(re.findall(r'<figure class="pdf-inline-visual"', html))
        img_tags = len(re.findall(r'src="data:image/jpeg;base64,', html))
        tables = len(re.findall(r'data-pdf-kind="Table"', html))
        rebuilt = len(re.findall(r'<table class="pdf-rebuilt-table"', html))
        buttons = len(re.findall(r'class="pdf-image-toggle"', html))
        fallback_section = re.search(r'<section class="pdf-inline-visuals-missing">([\s\S]*?)</section>', html)
        fallback = len(re.findall(r'<figure class="pdf-inline-visual"', fallback_section.group(1))) if fallback_section else 0
        rows.append(
            {
                "week": week,
                "visuals": max(figures, img_tags),
                "figures": figures,
                "img_tags": img_tags,
                "tables": tables,
                "rebuilt": rebuilt,
                "buttons": buttons,
                "fallback": fallback,
            }
        )
    return rows


def collect_enrichment_rows() -> list[dict[str, float | str]]:
    module = load_module("audit_enrichment_quality", ROOT / "summary_tools" / "audit_enrichment_quality.py")
    baseline_counts = [module.collect_raw_counts(week) for week in module.BASELINE_WEEKS]
    baseline = {
        "formula_total": module.avg([row["f01_formula"] + row["f03_formula"] for row in baseline_counts]),
        "explain_total": module.avg([row["f01_easy"] + row["f01_term"] + row["f03_explain"] for row in baseline_counts]),
        "summary_total": module.avg([row["f01_one_line"] + row["f03_one_line"] for row in baseline_counts]),
    }
    rows = []
    for week in TARGET_WEEKS:
        metric = module.make_metrics(week, baseline)
        rows.append(
            {
                "week": week,
                "formula": metric.formula_ratio,
                "explain": metric.explain_ratio,
                "summary": metric.summary_ratio,
                "figure_missing": metric.figure_missing or 0.0,
                "table_missing": metric.table_missing or 0.0,
            }
        )
    return rows


def main() -> None:
    completeness = load_module(
        "audit_translation_completeness",
        ROOT / "summary_tools" / "audit_translation_completeness.py",
    )
    quality = load_module(
        "audit_korean_translation_quality",
        ROOT / "summary_tools" / "audit_korean_translation_quality.py",
    )

    completeness_rows = [completeness.audit_week(ROOT / week) for week in TARGET_WEEKS]
    quality_rows = [quality.audit_week(week) for week in TARGET_WEEKS]
    visual_rows = collect_image_table_rows()
    enrichment_rows = collect_enrichment_rows()

    total_visuals = sum(int(row["visuals"]) for row in visual_rows)
    total_images = sum(int(row["img_tags"]) for row in visual_rows)
    total_tables = sum(int(row["tables"]) for row in visual_rows)
    total_rebuilt = sum(int(row["rebuilt"]) for row in visual_rows)
    total_buttons = sum(int(row["buttons"]) for row in visual_rows)
    total_fallback = sum(int(row["fallback"]) for row in visual_rows)

    completeness_pass = sum(1 for row in completeness_rows if row.verdict == "PASS")
    quality_pass = sum(1 for row in quality_rows if row.verdict == "PASS")
    avg_quality = sum(row.score for row in quality_rows) / len(quality_rows)
    min_quality = min(row.score for row in quality_rows)

    enrichment_critical = [
        row["week"]
        for row in enrichment_rows
        if row["formula"] < 60 or row["explain"] < 60 or row["summary"] < 60
    ]
    enrichment_review = [
        row["week"]
        for row in enrichment_rows
        if row["formula"] < 85 or row["explain"] < 85 or row["summary"] < 85
    ]

    lines = [
        "# w2-w22 integrated audit report",
        "",
        "This report combines the audit signals produced so far: source completeness, Korean translation quality, enrichment elements, and visible Figure/Table handling.",
        "",
        "## Executive summary",
        "",
        f"- Source completeness: {completeness_pass}/{len(completeness_rows)} PASS.",
        f"- Korean translation quality: {quality_pass}/{len(quality_rows)} PASS, average score {avg_quality:.1f}/100, minimum score {min_quality:.1f}/100.",
        f"- Visual rendering: {pct(total_images, total_visuals)} ({total_images}/{total_visuals}) of PDF Figure/Table items are present as renderable base64 `<img>` tags.",
        f"- Table reconstruction: {pct(total_rebuilt, total_tables)} ({total_rebuilt}/{total_tables}) of PDF Tables were safely reconstructed as HTML tables.",
        f"- Source-image toggle for rebuilt tables: {pct(total_buttons, total_rebuilt)} ({total_buttons}/{total_rebuilt}) of rebuilt tables have a source image button.",
        f"- Enrichment critical shortages: {', '.join(enrichment_critical) if enrichment_critical else 'none'}.",
        "",
        "## Main table",
        "",
        "| Week | Complete | Korean quality | Quality score | Visual img | Table HTML | Source button | Enrichment review |",
        "| --- | --- | --- | ---: | ---: | ---: | ---: | --- |",
    ]

    q_by_week = {row.week: row for row in quality_rows}
    c_by_week = {row.week: row for row in completeness_rows}
    v_by_week = {str(row["week"]): row for row in visual_rows}
    e_by_week = {str(row["week"]): row for row in enrichment_rows}

    for week in TARGET_WEEKS:
        q = q_by_week[week]
        c = c_by_week[week]
        v = v_by_week[week]
        e = e_by_week[week]
        review_notes = []
        if e["formula"] < 85:
            review_notes.append("formula")
        if e["explain"] < 85:
            review_notes.append("explain")
        if e["summary"] < 85:
            review_notes.append("one-line")
        lines.append(
            f"| {week} | {c.verdict} | {q.verdict} | {q.score:.1f} | "
            f"{pct(int(v['img_tags']), int(v['visuals']))} | "
            f"{pct(int(v['rebuilt']), int(v['tables']))} | "
            f"{pct(int(v['buttons']), int(v['rebuilt']))} | "
            f"{', '.join(review_notes) if review_notes else 'ok'} |"
        )

    lines.extend(
        [
            "",
            "## Notes",
            "",
            "- Completeness checks whether original PDF text is covered by the translation mapping. It does not by itself judge Korean readability.",
            "- Korean quality is heuristic: it checks readable Korean density, broken-encoding signs, empty translation blocks, and English leakage.",
            "- Table HTML reconstruction is intentionally conservative. Complex image-like PDF tables remain as source images rather than being converted into unreliable tables.",
            "- Enrichment review means a week is below the `w1-w7` baseline on at least one of formula, explanation, or one-line-summary density. It is not a translation failure.",
            "",
            "## Source reports",
            "",
            "- `translation_completeness_w2_w22_report.md`",
            "- `translation_quality_w2_w22_report.md`",
            "- `w2_w22_enrichment_quality_report.md`",
            "- `w2_w22_visible_visuals_report.md`",
            "- `w2_w22_image_table_quality_report.md`",
            "- `w2_w22_inline_visuals_report.md`",
            "",
        ]
    )

    REPORT_PATH.write_text("\n".join(lines), encoding="utf-8")
    print(REPORT_PATH)


if __name__ == "__main__":
    main()
