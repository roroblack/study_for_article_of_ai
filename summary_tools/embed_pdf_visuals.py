#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Embed visible PDF figure/table crops into weekly translation HTML files."""

from __future__ import annotations

import base64
import html
import re
from dataclasses import dataclass
from io import BytesIO
from pathlib import Path

import fitz
from PIL import Image


ROOT = Path(r"c:\_proj\study_for_article_of_ai")
TARGET_WEEKS = [f"w{i}" for i in range(2, 23)]
REPORT_PATH = ROOT / "w2_w22_visible_visuals_report.md"
SECTION_START = "<!-- pdf-visuals-base64:start -->"
SECTION_END = "<!-- pdf-visuals-base64:end -->"


@dataclass
class VisualItem:
    week: str
    pdf_name: str
    kind: str
    number: str
    page_index: int
    caption: str
    data_uri: str

    @property
    def key(self) -> str:
        return f"{self.kind} {self.number}"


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


def strip_nonvisible(html_text: str) -> str:
    text = re.sub(r"<script[\s\S]*?</script>", " ", html_text, flags=re.IGNORECASE)
    text = re.sub(r"<style[\s\S]*?</style>", " ", text, flags=re.IGNORECASE)
    text = re.sub(r"<[^>]+>", " ", text)
    return re.sub(r"\s+", " ", text)


def visible_counts(html_text: str) -> tuple[int, int]:
    img_count = len(re.findall(r"<img\b[^>]*\bsrc=[\"'](?:data:image/|[^\"']+)[\"']", html_text, flags=re.IGNORECASE))
    table_count = len(re.findall(r"<table\b", html_text, flags=re.IGNORECASE))
    return img_count, table_count


def existing_embedded_keys(html_text: str) -> set[str]:
    keys = set()
    for kind, number in re.findall(r'data-pdf-kind="(Figure|Table)"\s+data-pdf-number="([^"]+)"', html_text):
        keys.add(f"{kind} {number}")
    return keys


def caption_from_block(text: str, kind: str, number: str) -> str:
    flattened = re.sub(r"\s+", " ", text).strip()
    pattern = rf"({kind}\s+{re.escape(number)}\s*[:.]?\s*.*?)(?=(?:Figure|Table)\s+\d+\s*[:.]|$)"
    match = re.search(pattern, flattened, flags=re.IGNORECASE)
    caption = match.group(1).strip() if match else flattened
    return caption[:520]


def find_caption_items(doc: fitz.Document, week: str, pdf_path: Path) -> list[tuple[str, str, int, fitz.Rect | None, str]]:
    items: list[tuple[str, str, int, fitz.Rect | None, str]] = []
    seen: set[tuple[str, str, int]] = set()
    for page_index in range(len(doc)):
        page = doc[page_index]
        blocks = page.get_text("blocks")
        for block in blocks:
            rect = fitz.Rect(block[:4])
            text = str(block[4])
            # Real captions nearly always start a text block. This avoids counting casual references.
            match = re.match(r"^\s*(Figure|Table)\s+([A-Za-z]?\d+)\s*[:.]\s*", text, flags=re.IGNORECASE)
            if not match:
                continue
            kind = match.group(1).title()
            number = match.group(2)
            key = (kind, number, page_index)
            if key in seen:
                continue
            seen.add(key)
            items.append((kind, number, page_index, rect, caption_from_block(text, kind, number)))
    return items


def crop_rect(page: fitz.Page, kind: str, caption_rect: fitz.Rect | None) -> fitz.Rect:
    page_rect = page.rect
    if caption_rect is None:
        return page_rect

    margin = 24
    if kind == "Figure":
        top = max(0, caption_rect.y0 - page_rect.height * 0.46)
        bottom = min(page_rect.height, caption_rect.y1 + 30)
    else:
        top = max(0, caption_rect.y0 - 24)
        bottom = min(page_rect.height, caption_rect.y1 + page_rect.height * 0.38)

    if bottom - top < page_rect.height * 0.22:
        bottom = min(page_rect.height, top + page_rect.height * 0.36)

    return fitz.Rect(margin, top, page_rect.width - margin, bottom)


