#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Inline PDF visuals and reconstruct table-like visuals as HTML tables."""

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
REPORT_PATH = ROOT / "w2_w22_inline_visuals_report.md"
QUALITY_REPORT_PATH = ROOT / "w2_w22_image_table_quality_report.md"

OLD_START = "<!-- pdf-visuals-base64:start -->"
OLD_END = "<!-- pdf-visuals-base64:end -->"
STYLE_START = "<!-- pdf-inline-visuals-style -->"
STYLE_END = "<!-- /pdf-inline-visuals-style -->"
SCRIPT_START = "<!-- pdf-inline-visuals-script -->"
SCRIPT_END = "<!-- /pdf-inline-visuals-script -->"


@dataclass
class VisualItem:
    kind: str
    number: str
    pdf_name: str
    page_index: int
    caption: str
    data_uri: str
    table_rows: list[list[str]]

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


def translation_html(week_dir: Path) -> Path | None:
    files = sorted(week_dir.glob("01_*.html"))
    return files[0] if files else None


def remove_generated(html_text: str) -> str:
    patterns = [
        rf"{re.escape(OLD_START)}[\s\S]*?{re.escape(OLD_END)}",
        rf"{re.escape(STYLE_START)}[\s\S]*?{re.escape(STYLE_END)}",
        rf"{re.escape(SCRIPT_START)}[\s\S]*?{re.escape(SCRIPT_END)}",
        r"\n*<figure class=\"pdf-inline-visual\"[\s\S]*?</figure>\n*",
        r"\n*<section class=\"pdf-inline-visuals-missing\"[\s\S]*?</section>\n*",
    ]
    for pattern in patterns:
        html_text = re.sub(pattern, "\n", html_text)
    return html_text


def caption_from_block(text: str, kind: str, number: str) -> str:
    flattened = re.sub(r"\s+", " ", text).strip()
    pattern = rf"({kind}\s+{re.escape(number)}\s*[:.]?\s*.*?)(?=(?:Figure|Table)\s+\d+\s*[:.]|$)"
    match = re.search(pattern, flattened, flags=re.IGNORECASE)
    return (match.group(1).strip() if match else flattened)[:520]


def find_caption_items(doc: fitz.Document) -> list[tuple[str, str, int, fitz.Rect, str]]:
    items: list[tuple[str, str, int, fitz.Rect, str]] = []
    seen: set[tuple[str, str, int]] = set()
    for page_index in range(len(doc)):
        page = doc[page_index]
        for block in page.get_text("blocks"):
            text = str(block[4])
            match = re.match(r"^\s*(Figure|Table)\s+([A-Za-z]?\d+)\s*[:.]\s*", text, flags=re.IGNORECASE)
            if not match:
                continue
            kind = match.group(1).title()
            number = match.group(2)
            key = (kind, number, page_index)
            if key in seen:
                continue
            seen.add(key)
            items.append((kind, number, page_index, fitz.Rect(block[:4]), caption_from_block(text, kind, number)))
    return items


def crop_rect(page: fitz.Page, kind: str, caption_rect: fitz.Rect) -> fitz.Rect:
    page_rect = page.rect
    margin = 24
    if kind == "Figure":
        top = max(0, caption_rect.y0 - page_rect.height * 0.48)
        bottom = min(page_rect.height, caption_rect.y1 + 32)
    else:
        top = max(0, caption_rect.y0 - 28)
        bottom = min(page_rect.height, caption_rect.y1 + page_rect.height * 0.42)
    if bottom - top < page_rect.height * 0.22:
        bottom = min(page_rect.height, top + page_rect.height * 0.36)
    return fitz.Rect(margin, top, page_rect.width - margin, bottom)


def render_data_uri(page: fitz.Page, rect: fitz.Rect) -> str:
    pix = page.get_pixmap(matrix=fitz.Matrix(1.75, 1.75), clip=rect, alpha=False)
    image = Image.open(BytesIO(pix.tobytes("png")))
    image.thumbnail((1280, 1700), Image.Resampling.LANCZOS)
    out = BytesIO()
    image.save(out, format="JPEG", quality=78, optimize=True)
    return "data:image/jpeg;base64," + base64.b64encode(out.getvalue()).decode("ascii")


