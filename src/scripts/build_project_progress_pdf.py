"""Build the English progress draft from its Markdown source, without simulations.

Run with Python, NumPy, Matplotlib, Pillow and ReportLab available.
Input: docs/PROJECT_PROGRESS_DRAFT.md plus its saved figure assets.
Output: docs/PROJECT_PROGRESS_DRAFT.pdf. Equations use Matplotlib mathtext.
The small parser supports headings, paragraphs, tables, images and $$ equations.
It is only a document renderer; it does not change scientific data or code.
"""

from pathlib import Path
import hashlib
import html
import os
import re
import tempfile

os.environ.setdefault("MPLCONFIGDIR", str(Path(tempfile.gettempdir()) / "capstone_report_mpl"))
import matplotlib
matplotlib.use("Agg")
from matplotlib import mathtext
from matplotlib.font_manager import FontProperties
from PIL import Image as PillowImage
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, PageBreak, Image, Table, TableStyle,
    KeepTogether,
)


ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "docs/PROJECT_PROGRESS_DRAFT.md"
OUTPUT = SOURCE.with_suffix(".pdf")
WIDTH = A4[0] - 96
INK = colors.HexColor("#152B3C")
ACCENT = colors.HexColor("#23797B")
MUTED = colors.HexColor("#53616D")


def register_fonts():
    """Use Matplotlib's bundled DejaVu faces for portable embedded fonts."""
    fonts = Path(matplotlib.get_data_path()) / "fonts/ttf"
    for name, filename in (("Body", "DejaVuSans.ttf"),
                           ("BodyBold", "DejaVuSans-Bold.ttf"),
                           ("BodyItalic", "DejaVuSans-Oblique.ttf"),
                           ("Mono", "DejaVuSansMono.ttf")):
        pdfmetrics.registerFont(TTFont(name, str(fonts / filename)))
    pdfmetrics.registerFontFamily("Body", normal="Body", bold="BodyBold",
                                 italic="BodyItalic", boldItalic="BodyBold")


def inline(text):
    """Translate the limited inline Markdown used by this draft to PDF markup."""
    text = html.escape(text)
    text = re.sub(r"`([^`]+)`", r'<font name="Mono" size="8.5">\1</font>', text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"\[([^\]]+)\]\((https?://[^)]+)\)",
                  r'<link href="\2" color="#23797B"><u>\1</u></link>', text)
    return text


def equation_image(expression, folder, number):
    """Render one display equation sharply, preserving its aspect ratio."""
    path = folder / f"equation_{number:02d}.png"
    expression = re.sub(r"\\mathbf\s+([A-Za-z])", r"\\mathbf{\1}", expression)
    expression = expression.replace(r"\tfrac", r"\frac")
    expression = re.sub(r"\\frac([0-9])([0-9])", r"\\frac{\1}{\2}", expression)
    mathtext.math_to_image("$" + expression + "$", str(path),
                          prop=FontProperties(size=14), dpi=320,
                          format="png", color="#152B3C")
    with PillowImage.open(path) as picture:
        pixels_w, pixels_h = picture.size
    width, height = pixels_w * 72 / 320, pixels_h * 72 / 320
    scale = min(1.0, WIDTH / width)
    return Image(str(path), width=width * scale, height=height * scale, hAlign="CENTER")


def markdown_table(lines, styles):
    rows = [[cell.strip() for cell in line.strip().strip("|").split("|")] for line in lines]
    rows = [row for row in rows if not all(re.fullmatch(r"[:\- ]+", cell) for cell in row)]
    count = len(rows[0])
    if count == 2:
        widths = [WIDTH * .30, WIDTH * .70]
    elif count == 3:
        widths = [WIDTH * .42, WIDTH * .29, WIDTH * .29]
    elif count == 5:
        if rows[0][0] == "N per axis":
            widths = [WIDTH * .10, WIDTH * .14, WIDTH * .25, WIDTH * .25, WIDTH * .26]
        else:
            widths = [WIDTH * .29] + [WIDTH * .1775] * 4
    else:
        widths = [WIDTH / count] * count
    content = []
    for index, row in enumerate(rows):
        style = styles["table_header"] if index == 0 else styles["table"]
        content.append([Paragraph(inline(cell), style) for cell in row])
    table = Table(content, colWidths=widths, repeatRows=1, hAlign="LEFT")
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), INK),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.HexColor("#F0F5F6"), colors.white]),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 7),
        ("RIGHTPADDING", (0, 0), (-1, -1), 7),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("LINEBELOW", (0, -1), (-1, -1), .5, colors.HexColor("#BACBD1")),
    ]))
    return table


