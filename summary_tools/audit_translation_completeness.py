#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Audit whether translation files fully cover their source PDFs."""

from __future__ import annotations

import html
import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path


ROOT = Path(r"c:\_proj\study_for_article_of_ai")
DEFAULT_TARGETS = [f"w{i}" for i in range(8, 23)]
DEFAULT_REPORT_PATH = ROOT / "translation_completeness_w8_w22_report.md"


@dataclass
class AuditRow:
    week: str
    pdf_count: int
    extracted_count: int
    tr_count: int
    original_count: int
    source_kind: str
    has_mathjax: bool
    missing_ids: int
    extra_ids: int
    originals_chars: int
    extracted_chars: int
    unique_token_coverage: float
    all_token_coverage: float
    has_references_in_extracted: bool
    has_references_in_originals: bool
    verdict: str
    note: str


def read_text(path: Path) -> str:
    for encoding in ("utf-8-sig", "utf-8", "cp949", "latin1"):
        try:
            return path.read_text(encoding=encoding)
        except UnicodeDecodeError:
            continue
    return path.read_text(encoding="utf-8", errors="ignore")


def extract_json_originals(html_text: str) -> dict[str, str] | None:
    match = re.search(
        r"<script[^>]*id=[\"']originals-data[\"'][^>]*>([\s\S]*?)</script>",
        html_text,
        re.IGNORECASE,
    )
    if not match:
        return None
    return json.loads(html.unescape(match.group(1).strip()))


def extract_data_orig_map(html_text: str) -> dict[str, str]:
    pairs = re.findall(
        r'<div[^>]*class=[\"\'][^\"\']*orig-hidden[^\"\']*[\"\'][^>]*data-orig=[\"\']([^\"\']+)[\"\'][^>]*>([\s\S]*?)</div>',
        html_text,
        re.IGNORECASE,
    )
    cleaned = {}
    for key, value in pairs:
        text = re.sub(r"<[^>]+>", " ", value)
        cleaned[key] = html.unescape(re.sub(r"\s+", " ", text)).strip()
    return cleaned


def tokenise(text: str) -> list[str]:
    return re.findall(r"[A-Za-z][A-Za-z0-9_\-]{3,}", text.lower())


def has_keyword(text: str, pattern: str) -> bool:
    return bool(re.search(pattern, text, re.IGNORECASE))


def audit_week(week_dir: Path) -> AuditRow:
    html_files = sorted(week_dir.glob("01_*.html"))
    extracted_files = sorted(week_dir.glob("*.extracted.txt"))
    if not extracted_files:
        extracted_files = sorted(week_dir.glob("extracted*.txt"))
    pdf_files = sorted(week_dir.glob("*.pdf"))

    if not html_files:
        return AuditRow(
            week=week_dir.name,
            pdf_count=len(pdf_files),
            extracted_count=len(extracted_files),
            tr_count=0,
            original_count=0,
            source_kind="missing",
            has_mathjax=False,
            missing_ids=0,
            extra_ids=0,
            originals_chars=0,
            extracted_chars=0,
            unique_token_coverage=0.0,
            all_token_coverage=0.0,
            has_references_in_extracted=False,
            has_references_in_originals=False,
            verdict="FAIL",
            note="01_*.html missing",
        )

    html_text = read_text(html_files[0])
    extracted_text = "\n".join(read_text(path) for path in extracted_files)
    tr_ids = re.findall(r'data-tr=["\']([^"\']+)["\']', html_text)
    tr_id_set = set(tr_ids)
    has_mathjax = "MathJax" in html_text

    originals_data = None
    source_kind = "none"

    try:
        originals_data = extract_json_originals(html_text)
        if originals_data is not None:
            source_kind = "json"
    except json.JSONDecodeError:
        originals_data = None

    if originals_data is None:
        data_orig_map = extract_data_orig_map(html_text)
        if data_orig_map:
            originals_data = data_orig_map
            source_kind = "data-orig"

    if originals_data is None:
        return AuditRow(
            week=week_dir.name,
            pdf_count=len(pdf_files),
            extracted_count=len(extracted_files),
            tr_count=len(tr_ids),
            original_count=0,
            source_kind="missing",
            has_mathjax=has_mathjax,
            missing_ids=len(tr_id_set),
            extra_ids=0,
            originals_chars=0,
            extracted_chars=len(extracted_text),
            unique_token_coverage=0.0,
            all_token_coverage=0.0,
            has_references_in_extracted=has_keyword(extracted_text, r"\breferences\b|\bbibliography\b"),
            has_references_in_originals=False,
            verdict="FAIL",
            note="no original text mapping found",
        )

    original_keys = set(originals_data.keys())
    missing_ids = len(tr_id_set - original_keys)
    extra_ids = len(original_keys - tr_id_set)
    originals_text = "\n".join(str(value) for value in originals_data.values())
    extracted_tokens = tokenise(extracted_text)
    original_tokens = tokenise(originals_text)
    extracted_token_set = set(extracted_tokens)
    original_token_set = set(original_tokens)

    unique_token_coverage = (
        len(extracted_token_set & original_token_set) / len(extracted_token_set) * 100
        if extracted_token_set
        else 0.0
    )
    all_token_coverage = (
        sum(1 for token in extracted_tokens if token in original_token_set) / len(extracted_tokens) * 100
        if extracted_tokens
        else 0.0
    )

    has_references_in_extracted = has_keyword(extracted_text, r"\breferences\b|\bbibliography\b")
    has_references_in_originals = has_keyword(originals_text, r"\breferences\b|\bbibliography\b")

    verdict = "PASS"
    notes: list[str] = []

    if missing_ids or extra_ids:
        verdict = "FAIL"
        notes.append(f"id mismatch missing={missing_ids} extra={extra_ids}")
    if has_references_in_extracted and not has_references_in_originals:
        verdict = "FAIL"
        notes.append("references missing from mapped originals")
    if all_token_coverage < 95.0:
        verdict = "FAIL"
        notes.append(f"token coverage low ({all_token_coverage:.1f}%)")
    if not has_mathjax:
        notes.append("MathJax missing")

    return AuditRow(
        week=week_dir.name,
        pdf_count=len(pdf_files),
        extracted_count=len(extracted_files),
        tr_count=len(tr_ids),
        original_count=len(originals_data),
        source_kind=source_kind,
        has_mathjax=has_mathjax,
        missing_ids=missing_ids,
        extra_ids=extra_ids,
        originals_chars=len(originals_text),
        extracted_chars=len(extracted_text),
        unique_token_coverage=unique_token_coverage,
        all_token_coverage=all_token_coverage,
        has_references_in_extracted=has_references_in_extracted,
        has_references_in_originals=has_references_in_originals,
        verdict=verdict,
        note="; ".join(notes) if notes else "meets audit thresholds",
    )