def clean_cell(value: object) -> str:
    text = "" if value is None else str(value)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def extract_nearest_table(page: fitz.Page, caption_rect: fitz.Rect, clip: fitz.Rect) -> list[list[str]]:
    try:
        found = page.find_tables()
    except Exception:
        return []

    candidates: list[tuple[float, list[list[str]]]] = []
    for table in getattr(found, "tables", []):
        bbox = fitz.Rect(table.bbox)
        if not bbox.intersects(clip):
            continue
        try:
            rows = [[clean_cell(cell) for cell in row] for row in table.extract()]
        except Exception:
            continue
        rows = [row for row in rows if any(row)]
        if not rows:
            continue
        distance = abs(bbox.y0 - caption_rect.y1) + abs(bbox.x0 - caption_rect.x0) * 0.05
        candidates.append((distance, rows))

    if not candidates:
        return []

    # Combine nearby fragments when PyMuPDF splits one PDF table into header/body pieces.
    candidates.sort(key=lambda row: row[0])
    combined: list[list[str]] = []
    for _, rows in candidates[:4]:
        if not combined:
            combined.extend(rows)
            continue
        width = max(len(row) for row in combined)
        if max(len(row) for row in rows) == width or len(rows) == 1:
            combined.extend(rows)
    return combined[:80]


def collect_visuals(week_dir: Path) -> list[VisualItem]:
    items: list[VisualItem] = []
    seen_keys: set[tuple[str, str, str, int]] = set()
    for pdf_path in sorted(week_dir.glob("*.pdf")):
        if pdf_path.name.startswith(("01_", "02_", "03_")):
            continue
        doc = fitz.open(pdf_path)
        try:
            for kind, number, page_index, rect, caption in find_caption_items(doc):
                key = (pdf_path.name, kind, number, page_index)
                if key in seen_keys:
                    continue
                seen_keys.add(key)
                page = doc[page_index]
                clip = crop_rect(page, kind, rect)
                table_rows = extract_nearest_table(page, rect, clip) if kind == "Table" else []
                items.append(
                    VisualItem(
                        kind=kind,
                        number=number,
                        pdf_name=pdf_path.name,
                        page_index=page_index,
                        caption=caption,
                        data_uri=render_data_uri(page, clip),
                        table_rows=table_rows,
                    )
                )
        finally:
            doc.close()
    return items


def style_block() -> str:
    return f"""{STYLE_START}
<style>
.pdf-inline-visual{{margin:18px 0 28px;padding:16px;border:1px solid #cbd5e1;border-radius:8px;background:#fff;break-inside:avoid}}
.pdf-inline-visual figcaption{{font-weight:800;color:#0f172a;margin:0 0 10px;font-size:1rem}}
.pdf-inline-visual figcaption span{{display:block;margin-top:4px;font-weight:500;font-size:.82rem;color:#64748b}}
.pdf-inline-visual img{{display:block;width:100%;max-width:100%;height:auto;border:1px solid #e2e8f0;border-radius:6px;background:#f8fafc}}
.pdf-inline-visual .pdf-caption,.pdf-inline-visual .pdf-easy{{font-size:.94rem;line-height:1.7;color:#334155;margin:10px 0 0}}
.pdf-inline-visual details.pdf-caption{{border-top:1px solid #e2e8f0;padding-top:10px}}
.pdf-inline-visual details.pdf-caption summary{{cursor:pointer;color:#0f766e;font-weight:800}}
.pdf-raw-image{{margin-top:12px}}
.pdf-raw-image[hidden]{{display:none}}
.pdf-image-toggle{{margin-top:12px;border:1px solid #0f766e;background:#0f766e;color:#fff;border-radius:6px;padding:8px 12px;font-weight:800;cursor:pointer}}
.pdf-table-wrap{{overflow-x:auto;margin:12px 0;border:1px solid #cbd5e1;border-radius:8px}}
.pdf-rebuilt-table{{width:100%;border-collapse:collapse;font-size:.88rem;background:#fff}}
.pdf-rebuilt-table th,.pdf-rebuilt-table td{{border:1px solid #e2e8f0;padding:8px 10px;vertical-align:top;text-align:left}}
.pdf-rebuilt-table th{{background:#0f766e;color:#fff;font-weight:800}}
.orig-hidden.show{{max-height:220px;overflow:auto;font-size:.78rem;line-height:1.45;white-space:pre-wrap}}
.orig-hidden.show::before{{content:"접힌 원문 텍스트";display:block;font-weight:800;color:#0f766e;margin-bottom:6px}}
</style>
{STYLE_END}"""