def render_data_uri(page: fitz.Page, rect: fitz.Rect) -> str:
    pix = page.get_pixmap(matrix=fitz.Matrix(1.65, 1.65), clip=rect, alpha=False)
    image = Image.open(BytesIO(pix.tobytes("png")))
    image.thumbnail((1200, 1600), Image.Resampling.LANCZOS)
    out = BytesIO()
    image.save(out, format="JPEG", quality=76, optimize=True)
    encoded = base64.b64encode(out.getvalue()).decode("ascii")
    return f"data:image/jpeg;base64,{encoded}"


def easy_explanation(item: VisualItem) -> str:
    caption = item.caption
    if item.kind == "Figure":
        lead = "이 그림은 논문에서 말하는 구조나 실험 결과를 한눈에 보이게 만든 원문 시각자료입니다."
    else:
        lead = "이 표는 논문에서 비교한 설정, 수치, 결과를 한곳에 모아 놓은 원문 표입니다."
    if caption:
        return f"{lead} 쉽게 보면, 캡션의 핵심은 '{caption}' 부분이며 본문 설명을 숫자나 도식으로 확인하는 용도입니다."
    return f"{lead} 본문에서 설명한 내용을 원문 PDF 화면 그대로 확인하는 용도입니다."


def collect_visual_items(week: str, existing_keys: set[str]) -> list[VisualItem]:
    week_dir = ROOT / week
    items: list[VisualItem] = []
    for pdf_path in sorted(week_dir.glob("*.pdf")):
        if pdf_path.name.startswith(("01_", "02_", "03_")):
            continue
        doc = fitz.open(pdf_path)
        try:
            for kind, number, page_index, rect, caption in find_caption_items(doc, week, pdf_path):
                key = f"{kind} {number}"
                if key in existing_keys:
                    continue
                page = doc[page_index]
                data_uri = render_data_uri(page, crop_rect(page, kind, rect))
                items.append(
                    VisualItem(
                        week=week,
                        pdf_name=pdf_path.name,
                        kind=kind,
                        number=number,
                        page_index=page_index,
                        caption=caption,
                        data_uri=data_uri,
                    )
                )
        finally:
            doc.close()
    return items


def render_section(items: list[VisualItem]) -> str:
    if not items:
        body = '<section class="pdf-visuals"><h2>원문 그림·표 보강</h2><p>추가로 삽입할 PDF 그림/표가 없습니다.</p></section>'
    else:
        cards = []
        for item in items:
            title = f"{item.kind} {item.number}"
            cards.append(
                "\n".join(
                    [
                        f'<article class="pdf-visual-card" data-pdf-kind="{item.kind}" data-pdf-number="{html.escape(item.number)}">',
                        f"  <h3>{html.escape(title)} <span>{html.escape(item.pdf_name)} p.{item.page_index + 1}</span></h3>",
                        f'  <img src="{item.data_uri}" alt="{html.escape(title)} 원문 PDF 캡처">',
                        f'  <p class="pdf-caption"><b>원문 캡션:</b> {html.escape(item.caption)}</p>',
                        f'  <p class="pdf-easy"><b>쉽게 보면:</b> {html.escape(easy_explanation(item))}</p>',
                        "</article>",
                    ]
                )
            )
        body = "\n".join(
            [
                '<section class="pdf-visuals" id="pdf-visuals">',
                "  <h2>원문 그림·표 보강</h2>",
                "  <p>아래 자료는 PDF 원문에서 Figure/Table 영역을 렌더링해 base64 이미지로 삽입한 것입니다. HTML만 열어도 원문 그림과 표를 바로 확인할 수 있습니다.</p>",
                *cards,
                "</section>",
            ]
        )

    style = """
<style>
.pdf-visuals{max-width:1120px;margin:48px auto;padding:28px;border-top:3px solid #0f766e;font-family:inherit}
.pdf-visuals h2{font-size:1.6rem;margin:0 0 10px;color:#0f172a}
.pdf-visuals>p{color:#475569;line-height:1.7;margin:0 0 22px}
.pdf-visual-card{margin:28px 0;padding:18px;border:1px solid #cbd5e1;border-radius:8px;background:#fff}
.pdf-visual-card h3{margin:0 0 12px;font-size:1.08rem;color:#0f172a}
.pdf-visual-card h3 span{font-size:.82rem;font-weight:500;color:#64748b;margin-left:8px}
.pdf-visual-card img{display:block;width:100%;height:auto;border:1px solid #e2e8f0;border-radius:6px;background:#f8fafc}
.pdf-caption,.pdf-easy{font-size:.94rem;line-height:1.72;color:#334155;margin:12px 0 0}
</style>
""".strip()
    return f"{SECTION_START}\n{style}\n{body}\n{SECTION_END}"


