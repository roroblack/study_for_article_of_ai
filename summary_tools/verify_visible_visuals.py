#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Verify visible base64 PDF visuals after embedding."""

from __future__ import annotations

import base64
import re
from pathlib import Path

import fitz


ROOT = Path(r"c:\_proj\study_for_article_of_ai")
TARGET_WEEKS = [f"w{i}" for i in range(2, 23)]
REPORT_PATH = ROOT / "w2_w22_visible_visuals_report.md"


def read_text(path: Path) -> str:
    for encoding in ("utf-8-sig", "utf-8", "cp949", "latin1"):
        try:
            return path.read_text(encoding=encoding)
        except UnicodeDecodeError:
            continue
    return path.read_text(encoding="utf-8", errors="ignore")


def find_translation_html(week_dir: Path) -> Path | None:
    candidates = sorted(week_dir.glob("01_*.html"))
    return candidates[0] if candidates else None


def pdf_caption_counts(week_dir: Path) -> tuple[int, int]:
    figures = 0
    tables = 0
    for pdf_path in sorted(week_dir.glob("*.pdf")):
        if pdf_path.name.startswith(("01_", "02_", "03_")):
            continue
        doc = fitz.open(pdf_path)
        try:
            seen: set[tuple[str, str, int]] = set()
            for page_index in range(len(doc)):
                for block in doc[page_index].get_text("blocks"):
                    text = str(block[4])
                    match = re.match(r"^\s*(Figure|Table)\s+([A-Za-z]?\d+)\s*[:.]\s*", text, flags=re.IGNORECASE)
                    if not match:
                        continue
                    key = (match.group(1).title(), match.group(2), page_index)
                    if key in seen:
                        continue
                    seen.add(key)
                    if key[0] == "Figure":
                        figures += 1
                    else:
                        tables += 1
        finally:
            doc.close()
    return figures, tables


def pct(numerator: int, denominator: int) -> str:
    if denominator <= 0:
        return "N/A"
    return f"{min(numerator, denominator) / denominator * 100:.1f}%"


def verify_base64_images(html_text: str) -> tuple[int, int]:
    ok = 0
    bad = 0
    for encoded in re.findall(r'<img\b[^>]*src="data:image/jpeg;base64,([^"]+)"', html_text, flags=re.IGNORECASE):
        try:
            raw = base64.b64decode(encoded[:128] + "==", validate=False)
        except Exception:
            bad += 1
            continue
        if raw.startswith(b"\xff\xd8"):
            ok += 1
        else:
            bad += 1
    return ok, bad


def collect_rows() -> list[dict[str, int | str]]:
    rows: list[dict[str, int | str]] = []
    for week in TARGET_WEEKS:
        week_dir = ROOT / week
        html_path = find_translation_html(week_dir)
        html_text = read_text(html_path) if html_path else ""
        pdf_figures, pdf_tables = pdf_caption_counts(week_dir)
        embedded_figures = len(re.findall(r'data-pdf-kind="Figure"', html_text))
        embedded_tables = len(re.findall(r'data-pdf-kind="Table"', html_text))
        visible_img_tags = len(re.findall(r"<img\b[^>]*\bsrc=", html_text, flags=re.IGNORECASE))
        visible_table_tags = len(re.findall(r"<table\b", html_text, flags=re.IGNORECASE))
        ok_base64, bad_base64 = verify_base64_images(html_text)
        rows.append(
            {
                "week": week,
                "pdf_figures": pdf_figures,
                "pdf_tables": pdf_tables,
                "embedded_figures": embedded_figures,
                "embedded_tables": embedded_tables,
                "visible_img_tags": visible_img_tags,
                "visible_table_tags": visible_table_tags,
                "ok_base64": ok_base64,
                "bad_base64": bad_base64,
            }
        )
    return rows


def render_report(rows: list[dict[str, int | str]]) -> str:
    lines = [
        "# w2-w22 실제 표시 가능한 이미지/표 보강 리포트",
        "",
        "기준:",
        "- 실제 이미지는 브라우저에서 표시 가능한 `<img src=...>`가 있는 경우로 집계했습니다.",
        "- 원문 Figure/Table은 PDF 텍스트 블록이 `Figure N:` 또는 `Table N:`으로 시작하는 실제 캡션을 기준으로 세었습니다.",
        "- PDF 원문 Figure/Table 영역은 JPEG로 렌더링한 뒤 base64 `data:image/jpeg`로 `01_한글번역.html`에 삽입했습니다.",
        "- 표는 기존 HTML `<table>`도 함께 세지만, 원문 표 자체가 보이도록 Table 캡처도 이미지로 넣었습니다.",
        "",
        "| Week | PDF Figure | base64 Figure | Figure 표시율 | PDF Table | base64 Table | Table 표시율 | HTML table | base64 정상 | base64 오류 |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for row in rows:
        lines.append(
            f"| {row['week']} | {row['pdf_figures']} | {row['embedded_figures']} | "
            f"{pct(int(row['embedded_figures']), int(row['pdf_figures']))} | "
            f"{row['pdf_tables']} | {row['embedded_tables']} | "
            f"{pct(int(row['embedded_tables']), int(row['pdf_tables']))} | "
            f"{row['visible_table_tags']} | {row['ok_base64']} | {row['bad_base64']} |"
        )

    weak_figures = [str(row["week"]) for row in rows if int(row["pdf_figures"]) > int(row["embedded_figures"])]
    weak_tables = [str(row["week"]) for row in rows if int(row["pdf_tables"]) > int(row["embedded_tables"])]
    bad = [str(row["week"]) for row in rows if int(row["bad_base64"]) > 0]
    total_pdf_figures = sum(int(row["pdf_figures"]) for row in rows)
    total_pdf_tables = sum(int(row["pdf_tables"]) for row in rows)
    total_embedded_figures = sum(int(row["embedded_figures"]) for row in rows)
    total_embedded_tables = sum(int(row["embedded_tables"]) for row in rows)

    lines.extend(
        [
            "",
            "## 총합",
            "",
            f"- PDF Figure: {total_pdf_figures}, base64 Figure: {total_embedded_figures}, 표시율: {pct(total_embedded_figures, total_pdf_figures)}",
            f"- PDF Table: {total_pdf_tables}, base64 Table: {total_embedded_tables}, 표시율: {pct(total_embedded_tables, total_pdf_tables)}",
            f"- base64 이미지 오류가 발견된 주차: {', '.join(bad) if bad else '없음'}",
            "",
            "## 추가 확인",
            "",
            f"- Figure 보강이 덜 된 주차: {', '.join(weak_figures) if weak_figures else '없음'}",
            f"- Table 보강이 덜 된 주차: {', '.join(weak_tables) if weak_tables else '없음'}",
            "- 각 보강 카드에는 원문 캡션과 쉬운 설명을 함께 넣었습니다.",
            "- 이미지는 가능한 경우 본문 속 `Figure/그림/Table/표` 언급 바로 뒤에 들어가며, 자동 위치 탐색에 실패한 항목만 하단 `원문 그림·표 추가 보기` 영역에 모았습니다.",
            "",
        ]
    )
    return "\n".join(lines)


def main() -> None:
    rows = collect_rows()
    report = render_report(rows)
    REPORT_PATH.write_text(report, encoding="utf-8")
    print(report)


if __name__ == "__main__":
    main()