def script_block() -> str:
    return f"""{SCRIPT_START}
<script>
(function(){{
  document.querySelectorAll('.pdf-image-toggle').forEach(function(btn){{
    btn.addEventListener('click', function(){{
      var target = document.getElementById(btn.getAttribute('data-target'));
      if (!target) return;
      var hidden = target.hasAttribute('hidden');
      if (hidden) {{
        target.removeAttribute('hidden');
        btn.textContent = '원문 이미지 숨기기';
      }} else {{
        target.setAttribute('hidden', '');
        btn.textContent = '원문 이미지 보기';
      }}
    }});
  }});
}})();
</script>
{SCRIPT_END}"""


def easy_explanation(item: VisualItem) -> str:
    if item.kind == "Figure":
        lead = "이 그림은 본문에서 설명한 구조, 흐름, 실험 결과를 원문 모양 그대로 확인하게 해 줍니다."
    else:
        lead = "이 표는 본문에서 말한 비교 결과와 수치를 HTML 표로 먼저 읽고, 필요하면 원문 캡처로 대조하게 해 줍니다."
    caption = item.caption[:180] if item.caption else f"{item.kind} {item.number}"
    return f"{lead} 핵심 캡션은 '{caption}'입니다."


def render_table(rows: list[list[str]]) -> str:
    if not rows:
        return ""
    width = max(len(row) for row in rows)
    normalized = [row + [""] * (width - len(row)) for row in rows]
    head = normalized[0]
    body = normalized[1:] or []
    lines = ['<div class="pdf-table-wrap"><table class="pdf-rebuilt-table">', "<thead><tr>"]
    lines.extend(f"<th>{html.escape(cell)}</th>" for cell in head)
    lines.append("</tr></thead><tbody>")
    for row in body:
        lines.append("<tr>" + "".join(f"<td>{html.escape(cell)}</td>" for cell in row) + "</tr>")
    lines.append("</tbody></table></div>")
    return "\n".join(lines)


def visual_html(item: VisualItem) -> str:
    title = f"{item.kind} {item.number}"
    image_id = re.sub(r"[^A-Za-z0-9_-]+", "-", f"pdf-img-{item.pdf_name}-{item.kind}-{item.number}-{item.page_index}")
    table_html = render_table(item.table_rows)
    image_hidden = item.kind == "Table" and bool(table_html)

    lines = [
        f'<figure class="pdf-inline-visual" data-pdf-kind="{item.kind}" data-pdf-number="{html.escape(item.number)}" data-has-table="{str(bool(table_html)).lower()}">',
        f"  <figcaption>{html.escape(title)} 원문 보기<span>{html.escape(item.pdf_name)} p.{item.page_index + 1}</span></figcaption>",
    ]
    if table_html:
        lines.append(table_html)
        lines.append(f'  <button type="button" class="pdf-image-toggle" data-target="{image_id}">원문 이미지 보기</button>')
    lines.append(f'  <div id="{image_id}" class="pdf-raw-image"' + (" hidden" if image_hidden else "") + ">")
    lines.append(f'    <img src="{item.data_uri}" alt="{html.escape(title)} 원문 PDF 캡처">')
    lines.append("  </div>")
    lines.append(
        f'  <details class="pdf-caption"><summary>원문 캡션 보기</summary><p>{html.escape(item.caption)}</p></details>'
    )
    lines.append(f'  <p class="pdf-easy"><b>쉽게 보면:</b> {html.escape(easy_explanation(item))}</p>')
    lines.append("</figure>")
    return "\n".join(lines)


