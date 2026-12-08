#!/usr/bin/env python3
"""Render SUBMISSION_REPORT.md to a PDF. Optional. Not required to run the platform.

Depends on fpdf2, which is not in requirements.txt. The committed PDF is the
deliverable. Re-run this only when the markdown changes.
"""

from __future__ import annotations

import sys
from pathlib import Path

from fpdf import FPDF
from fpdf.enums import Align, WrapMode
from fpdf.fonts import FontFace

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "SUBMISSION_REPORT.md"
DEST = ROOT / "docs" / "Multi-Environment-IaC-Platform-Report.pdf"
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"


class Report(FPDF):
    def footer(self) -> None:
        self.set_y(-12)
        self.set_font("Body", size=8)
        self.set_text_color(80, 80, 80)
        self.cell(0, 8, f"Local verification only. No AWS deployment.  {self.page_no()}", align="C")


def add_fonts(pdf: Report) -> None:
    pdf.add_font("Body", "", FONT)
    pdf.add_font("Body", "B", FONT_BOLD)
    pdf.add_font("Mono", "", FONT_MONO)


def soften(text: str) -> str:
    """Let long paths wrap at slashes inside a narrow table cell."""
    if len(text) < 24 or " " in text:
        return text
    return text.replace("/", "/\n")


def paragraph(pdf: Report, text: str, size: float = 10.5, height: float = 5.4) -> None:
    pdf.set_font("Body", size=size)
    pdf.set_text_color(20, 20, 20)
    pdf.multi_cell(0, height, text, align="L")
    pdf.ln(1.2)


def render_table(pdf: Report, rows: list[list[str]]) -> None:
    pdf.set_font("Body", size=8.5)
    pdf.set_text_color(20, 20, 20)
    with pdf.table(
        width=pdf.w - pdf.l_margin - pdf.r_margin,
        first_row_as_headings=True,
        text_align=Align.L,
        wrapmode=WrapMode.WORD,
        line_height=4.4,
        padding=1.2,
        headings_style=FontFace(family="Body", emphasis="B", size_pt=8.5),
        col_widths=tuple(1 for _ in rows[0]),
    ) as table:
        for row in rows:
            captured = table.row()
            for cell in row:
                captured.cell(soften(cell))
    pdf.ln(2)


def main() -> int:
    lines = SOURCE.read_text(encoding="utf-8").splitlines()
    pdf = Report(format="A4")
    add_fonts(pdf)
    pdf.set_auto_page_break(auto=True, margin=16)
    pdf.set_margins(16, 16, 16)
    pdf.add_page()
    in_code = False
    code_buf: list[str] = []
    table: list[list[str]] = []

    def flush_table() -> None:
        nonlocal table
        if table:
            render_table(pdf, table)
            table = []

    for raw in lines:
        line = raw.rstrip()
        if line.startswith("```"):
            flush_table()
            if in_code:
                pdf.set_font("Mono", size=8)
                pdf.set_fill_color(244, 244, 242)
                for code_line in code_buf:
                    pdf.multi_cell(0, 4.4, code_line, fill=True, align="L")
                pdf.ln(2)
                code_buf = []
                in_code = False
            else:
                in_code = True
            continue
        if in_code:
            code_buf.append(line)
            continue
        if line.startswith("|"):
            cells = [cell.strip() for cell in line.strip("|").split("|")]
            if cells and all(set(cell) <= set("-: ") and cell for cell in cells):
                continue
            table.append(cells)
            continue
        flush_table()
        if not line:
            pdf.ln(1)
            continue
        if line.startswith("# "):
            pdf.set_text_color(20, 20, 20)
            pdf.set_font("Body", "B", 16)
            pdf.multi_cell(0, 7.4, line[2:], align="L")
            pdf.ln(1)
            continue
        if line.startswith("## "):
            pdf.ln(2)
            pdf.set_text_color(20, 20, 20)
            pdf.set_font("Body", "B", 13)
            pdf.multi_cell(0, 6.4, line[3:], align="L")
            pdf.ln(0.6)
            continue
        if line.startswith("### "):
            pdf.set_font("Body", "B", 11.5)
            pdf.multi_cell(0, 6, line[4:], align="L")
            continue
        if line.startswith("- "):
            paragraph(pdf, "•  " + line[2:])
            continue
        paragraph(pdf, line)
    flush_table()
    DEST.parent.mkdir(exist_ok=True)
    pdf.output(str(DEST))
    print(f"wrote {DEST} ({DEST.stat().st_size} bytes, {pdf.page} pages)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