def render_report(rows: list[AuditRow], title: str) -> str:
    fail_rows = [row for row in rows if row.verdict == "FAIL"]
    lines = [
        f"# {title}",
        "",
        "검수 기준:",
        "- `01_*.html`에 원문 매핑이 존재해야 함 (`originals-data` 또는 `data-orig`)",
        "- `data-tr`와 원문 매핑 키가 1:1로 대응해야 함",
        "- 원문 매핑을 이어붙인 영어 텍스트가 `*.extracted.txt`의 본문을 거의 전부 덮어야 함",
        "- PDF 추출 텍스트에 `References`가 있으면 원문 매핑에도 포함되어야 함",
        "",
        f"총 {len(rows)}개 폴더 중 실패 {len(fail_rows)}개",
        "",
        "| Week | Verdict | Source | PDFs | tr ids | Origin ids | Coverage(all) | Coverage(unique) | References | Note |",
        "| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | --- | --- |",
    ]

    for row in rows:
        references = f"src={'Y' if row.has_references_in_extracted else 'N'} / map={'Y' if row.has_references_in_originals else 'N'}"
        lines.append(
            f"| {row.week} | {row.verdict} | {row.source_kind} | {row.pdf_count} | "
            f"{row.tr_count} | {row.original_count} | {row.all_token_coverage:.1f}% | "
            f"{row.unique_token_coverage:.1f}% | {references} | {row.note} |"
        )

    missing_mapping = [row.week for row in rows if row.source_kind == "missing"]
    id_mismatch = [row.week for row in rows if "id mismatch" in row.note]
    missing_references = [row.week for row in rows if row.has_references_in_extracted and not row.has_references_in_originals]
    low_coverage = [row.week for row in rows if row.all_token_coverage < 95.0]
    missing_mathjax = [row.week for row in rows if not row.has_mathjax]

    lines.extend(
        [
            "",
            "## 판정 요약",
            "",
            "이번 재검수에서는 원문 매핑 탐지 방식을 넓혀 다시 계산했습니다. 이전 점검에서 `원문 매핑 없음`으로 잡혔던 몇몇 파일은 실제로는 JSON 또는 `data-orig` 형태의 원문 데이터를 가지고 있었습니다.",
            "",
            "주요 실패 유형:",
            f"- 원문 매핑 자체가 없는 폴더: {', '.join(missing_mapping) if missing_mapping else '없음'}",
            f"- `data-tr`와 원문 키 수가 맞지 않는 폴더: {', '.join(id_mismatch) if id_mismatch else '없음'}",
            f"- `References` 누락이 확인된 폴더: {', '.join(missing_references) if missing_references else '없음'}",
            f"- 토큰 커버리지 95% 미만 폴더: {', '.join(low_coverage) if low_coverage else '없음'}",
            f"- MathJax 누락 폴더: {', '.join(missing_mathjax) if missing_mathjax else '없음'}",
            "",
            "검수 일시: 2026-05-31",
            f"검수 스크립트: `{ROOT / 'summary_tools' / 'audit_translation_completeness.py'}`",
        ]
    )
    if fail_rows:
        lines.insert(
            lines.index("주요 실패 유형:") - 1,
            "재검수 후 결론: 일부 파일은 원문 매핑이 존재하지만, PDF 전체 본문을 빠짐없이 복원하는 수준에는 도달하지 못했습니다.",
        )
    else:
        lines.insert(
            lines.index("주요 실패 유형:") - 1,
            "재검수 후 결론: 대상 폴더들은 원문 매핑 기준으로 PDF 추출 본문을 사실상 전부 복원하고 있습니다.",
        )
    return "\n".join(lines) + "\n"


def parse_args() -> tuple[list[str], Path, str]:
    if len(sys.argv) == 1:
        return DEFAULT_TARGETS, DEFAULT_REPORT_PATH, "w8-w22 한글 번역 완전성 검수 리포트"

    targets = sys.argv[1].split(",")
    report_path = Path(sys.argv[2]) if len(sys.argv) >= 3 else DEFAULT_REPORT_PATH
    title = sys.argv[3] if len(sys.argv) >= 4 else f"{targets[0]}-{targets[-1]} 한글 번역 완전성 검수 리포트"
    return targets, report_path, title


def main() -> None:
    targets, report_path, title = parse_args()
    rows = [audit_week(ROOT / week) for week in targets]
    report = render_report(rows, title)
    report_path.write_text(report, encoding="utf-8")
    print(report, end="")


if __name__ == "__main__":
    main()