def main_content_limit(html_text: str) -> int:
    candidates = [
        html_text.find('<script type="application/json" id="originals-data"'),
        html_text.find("<footer"),
        html_text.find("</body>"),
    ]
    positives = [pos for pos in candidates if pos >= 0]
    return min(positives) if positives else len(html_text)


def find_insertion_pos(html_text: str, item: VisualItem) -> int | None:
    limit = main_content_limit(html_text)
    body = html_text[:limit]
    labels = (
        [rf"\bFigure\s*{re.escape(item.number)}\b", rf"\b그림\s*{re.escape(item.number)}\b"]
        if item.kind == "Figure"
        else [rf"\bTable\s*{re.escape(item.number)}\b", rf"\b표\s*{re.escape(item.number)}\b"]
    )
    matches = []
    for pattern in labels:
        matches.extend(re.finditer(pattern, body, flags=re.IGNORECASE))
    if not matches:
        return None
    match = min(matches, key=lambda m: m.start())
    start = match.start()

    if item.kind == "Table":
        table_start = body.find("<table", start)
        if 0 <= table_start <= start + 2200:
            table_end = body.find("</table>", table_start)
            if table_end >= 0:
                return table_end + len("</table>")

    for tag in ("div", "section", "article", "details", "p", "h2", "h3", "h4"):
        close = body.find(f"</{tag}>", start)
        if close >= 0 and close <= start + 4200:
            return close + len(f"</{tag}>")
    gt = body.find(">", start)
    return gt + 1 if gt >= 0 else None


def insert_assets(html_text: str) -> str:
    if STYLE_START not in html_text:
        head_end = html_text.find("</head>")
        if head_end >= 0:
            html_text = html_text[:head_end] + style_block() + "\n" + html_text[head_end:]
        else:
            html_text = style_block() + "\n" + html_text
    if SCRIPT_START not in html_text:
        body_end = html_text.find("</body>")
        if body_end >= 0:
            html_text = html_text[:body_end] + script_block() + "\n" + html_text[body_end:]
        else:
            html_text += "\n" + script_block()
    return html_text


def append_missing_section(html_text: str, missing: list[VisualItem]) -> str:
    if not missing:
        return html_text
    section = [
        '<section class="pdf-inline-visuals-missing">',
        "<h2>원문 그림·표 추가 보기</h2>",
        "<p>본문에서 정확한 삽입 위치를 자동으로 찾지 못한 원문 자료입니다.</p>",
    ]
    section.extend(visual_html(item) for item in missing)
    section.append("</section>")
    insertion = "\n".join(section)
    body_end = html_text.find("</body>")
    if body_end >= 0:
        return html_text[:body_end] + insertion + "\n" + html_text[body_end:]
    return html_text + "\n" + insertion


def process_week(week: str) -> dict[str, int | str]:
    week_dir = ROOT / week
    html_path = translation_html(week_dir)
    if not html_path:
        return {"week": week, "visuals": 0, "inline": 0, "fallback": 0, "imgs": 0, "tables": 0, "rebuilt_tables": 0}

    html_text = remove_generated(read_text(html_path))
    visuals = collect_visuals(week_dir)
    inserts: list[tuple[int, VisualItem]] = []
    missing: list[VisualItem] = []
    used_positions: set[int] = set()

    for item in visuals:
        pos = find_insertion_pos(html_text, item)
        if pos is None or pos in used_positions:
            missing.append(item)
            continue
        used_positions.add(pos)
        inserts.append((pos, item))

    for pos, item in sorted(inserts, key=lambda row: row[0], reverse=True):
        html_text = html_text[:pos] + "\n" + visual_html(item) + "\n" + html_text[pos:]

    html_text = append_missing_section(html_text, missing)
    html_text = insert_assets(html_text)
    html_path.write_text(html_text, encoding="utf-8")

    table_items = [item for item in visuals if item.kind == "Table"]
    rebuilt_tables = [item for item in table_items if item.table_rows]
    return {
        "week": week,
        "visuals": len(visuals),
        "inline": len(inserts),
        "fallback": len(missing),
        "imgs": html_text.count('src="data:image/jpeg;base64,'),
        "tables": len(table_items),
        "rebuilt_tables": len(rebuilt_tables),
    }


