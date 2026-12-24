from pathlib import Path
import re
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Preformatted,
    Table, TableStyle, PageBreak
)

BASE = Path(__file__).parent
SOURCE = BASE / "relatorio-tecnico.md"
OUTPUT = BASE / "relatorio-tecnico.pdf"

styles = getSampleStyleSheet()

styles.add(ParagraphStyle(
    name="ReportTitle", parent=styles["Title"],
    fontName="Helvetica-Bold", fontSize=21,
    leading=27, textColor=colors.HexColor("#17365D"),
    alignment=TA_CENTER, spaceAfter=20
))

styles.add(ParagraphStyle(
    name="Section", parent=styles["Heading1"],
    fontSize=15, leading=19, textColor=colors.HexColor("#17365D"),
    spaceBefore=16, spaceAfter=9, keepWithNext=True
))

styles.add(ParagraphStyle(
    name="Subsection", parent=styles["Heading2"],
    fontSize=12, leading=15, textColor=colors.HexColor("#286090"),
    spaceBefore=10, spaceAfter=6, keepWithNext=True
))

styles.add(ParagraphStyle(
    name="BodyCustom", parent=styles["BodyText"],
    fontSize=9.5, leading=14, alignment=TA_LEFT,
    spaceAfter=7
))

styles.add(ParagraphStyle(
    name="CodeCustom", fontName="Courier",
    fontSize=7.5, leading=10,
    backColor=colors.HexColor("#F1F3F5"),
    borderColor=colors.HexColor("#D5DADF"),
    borderWidth=0.5, borderPadding=7,
    spaceBefore=5, spaceAfter=9
))

styles.add(ParagraphStyle(
    name="SmallCustom", parent=styles["BodyText"],
    fontSize=8, leading=10
))


def inline(text):
    text = escape(text.strip())
    text = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', text)
    text = re.sub(r'`(.+?)`', r'<font name="Courier">\1</font>', text)
    text = re.sub(
        r'\[(.+?)\]\((https?://[^)]+)\)',
        r'<link href="\2" color="#1769AA">\1</link>', text
    )
    return text


def footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(colors.grey)
    canvas.drawString(2 * cm, 1.2 * cm, "IoT Cloud AI | Relatório Técnico")
    canvas.drawRightString(19 * cm, 1.2 * cm, f"Página {doc.page}")
    canvas.restoreState()


lines = SOURCE.read_text(encoding="utf-8").splitlines()
story = []
i = 0
first_title = True

while i < len(lines):
    line = lines[i].strip()

    if not line:
        i += 1
        continue

    if line.startswith("```"):
        i += 1
        code = []
        while i < len(lines) and not lines[i].strip().startswith("```"):
            code.append(lines[i].rstrip())
            i += 1
        story.append(Preformatted("\n".join(code), styles["CodeCustom"]))
        i += 1
        continue

    if line.startswith("|"):
        rows = []
        while i < len(lines) and lines[i].strip().startswith("|"):
            cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
            if not all(re.fullmatch(r"[-: ]+", c or " ") for c in cells):
                rows.append(cells)
            i += 1

        if rows:
            width = 16.5 * cm / max(len(r) for r in rows)
            data = []
            for row in rows:
                row += [""] * (max(len(r) for r in rows) - len(row))
                data.append([Paragraph(inline(c), styles["SmallCustom"]) for c in row])

            table = Table(data, colWidths=[width] * len(data[0]), repeatRows=1)
            table.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#17365D")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#F5F7FA")),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#CBD2D9")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 6),
                ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ]))
            story.extend([table, Spacer(1, 8)])
        continue

    if line == "---":
        story.append(Spacer(1, 8))
        i += 1
        continue

    if line.startswith("# "):
        title = inline(line[2:])
        if first_title:
            story.append(Paragraph(title, styles["ReportTitle"]))
            first_title = False
        else:
            story.append(Paragraph(title, styles["Section"]))
        i += 1
        continue

    if line.startswith("## "):
        story.append(Paragraph(inline(line[3:]), styles["Section"]))
        i += 1
        continue

    if line.startswith("### "):
        story.append(Paragraph(inline(line[4:]), styles["Subsection"]))
        i += 1
        continue

    if line.startswith("- "):
        story.append(Paragraph("• " + inline(line[2:]), styles["BodyCustom"]))
        i += 1
        continue

    if re.match(r"^\d+\.\s", line):
        story.append(Paragraph(inline(line), styles["BodyCustom"]))
        i += 1
        continue

    story.append(Paragraph(inline(line), styles["BodyCustom"]))
    i += 1

doc = SimpleDocTemplate(
    str(OUTPUT), pagesize=A4,
    rightMargin=2 * cm, leftMargin=2 * cm,
    topMargin=2 * cm, bottomMargin=2 * cm,
    title="Relatório Técnico - IoT Cloud AI",
    author="Gabriel Marques Santos"
)

doc.build(story, onFirstPage=footer, onLaterPages=footer)

print(f"PDF criado com sucesso: {OUTPUT}")
print(f"Tamanho: {OUTPUT.stat().st_size:,} bytes")