def page_frame(canvas, document):
    canvas.saveState()
    canvas.setStrokeColor(colors.HexColor("#C9D6DD"))
    canvas.setLineWidth(.5)
    canvas.line(48, A4[1] - 36, A4[0] - 48, A4[1] - 36)
    canvas.setFont("Body", 7.8)
    canvas.setFillColor(MUTED)
    canvas.drawString(48, A4[1] - 28, "FDTD AND BOUNDARY INTEGRALS")
    canvas.drawRightString(A4[0] - 48, A4[1] - 28, "WORKING DRAFT | 26 NOV 2026")
    canvas.line(48, 37, A4[0] - 48, 37)
    canvas.drawString(48, 24, "X. Zhou and G. Wang | Project progress")
    canvas.drawRightString(A4[0] - 48, 24, str(document.page))
    canvas.restoreState()


def build_pdf():
    register_fonts()
    matplotlib.rcParams["mathtext.fontset"] = "stix"
    styles = {
        "body": ParagraphStyle("body", fontName="Body", fontSize=9.7, leading=13.6,
                               textColor=INK, spaceAfter=7),
        "title": ParagraphStyle("title", fontName="BodyBold", fontSize=25, leading=30,
                                textColor=INK, spaceAfter=13, keepWithNext=True),
        "section": ParagraphStyle("section", fontName="BodyBold", fontSize=17, leading=22,
                                  textColor=INK, spaceAfter=11, keepWithNext=True),
        "sub": ParagraphStyle("sub", fontName="BodyBold", fontSize=11.3, leading=15,
                              textColor=ACCENT, spaceBefore=7, spaceAfter=6, keepWithNext=True),
        "caption": ParagraphStyle("caption", fontName="Body", fontSize=8.2, leading=11,
                                  textColor=MUTED, spaceBefore=5, spaceAfter=9),
        "table": ParagraphStyle("table", fontName="Body", fontSize=8.2, leading=11,
                                textColor=INK),
        "table_header": ParagraphStyle("table_header", fontName="BodyBold", fontSize=8.0,
                                       leading=10.7, textColor=colors.white),
    }
    document = SimpleDocTemplate(str(OUTPUT), pagesize=A4, leftMargin=48, rightMargin=48,
                                 topMargin=52, bottomMargin=50,
                                 title="Beyond Computational Boundaries: Project Progress Draft",
                                 author="Xiaodi Zhou and Guanlin Wang",
                                 subject="Yee FDTD, retarded surface integrals and analytic verification")
    lines = SOURCE.read_text().splitlines()
    story = []
    i, equation_number = 0, 0
    with tempfile.TemporaryDirectory(prefix="capstone_report_equations_") as temporary:
        folder = Path(temporary)
        while i < len(lines):
            line = lines[i].strip()
            if not line:
                i += 1
                continue
            if line == "<!-- pagebreak -->":
                story.append(PageBreak())
                i += 1
            elif line == "$$":
                expression = []
                i += 1
                while i < len(lines) and lines[i].strip() != "$$":
                    expression.append(lines[i].strip())
                    i += 1
                equation_number += 1
                story.append(KeepTogether([Spacer(1, 4),
                    equation_image(" ".join(expression), folder, equation_number), Spacer(1, 9)]))
                i += 1
            elif line.startswith("#"):
                level = len(line) - len(line.lstrip("#"))
                style = styles[{1: "title", 2: "section"}.get(level, "sub")]
                story.append(Paragraph(inline(line[level:].strip()), style))
                i += 1
            elif line.startswith("|"):
                table_lines = []
                while i < len(lines) and lines[i].strip().startswith("|"):
                    table_lines.append(lines[i])
                    i += 1
                story.extend([markdown_table(table_lines, styles), Spacer(1, 9)])
            elif line.startswith("!["):
                match = re.fullmatch(r"!\[(.*)\]\((.*)\)", line)
                caption, relative_path = match.groups()
                path = SOURCE.parent / relative_path
                with PillowImage.open(path) as picture:
                    w, h = picture.size
                height_limit = 290 if "fdtd_dipole_error" in path.name else 235
                scale = min(WIDTH / w, height_limit / h)
                story.append(KeepTogether([
                    Image(str(path), width=w*scale, height=h*scale, hAlign="CENTER"),
                    Paragraph(inline(caption), styles["caption"])]))
                i += 1
            else:
                paragraph = [line]
                i += 1
                is_list = bool(re.match(r"^(?:- |\d+\. )", line))
                while i < len(lines) and lines[i].strip():
                    following = lines[i].strip()
                    if following.startswith(("#", "|", "![", "$$", "<!--")):
                        break
                    if re.match(r"^(?:- |\d+\. )", following):
                        break
                    paragraph.append(following)
                    i += 1
                value = " ".join(paragraph)
                if value.startswith("- "):
                    value = "&#8226; " + inline(value[2:])
                else:
                    value = inline(value)
                story.append(Paragraph(value, styles["body"]))
        document.build(story, onFirstPage=page_frame, onLaterPages=page_frame)
    print(OUTPUT)
    print(f"Rendered {equation_number} equations from {SOURCE.name}")
    print("SHA-256:", hashlib.sha256(OUTPUT.read_bytes()).hexdigest())


if __name__ == "__main__":
    build_pdf()