def pct(numerator: int, denominator: int) -> str:
    if denominator <= 0:
        return "N/A"
    return f"{min(numerator, denominator) / denominator * 100:.1f}%"


def write_reports(rows: list[dict[str, int | str]]) -> None:
    inline_lines = [
        "# w2-w22 본문 위치 이미지/표 재배치 리포트",
        "",
        "수정 내용:",
        "- PDF Figure/Table 캡처 이미지를 실제 `<img src=\"data:image/jpeg;base64,...\">` 태그로 삽입했습니다.",
        "- 가능한 경우 본문 속 `Figure/그림/Table/표` 언급 바로 뒤에 배치했습니다.",
        "- Table 시각자료는 가능한 경우 HTML 표로 재구성하고, 원문 캡처는 `원문 이미지 보기` 버튼으로 접었습니다.",
        "- 원문 캡션과 알아보기 어려운 OCR 텍스트는 기본 접힘 상태로 두었습니다.",
        "",
        "| Week | PDF visual | 본문 삽입 | 하단 보충 | base64 img | PDF Table | HTML 표 재구성 |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    quality_lines = [
        "# w2-w22 이미지·표 완성도 리포트",
        "",
        "| Week | 이미지 표시율 | 표 HTML화율 | 원문 이미지 버튼 적용률 | 하단 보충 비율 |",
        "| --- | ---: | ---: | ---: | ---: |",
    ]
    for row in rows:
        visuals = int(row["visuals"])
        imgs = int(row["imgs"])
        tables = int(row["tables"])
        rebuilt = int(row["rebuilt_tables"])
        fallback = int(row["fallback"])
        inline_lines.append(
            f"| {row['week']} | {visuals} | {row['inline']} | {fallback} | {imgs} | {tables} | {rebuilt} |"
        )
        quality_lines.append(
            f"| {row['week']} | {pct(imgs, visuals)} | {pct(rebuilt, tables)} | {pct(rebuilt, tables)} | {pct(fallback, visuals)} |"
        )

    total_visuals = sum(int(row["visuals"]) for row in rows)
    total_imgs = sum(int(row["imgs"]) for row in rows)
    total_tables = sum(int(row["tables"]) for row in rows)
    total_rebuilt = sum(int(row["rebuilt_tables"]) for row in rows)
    total_fallback = sum(int(row["fallback"]) for row in rows)

    quality_lines.extend(
        [
            "",
            "## 총합",
            "",
            f"- 이미지 표시율: {pct(total_imgs, total_visuals)} ({total_imgs}/{total_visuals})",
            f"- 표 HTML화율: {pct(total_rebuilt, total_tables)} ({total_rebuilt}/{total_tables})",
            f"- 원문 이미지 버튼 적용률: {pct(total_rebuilt, total_tables)} ({total_rebuilt}/{total_tables})",
            f"- 하단 보충 비율: {pct(total_fallback, total_visuals)} ({total_fallback}/{total_visuals})",
            "",
            "## 기준",
            "",
            "- 이미지 표시율은 PDF Figure/Table 캡처가 실제 `<img>` 태그로 들어갔는지 봅니다.",
            "- 표 HTML화율은 PDF Table 캡처 중 HTML `<table class=\"pdf-rebuilt-table\">`로 재구성된 비율입니다.",
            "- 원문 이미지 버튼 적용률은 HTML 표로 재구성된 표가 `원문 이미지 보기` 버튼을 갖는 비율입니다.",
            "- 하단 보충 비율은 본문 위치를 자동으로 못 찾아 하단 보충 영역에 들어간 자료 비율입니다.",
            "",
        ]
    )

    REPORT_PATH.write_text("\n".join(inline_lines) + "\n", encoding="utf-8")
    QUALITY_REPORT_PATH.write_text("\n".join(quality_lines) + "\n", encoding="utf-8")


def main() -> None:
    rows = [process_week(week) for week in TARGET_WEEKS]
    write_reports(rows)
    print(REPORT_PATH)
    print(QUALITY_REPORT_PATH)


if __name__ == "__main__":
    main()