def upsert_section(html_text: str, section: str) -> str:
    pattern = re.compile(rf"{re.escape(SECTION_START)}[\s\S]*?{re.escape(SECTION_END)}")
    if pattern.search(html_text):
        return pattern.sub(section, html_text)
    if "</body>" in html_text:
        return html_text.replace("</body>", section + "\n</body>")
    return html_text + "\n" + section + "\n"


def audit_week(week: str) -> dict[str, int | str]:
    week_dir = ROOT / week
    html_path = find_translation_html(week_dir)
    html_text = read_text(html_path) if html_path else ""
    img_count, table_count = visible_counts(html_text)
    embedded_img_count = len(re.findall(r"<article class=\"pdf-visual-card\"", html_text))
    return {
        "week": week,
        "html": html_path.name if html_path else "MISSING",
        "visible_img_tags": img_count,
        "visible_table_tags": table_count,
        "embedded_pdf_visuals": embedded_img_count,
    }


def write_report(before: list[dict[str, int | str]], after: list[dict[str, int | str]], inserted: dict[str, int]) -> None:
    lines = [
        "# w2-w22 실제 표시 가능한 이미지/표 보강 리포트",
        "",
        "기준:",
        "- 실제 이미지는 `<img src=...>`가 있는 경우로 집계했습니다.",
        "- 실제 표는 HTML `<table>` 태그가 있는 경우로 집계했습니다.",
        "- PDF 원문 Figure/Table 캡션을 찾아 해당 영역을 JPEG로 렌더링한 뒤 base64 `data:image/jpeg`로 `01_한글번역.html`에 삽입했습니다.",
        "",
        "| Week | 작업 전 img | 작업 전 table | 삽입한 PDF visual | 작업 후 img | 작업 후 table |",
        "| --- | ---: | ---: | ---: | ---: | ---: |",
    ]
    after_by_week = {row["week"]: row for row in after}
    for row in before:
        week = str(row["week"])
        aft = after_by_week[week]
        lines.append(
            f"| {week} | {row['visible_img_tags']} | {row['visible_table_tags']} | "
            f"{inserted.get(week, 0)} | {aft['visible_img_tags']} | {aft['visible_table_tags']} |"
        )
    lines.extend(
        [
            "",
            "## 해석",
            "",
            "- `삽입한 PDF visual`은 Figure와 Table을 모두 포함합니다.",
            "- 기존 HTML 표가 이미 있더라도 PDF 원문 표가 직접 보이지 않는 경우가 있어, 원문 캡처를 별도 보강 섹션에 추가했습니다.",
            "- 각 보강 카드에는 원문 캡션과 쉬운 설명을 함께 넣었습니다.",
            "",
        ]
    )
    REPORT_PATH.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    before = [audit_week(week) for week in TARGET_WEEKS]
    inserted: dict[str, int] = {}

    for week in TARGET_WEEKS:
        week_dir = ROOT / week
        html_path = find_translation_html(week_dir)
        if not html_path:
            inserted[week] = 0
            continue
        html_text = read_text(html_path)
        keys = existing_embedded_keys(html_text)
        items = collect_visual_items(week, keys)
        inserted[week] = len(items)
        if items:
            section = render_section(items)
            html_path.write_text(upsert_section(html_text, section), encoding="utf-8")

    after = [audit_week(week) for week in TARGET_WEEKS]
    write_report(before, after, inserted)
    print(REPORT_PATH)


if __name__ == "__main__":
    main()
