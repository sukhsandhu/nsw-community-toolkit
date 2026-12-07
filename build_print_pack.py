"""Create an A4 community print pack from a JSON list of sheets."""

import argparse
import io
import json
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Paragraph


W, H = A4
M = 43
INK = colors.HexColor("#172e36")
TEAL = colors.HexColor("#155e65")
GREY = colors.HexColor("#44585d")


def paragraph(canvas, text, x, y, width, size, leading, color=INK, bold=False):
    style = ParagraphStyle("text", fontName="Helvetica-Bold" if bold else "Helvetica",
                           fontSize=size, leading=leading, textColor=color)
    para = Paragraph(escape(text), style)
    _, height = para.wrap(width, H)
    para.drawOn(canvas, x, y - height)
    return y - height


def draw(canvas, sheet, count, number):
    canvas.setFillColor(TEAL)
    canvas.rect(M, H - 44, 30, 4, stroke=0, fill=1)
    canvas.setFont("Helvetica-Bold", 11)
    canvas.drawString(M + 40, H - 47, "NSW COMMUNITY TOOLKIT")
    width = W - 2 * M
    minimum = sheet.get("minimum_text_size", 0)
    def print_text(text, top, size, leading, color=INK, bold=False):
        return paragraph(canvas, text, M, top, width, max(size, minimum),
                         max(leading, minimum * 1.28), color, bold)

    y = paragraph(canvas, sheet["title"], M, H - 67, width, 29, 34, bold=True) - 9
    y = print_text(sheet["intro"], y, 13, 18, GREY) - 15
    for section in sheet["sections"]:
        canvas.setStrokeColor(colors.HexColor("#b1c2c3"))
        canvas.line(M, y, W - M, y)
        y = print_text(section["heading"], y - 9, 17, 21, TEAL, True) - 5
        if "text" in section:
            y = print_text(section["text"], y, 12.5, 17) - 8
        for label, url in section.get("links", []):
            top = y
            display = label if section.get("use_link_labels") else url.removeprefix("https://").rstrip("/")
            y = print_text(display, y, 11.5, 15, TEAL)
            canvas.linkURL(url, (M, y - 1, W - M, top + 1), relative=0, thickness=0)
            y -= 10
        for label in section.get("lines", []):
            y = print_text(label, y, 11.5, 15, GREY) - max(18, minimum * 1.5)
            canvas.setStrokeColor(colors.HexColor("#82989b"))
            canvas.setLineWidth(0.65)
            canvas.line(M, y, W - M, y)
            y -= 8
        y -= 5
    if y < 66:
        raise ValueError(f"Too much content for one A4 sheet: {sheet['title']}")
    paragraph(canvas, sheet["footer"], M, 56, width - 52, 9.5, 13, GREY)
    canvas.setFont("Helvetica", 10)
    canvas.setFillColor(GREY)
    canvas.drawRightString(W - M, 44, f"{number} / {count}")
    canvas.showPage()


def build(sheets, output):
    if not isinstance(sheets, list) or not sheets:
        raise ValueError("Provide a nonempty list of sheets")
    buffer = io.BytesIO()
    canvas = Canvas(buffer, pagesize=A4, invariant=1)
    pack_title = sheets[0].get("pack_title")
    canvas.setTitle(pack_title or "NSW Community Toolkit | Community print pack")
    if pack_title:
        canvas.setCreator("Sukh Sandhu | NSW Community Toolkit")
    canvas.setAuthor("Sukh Sandhu")
    for number, sheet in enumerate(sheets, start=1):
        draw(canvas, sheet, len(sheets), number)
    canvas.save()
    output.write_bytes(buffer.getvalue())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sheets", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    try:
        build(json.loads(args.sheets.read_text(encoding="utf-8")), args.output)
    except (ValueError, KeyError, OSError) as error:
        parser.exit(2, f"Cannot build print pack: {error}\n")
