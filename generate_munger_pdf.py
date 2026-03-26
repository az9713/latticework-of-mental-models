"""
Generate a comprehensive, beautifully formatted PDF on
Charlie Munger's Latticework of Mental Models using ReportLab.

REQUIREMENTS
------------
    pip install reportlab

TWO OUTPUT MODES
----------------
Part I  — The Reference Guide (12 sections, ~50 pages)
    Fully self-contained. No external files needed. Always generated.

Part II — Munger In His Own Words: The Article (8 sections, ~30 pages)
    Requires final_section_1.md … final_section_8.md in the same
    directory as this script (or draft_section_*.md as fallback).
    If the files are absent, Part II pages show a placeholder notice
    and Part I is still generated cleanly.

USAGE
-----
    python generate_munger_pdf.py

Output: munger_latticework_mental_models.pdf  (written next to this script)
"""

from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, PageBreak,
    Table, TableStyle, HRFlowable, KeepTogether
)
from reportlab.platypus.tableofcontents import TableOfContents
from reportlab.platypus import BaseDocTemplate, Frame, PageTemplate
from reportlab.lib.colors import HexColor
from reportlab.platypus import Flowable
import os
import re

# ──────────────────────────────────────────────────────────────────────────────
# PATHS — resolved relative to this script's location so the script works
# correctly regardless of which directory the user runs it from.
# ──────────────────────────────────────────────────────────────────────────────
_HERE = os.path.dirname(os.path.abspath(__file__))
OUTPUT_PATH = os.path.join(_HERE, "munger_latticework_mental_models.pdf")

# ──────────────────────────────────────────────────────────────────────────────
# COLOR PALETTE
# ──────────────────────────────────────────────────────────────────────────────
NAVY        = HexColor("#0D1B2A")
NAVY_MID    = HexColor("#1B3A5C")
BLUE_LIGHT  = HexColor("#2E6DA4")
GOLD        = HexColor("#C9A84C")
GOLD_LIGHT  = HexColor("#F0D080")
GRAY_DARK   = HexColor("#2C2C2C")
GRAY_MID    = HexColor("#555555")
GRAY_LIGHT  = HexColor("#F4F4F4")
GRAY_QUOTE  = HexColor("#EAF0F6")
WHITE       = colors.white
RED_ACCENT  = HexColor("#8B1A1A")
ALT_ROW     = HexColor("#EEF4FB")
TABLE_HDR   = HexColor("#1B3A5C")

# ──────────────────────────────────────────────────────────────────────────────
# DOCUMENT & PAGE SETUP
# ──────────────────────────────────────────────────────────────────────────────

FOOTER_TEXT = "Sources: Poor Charlie's Almanack  |  Munger USC Speech (1994)  |  Farnam Street  |  Mohnish Pabrai SXSW Talk"

def on_page(canvas, doc):
    """Draw footer and page number on every page except page 1 (cover)."""
    canvas.saveState()
    page_num = doc.page

    # Footer bar
    canvas.setFillColor(NAVY)
    canvas.rect(0, 0.4 * inch, letter[0], 0.35 * inch, fill=1, stroke=0)

    # Footer text
    canvas.setFillColor(GOLD_LIGHT)
    canvas.setFont("Helvetica", 7)
    canvas.drawString(inch, 0.55 * inch, FOOTER_TEXT)

    # Page number
    if page_num > 2:  # skip cover and TOC
        canvas.setFillColor(WHITE)
        canvas.setFont("Helvetica-Bold", 8)
        canvas.drawRightString(letter[0] - inch, 0.55 * inch, f"Page {page_num - 2}")

    canvas.restoreState()


def on_page_first(canvas, doc):
    """Cover page — no footer bar, just a full navy background."""
    canvas.saveState()
    # Full page background
    canvas.setFillColor(NAVY)
    canvas.rect(0, 0, letter[0], letter[1], fill=1, stroke=0)
    # Gold accent line
    canvas.setFillColor(GOLD)
    canvas.rect(0.75 * inch, 3.8 * inch, letter[0] - 1.5 * inch, 0.05 * inch, fill=1, stroke=0)
    canvas.rect(0.75 * inch, 3.2 * inch, letter[0] - 1.5 * inch, 0.05 * inch, fill=1, stroke=0)
    canvas.restoreState()


# ──────────────────────────────────────────────────────────────────────────────
# STYLES
# ──────────────────────────────────────────────────────────────────────────────

def build_styles():
    base = getSampleStyleSheet()

    styles = {}

    styles["cover_title"] = ParagraphStyle(
        "cover_title",
        fontName="Helvetica-Bold",
        fontSize=28,
        leading=36,
        textColor=WHITE,
        alignment=TA_CENTER,
        spaceAfter=18,
    )
    styles["cover_subtitle"] = ParagraphStyle(
        "cover_subtitle",
        fontName="Helvetica-Oblique",
        fontSize=13,
        leading=18,
        textColor=GOLD_LIGHT,
        alignment=TA_CENTER,
        spaceAfter=10,
    )
    styles["cover_date"] = ParagraphStyle(
        "cover_date",
        fontName="Helvetica",
        fontSize=11,
        leading=16,
        textColor=GOLD,
        alignment=TA_CENTER,
        spaceAfter=6,
    )
    styles["toc_title"] = ParagraphStyle(
        "toc_title",
        fontName="Helvetica-Bold",
        fontSize=20,
        leading=26,
        textColor=NAVY,
        alignment=TA_LEFT,
        spaceAfter=20,
        spaceBefore=10,
    )
    styles["toc_h1"] = ParagraphStyle(
        "toc_h1",
        fontName="Helvetica-Bold",
        fontSize=11,
        leading=16,
        textColor=NAVY_MID,
        leftIndent=0,
        spaceAfter=4,
    )
    styles["toc_h2"] = ParagraphStyle(
        "toc_h2",
        fontName="Helvetica",
        fontSize=10,
        leading=14,
        textColor=GRAY_MID,
        leftIndent=18,
        spaceAfter=2,
    )
    styles["h1"] = ParagraphStyle(
        "h1",
        fontName="Helvetica-Bold",
        fontSize=17,
        leading=22,
        textColor=NAVY,
        spaceBefore=22,
        spaceAfter=8,
        borderPad=0,
    )
    styles["h2"] = ParagraphStyle(
        "h2",
        fontName="Helvetica-Bold",
        fontSize=13,
        leading=18,
        textColor=NAVY_MID,
        spaceBefore=14,
        spaceAfter=6,
    )
    styles["h3"] = ParagraphStyle(
        "h3",
        fontName="Helvetica-Bold",
        fontSize=11,
        leading=16,
        textColor=BLUE_LIGHT,
        spaceBefore=10,
        spaceAfter=4,
    )
    styles["body"] = ParagraphStyle(
        "body",
        fontName="Helvetica",
        fontSize=10.5,
        leading=16,
        textColor=GRAY_DARK,
        alignment=TA_JUSTIFY,
        spaceAfter=8,
    )
    styles["body_sm"] = ParagraphStyle(
        "body_sm",
        fontName="Helvetica",
        fontSize=9.5,
        leading=14,
        textColor=GRAY_DARK,
        alignment=TA_JUSTIFY,
        spaceAfter=6,
    )
    styles["body_compact"] = ParagraphStyle(
        "body_compact",
        fontName="Helvetica",
        fontSize=9,
        leading=13,
        textColor=GRAY_DARK,
        alignment=TA_JUSTIFY,
        spaceAfter=4,
    )
    styles["quote"] = ParagraphStyle(
        "quote",
        fontName="Helvetica-Oblique",
        fontSize=10.5,
        leading=16,
        textColor=NAVY_MID,
        leftIndent=12,
        rightIndent=12,
        spaceAfter=6,
    )
    styles["example"] = ParagraphStyle(
        "example",
        fontName="Helvetica",
        fontSize=10,
        leading=15,
        textColor=GRAY_DARK,
        leftIndent=10,
        spaceAfter=5,
    )
    styles["example_label"] = ParagraphStyle(
        "example_label",
        fontName="Helvetica-Bold",
        fontSize=10,
        leading=15,
        textColor=BLUE_LIGHT,
        leftIndent=10,
        spaceAfter=2,
    )
    styles["bias_name"] = ParagraphStyle(
        "bias_name",
        fontName="Helvetica-Bold",
        fontSize=10.5,
        leading=15,
        textColor=NAVY,
        spaceBefore=8,
        spaceAfter=2,
    )
    styles["bullet"] = ParagraphStyle(
        "bullet",
        fontName="Helvetica",
        fontSize=10.5,
        leading=16,
        textColor=GRAY_DARK,
        leftIndent=18,
        bulletIndent=6,
        spaceAfter=4,
    )
    styles["bullet_sm"] = ParagraphStyle(
        "bullet_sm",
        fontName="Helvetica",
        fontSize=9.5,
        leading=14,
        textColor=GRAY_DARK,
        leftIndent=18,
        bulletIndent=6,
        spaceAfter=3,
    )
    styles["takeaway_title"] = ParagraphStyle(
        "takeaway_title",
        fontName="Helvetica-Bold",
        fontSize=11,
        leading=16,
        textColor=NAVY,
        spaceAfter=6,
    )
    styles["takeaway_item"] = ParagraphStyle(
        "takeaway_item",
        fontName="Helvetica",
        fontSize=10,
        leading=14,
        textColor=GRAY_DARK,
        leftIndent=12,
        spaceAfter=3,
    )
    styles["table_hdr"] = ParagraphStyle(
        "table_hdr",
        fontName="Helvetica-Bold",
        fontSize=9,
        leading=12,
        textColor=WHITE,
        alignment=TA_CENTER,
    )
    styles["table_cell"] = ParagraphStyle(
        "table_cell",
        fontName="Helvetica",
        fontSize=9,
        leading=12,
        textColor=GRAY_DARK,
        alignment=TA_LEFT,
    )
    styles["table_cell_bold"] = ParagraphStyle(
        "table_cell_bold",
        fontName="Helvetica-Bold",
        fontSize=9,
        leading=12,
        textColor=NAVY_MID,
        alignment=TA_LEFT,
    )

    return styles


# ──────────────────────────────────────────────────────────────────────────────
# HELPER BUILDERS
# ──────────────────────────────────────────────────────────────────────────────

def S(styles, name, text):
    """Return a Paragraph with the named style."""
    return Paragraph(text, styles[name])


def quote_box(styles, text):
    """Return a styled quote block as a Table (light blue background)."""
    para = Paragraph(f'<i>"{text}"</i>', styles["quote"])
    t = Table([[para]], colWidths=[6.5 * inch])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), GRAY_QUOTE),
        ("LEFTPADDING",  (0, 0), (-1, -1), 14),
        ("RIGHTPADDING", (0, 0), (-1, -1), 14),
        ("TOPPADDING",   (0, 0), (-1, -1), 10),
        ("BOTTOMPADDING",(0, 0), (-1, -1), 10),
        ("LINEAFTER", (0, 0), (0, -1), 3, GOLD),
        ("LINEBEFORE", (0, 0), (0, -1), 3, NAVY_MID),
        ("ROUNDEDCORNERS", [4, 4, 4, 4]),
    ]))
    return t


def example_block(styles, text):
    """Return a clearly labeled example paragraph."""
    label = Paragraph('<b><font color="#2E6DA4">EXAMPLE:</font></b>', styles["example_label"])
    body  = Paragraph(text, styles["example"])
    t = Table([[label], [body]], colWidths=[6.5 * inch])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), HexColor("#F7FAFD")),
        ("LEFTPADDING",  (0, 0), (-1, -1), 12),
        ("RIGHTPADDING", (0, 0), (-1, -1), 12),
        ("TOPPADDING",   (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING",(0, 0), (-1, -1), 6),
        ("LINEBEFORE", (0, 0), (0, -1), 3, GOLD),
    ]))
    return t


def takeaway_box(styles, items):
    """Return a Key Takeaways box."""
    rows = []
    title = Paragraph("Key Takeaways", styles["takeaway_title"])
    rows.append([title])
    for item in items:
        rows.append([Paragraph(f"&#8226;  {item}", styles["takeaway_item"])])
    t = Table(rows, colWidths=[6.5 * inch])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), HexColor("#FDF8EC")),
        ("BACKGROUND", (0, 0), (-1, 0), HexColor("#C9A84C")),
        ("FONTNAME",   (0, 0), (-1, 0), "Helvetica-Bold"),
        ("TEXTCOLOR",  (0, 0), (-1, 0), NAVY),
        ("LEFTPADDING",  (0, 0), (-1, -1), 14),
        ("RIGHTPADDING", (0, 0), (-1, -1), 14),
        ("TOPPADDING",   (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING",(0, 0), (-1, -1), 7),
        ("BOX", (0, 0), (-1, -1), 1, GOLD),
        ("LINEBELOW", (0, 0), (-1, 0), 1, NAVY),
    ]))
    return t


def hr(thickness=0.5, color=GOLD):
    return HRFlowable(width="100%", thickness=thickness, color=color, spaceAfter=8, spaceBefore=4)


def build_data_table(styles, headers, rows, col_widths=None):
    """Build a formatted data table with navy header and alternating rows."""
    if col_widths is None:
        total = 6.5 * inch
        col_widths = [total / len(headers)] * len(headers)

    header_row = [Paragraph(h, styles["table_hdr"]) for h in headers]
    data = [header_row]
    for i, row in enumerate(rows):
        cells = []
        for j, cell in enumerate(row):
            style_name = "table_cell_bold" if j == 0 else "table_cell"
            cells.append(Paragraph(str(cell), styles[style_name]))
        data.append(cells)

    t = Table(data, colWidths=col_widths, repeatRows=1)
    style_cmds = [
        ("BACKGROUND", (0, 0), (-1, 0), TABLE_HDR),
        ("TEXTCOLOR",  (0, 0), (-1, 0), WHITE),
        ("FONTNAME",   (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE",   (0, 0), (-1, 0), 9),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("LEFTPADDING", (0, 0), (-1, -1), 7),
        ("RIGHTPADDING", (0, 0), (-1, -1), 7),
        ("GRID", (0, 0), (-1, -1), 0.5, HexColor("#CCCCCC")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [WHITE, ALT_ROW]),
    ]
    t.setStyle(TableStyle(style_cmds))
    return t


# ──────────────────────────────────────────────────────────────────────────────
# COVER PAGE CONTENT
# ──────────────────────────────────────────────────────────────────────────────

def build_cover(styles):
    story = []
    story.append(Spacer(1, 1.8 * inch))
    story.append(S(styles, "cover_title",
        "The Latticework of<br/>Mental Models"))
    story.append(Spacer(1, 0.1 * inch))
    story.append(S(styles, "cover_subtitle",
        "Charlie Munger's Framework for Thinking Clearly and Living Well"))
    story.append(Spacer(1, 0.5 * inch))
    # Gold rule
    rule = Table([[""]],  colWidths=[5 * inch], rowHeights=[0.04 * inch])
    rule.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,-1), GOLD),
        ("LEFTPADDING",(0,0),(-1,-1), 0),
        ("TOPPADDING",(0,0),(-1,-1), 0),
        ("BOTTOMPADDING",(0,0),(-1,-1), 0),
    ]))
    story.append(rule)
    story.append(Spacer(1, 0.45 * inch))
    story.append(S(styles, "cover_subtitle",
        "Based on Charlie Munger, Mohnish Pabrai &amp; Multidisciplinary Research"))
    story.append(Spacer(1, 0.2 * inch))
    story.append(S(styles, "cover_date", "March 2026  |  Expanded Edition"))
    from reportlab.platypus import NextPageTemplate
    story.append(NextPageTemplate("Normal"))
    story.append(PageBreak())
    return story


# ──────────────────────────────────────────────────────────────────────────────
# TABLE OF CONTENTS (manual, simple)
# ──────────────────────────────────────────────────────────────────────────────

def build_toc(styles):
    story = []
    story.append(S(styles, "toc_title", "Table of Contents"))
    story.append(hr(1, NAVY_MID))
    story.append(Spacer(1, 0.1 * inch))

    # ── Part I header ──
    story.append(Paragraph(
        '<font color="#0D1B2A"><b>PART I — The Reference Guide</b></font>',
        ParagraphStyle("toc_part", fontName="Helvetica-Bold", fontSize=12, leading=17,
                       textColor=HexColor("#0D1B2A"), spaceBefore=6, spaceAfter=4,
                       leftIndent=0)
    ))

    part1_sections = [
        ("1.", "Introduction — Who Was Charlie Munger?", []),
        ("2.", "The Canonical Sources — Where Munger's Ideas Come From", []),
        ("3.", "What is a Latticework of Mental Models?", []),
        ("4.", "The Lollapalooza Effect — When Models Cascade", []),
        ("5.", "The Big Disciplines and Key Mental Models", [
            "A. Mathematics &amp; Probability",
            "B. Physics &amp; Engineering",
            "C. Biology &amp; Evolution",
            "D. Psychology — The 25 Tendencies + Additional Models",
            "E. Economics &amp; Business",
            "F. Systems Thinking &amp; Cybernetics",
            "G. Essential Thinking Tools",
        ]),
        ("6.", "The Multidisciplinary Decision Framework", []),
        ("7.", "The Checklist Method — Munger's Tool for Avoiding Error", []),
        ("8.", "The Mohnish Pabrai Extensions", []),
        ("9.", "Applied Case Study — The AI Industry Through the Latticework", []),
        ("10.", "The Mathematical Formalization — What Munger Never Wrote Down", []),
        ("11.", "How to Build Your Own Latticework — A Practical Guide", [
            "The Priority 100 List",
        ]),
        ("12.", "Conclusion — The Competitive Advantage of Clear Thinking", []),
    ]

    for num, title, subs in part1_sections:
        story.append(S(styles, "toc_h1", f"{num}  {title}"))
        for sub in subs:
            story.append(S(styles, "toc_h2", f"&#160;&#160;&#160;&#160;&#8226; {sub}"))

    # ── Part II header ──
    story.append(Spacer(1, 0.14 * inch))
    story.append(hr(0.5, GOLD))
    story.append(Spacer(1, 0.08 * inch))
    story.append(Paragraph(
        '<font color="#0D1B2A"><b>PART II — Munger In His Own Words: The Article</b></font>',
        ParagraphStyle("toc_part2", fontName="Helvetica-Bold", fontSize=12, leading=17,
                       textColor=HexColor("#0D1B2A"), spaceBefore=6, spaceAfter=4)
    ))
    story.append(Paragraph(
        '<i>Eight polished article sections — flowing prose, quote boxes, and vivid case studies</i>',
        ParagraphStyle("toc_part2_sub", fontName="Helvetica-Oblique", fontSize=9.5,
                       leading=13, textColor=HexColor("#555555"), spaceAfter=6)
    ))

    part2_sections = [
        ("1.", "The Man Who Read Everything", []),
        ("2.", "The Latticework — What It Is and Why It Matters", []),
        ("3.", "The Mental Disciplines — Building the Toolkit", []),
        ("4.", "The Psychology of Human Misjudgment", []),
        ("5.", "The Investing Mind — Pari-Mutuel, Fat-Pitch, Berkshire Cases", []),
        ("6.", "The Lollapalooza Effect — When Models Cascade", []),
        ("7.", "Pabrai's Extensions — A Modern Latticework", []),
        ("8.", "Building Your Own Latticework — A Practical Guide", []),
    ]

    for num, title, subs in part2_sections:
        story.append(S(styles, "toc_h1", f"{num}  {title}"))
        for sub in subs:
            story.append(S(styles, "toc_h2", f"&#160;&#160;&#160;&#160;&#8226; {sub}"))

    story.append(PageBreak())
    return story


# ──────────────────────────────────────────────────────────────────────────────
# SECTION 1
# ──────────────────────────────────────────────────────────────────────────────

def build_section1(styles):
    story = []
    story.append(S(styles, "h1", "1. Introduction — Who Was Charlie Munger?"))
    story.append(hr())

    story.append(S(styles, "body",
        "Charlie Munger (January 1, 1924 – November 28, 2023) was one of the most remarkable thinkers "
        "of the 20th and 21st centuries. Best known as the Vice Chairman of Berkshire Hathaway and Warren "
        "Buffett's long-time business partner, Munger's true legacy lies not in the billions he helped "
        "accumulate but in the intellectual framework he built and shared freely — a framework for thinking "
        "clearly in a world designed to confuse."
    ))

    story.append(S(styles, "h2", "A Polymath by Design"))
    story.append(S(styles, "body",
        "Munger trained as a lawyer at Harvard Law School — without an undergraduate degree — but he refused "
        "to stay confined within any single discipline. He devoured books on physics, mathematics, biology, "
        "economics, psychology, history, and philosophy. Where most professionals go deeper into their "
        "specialty, Munger deliberately went wide. He believed that truly important problems seldom respect "
        "disciplinary boundaries, and that the tools for solving them must be drawn from many fields."
    ))
    story.append(S(styles, "body",
        "He described himself simply as a 'learning machine.' At 99 years old, he was still reading "
        "hours every day, still curious, and still sharpening the mental models he had spent a lifetime "
        "collecting."
    ))

    story.append(S(styles, "h2", "Why Most People Think Poorly"))
    story.append(S(styles, "body",
        "Munger was blunt about a fundamental problem: most educated people are dangerously under-equipped "
        "to think about complex, real-world situations. The reason is not lack of intelligence — it is "
        "over-specialization. A lawyer trained only in legal reasoning will reach for legal solutions even "
        "when the problem is psychological. An economist will reach for economic models even when the problem "
        "is organizational. An engineer will reach for engineering tools even when the problem is human nature."
    ))
    story.append(S(styles, "body",
        "The result is what Munger called the 'man with a hammer' syndrome, which he described with "
        "characteristic wit:"
    ))
    story.append(quote_box(styles,
        "To a man with only a hammer, every problem looks like a nail."
    ))
    story.append(Spacer(1, 0.1 * inch))

    story.append(S(styles, "h2", "The Core Insight"))
    story.append(S(styles, "body",
        "Munger's solution was disarmingly simple: build a large collection of mental models from many "
        "disciplines and learn to use them together. In a famous speech at USC Business School in 1994, "
        "later compiled in <i>Poor Charlie's Almanack</i>, he laid out the thesis that would define his "
        "intellectual legacy:"
    ))
    story.append(quote_box(styles,
        "You've got to have models in your head. And you've got to array your experience — both vicarious "
        "and direct — on this latticework of models."
    ))
    story.append(Spacer(1, 0.1 * inch))
    story.append(S(styles, "body",
        "This was not an abstract philosophical position. For Munger, it was a practical competitive "
        "advantage. The investor, executive, or individual who can see a situation through multiple lenses "
        "simultaneously will almost always out-think and out-perform the specialist who sees it through only one."
    ))

    story.append(Spacer(1, 0.15 * inch))
    story.append(takeaway_box(styles, [
        "Munger built his edge by reading across physics, biology, psychology, math, and history — not just business.",
        "Over-specialization creates dangerous blind spots. The hammer-nail problem is everywhere.",
        "A large, multi-disciplinary mental toolkit is a durable competitive advantage.",
    ]))
    story.append(Spacer(1, 0.2 * inch))
    return story


# ──────────────────────────────────────────────────────────────────────────────
# SECTION 2 (NEW): THE CANONICAL SOURCES
# ──────────────────────────────────────────────────────────────────────────────

def build_section2_sources(styles):
    story = []
    story.append(S(styles, "h1", "2. The Canonical Sources — Where Munger's Ideas Come From"))
    story.append(hr())

    story.append(S(styles, "body",
        "One of the most common questions from students of Munger's work: 'Where exactly is the complete "
        "list of mental models?' The honest answer is that no such list exists. Munger described a method, "
        "not a curriculum. Understanding the primary sources — and what each actually contains — is "
        "essential before diving into the models themselves."
    ))

    story.append(S(styles, "h2", "Poor Charlie's Almanack (2005)"))
    story.append(S(styles, "body",
        "Compiled by Peter Kaufman and published in 2005, <i>Poor Charlie's Almanack</i> is the canonical "
        "primary source — a 500-page collection of Munger's speeches, talks, letters, and commentary, "
        "assembled over decades. It contains the full text of 'The Psychology of Human Misjudgment,' "
        "'Elementary Worldly Wisdom,' and eleven other major talks. It is dense, demanding, and "
        "deliberately not organized as a how-to guide. Munger wanted readers to do the synthesis themselves."
    ))
    story.append(S(styles, "bullet", "&#8226;  Contains the 25 cognitive tendencies in their most complete form."))
    story.append(S(styles, "bullet", "&#8226;  Includes extensive biographical material and Buffett's foreword."))
    story.append(S(styles, "bullet", "&#8226;  Recommended: read slowly, one speech at a time, over months."))

    story.append(S(styles, "h2", "\"A Lesson on Elementary Worldly Wisdom\" — USC 1994"))
    story.append(S(styles, "body",
        "This 1994 speech at USC Business School is the foundational lecture — the first time Munger "
        "publicly articulated the latticework framework in systematic form. It is freely available online "
        "and is the best starting point for anyone new to the framework. In it, Munger lays out the "
        "argument that education fails by over-specializing, and that genuine wisdom requires drawing "
        "from the big ideas in every major discipline."
    ))
    story.append(quote_box(styles,
        "You've got to have multiple models. And the models have to come from multiple disciplines "
        "because all the wisdom of the world is not to be found in one little academic department. "
        "And, of those, only a mere handful really carry very heavy freight."
        " — Charlie Munger, USC 1994"
    ))

    story.append(S(styles, "h2", "\"The Psychology of Human Misjudgment\""))
    story.append(S(styles, "body",
        "Originally delivered as a Harvard speech and then expanded and refined for <i>Poor Charlie's "
        "Almanack</i>, this is Munger's most influential piece of original thinking. It catalogs 25 "
        "cognitive tendencies that cause systematic errors in judgment. Munger spent years refining "
        "the list, adding nuance and real-world examples. It predates — and in some ways anticipates — "
        "much of what Kahneman and Tversky would formalize as behavioral economics."
    ))

    story.append(S(styles, "h2", "Seeking Wisdom: From Darwin to Munger (Peter Bevelin, 2007)"))
    story.append(S(styles, "body",
        "Peter Bevelin's <i>Seeking Wisdom</i> is widely regarded as the best secondary source on "
        "Munger's framework. Where Munger's own writing is deliberately unsystematic, Bevelin organizes "
        "the models methodically — starting with how our brains work, moving through the physics and "
        "biology of complex systems, then into the psychology of misjudgment. Many readers find "
        "Bevelin easier to start with before tackling Munger's original talks directly."
    ))

    story.append(S(styles, "h2", "The Great Mental Models Series (Shane Parrish / Farnam Street)"))
    story.append(S(styles, "body",
        "Shane Parrish founded Farnam Street (fs.blog) as an ongoing project to formalize and extend "
        "Munger's philosophy. His four-volume <i>The Great Mental Models</i> series (published 2019-2024) "
        "is the most comprehensive modern treatment — organized by discipline, richly illustrated with "
        "contemporary examples, and designed for systematic study. It represents the most complete "
        "attempt to do what Munger himself never did: publish an explicit, organized curriculum."
    ))

    story.append(S(styles, "h2", "An Important Nuance"))
    story.append(S(styles, "body",
        "Munger often said there are roughly 80-100 core models, but he <b>never published a complete "
        "list</b>. Instead he described the method: learn the big ideas from every major discipline "
        "and connect them. The models in this document — and in any compilation of Munger's work — "
        "are an approximation and synthesis, not a definitive canon. The goal is to develop the "
        "<i>practice</i> of multi-disciplinary thinking, not to memorize a fixed list."
    ))

    story.append(Spacer(1, 0.15 * inch))
    story.append(takeaway_box(styles, [
        "Poor Charlie's Almanack (2005) is the primary source — 500 pages, read it slowly.",
        "The 1994 USC speech is the best entry point — freely available online.",
        "Munger never published a complete model list. The method matters more than the list.",
        "Bevelin's Seeking Wisdom and Parrish's Great Mental Models are the best secondary sources.",
    ]))
    story.append(Spacer(1, 0.2 * inch))
    return story


# ──────────────────────────────────────────────────────────────────────────────
# SECTION 3 (was 2): WHAT IS A LATTICEWORK
# ──────────────────────────────────────────────────────────────────────────────

def build_section3(styles):
    story = []
    story.append(S(styles, "h1", "3. What is a Latticework of Mental Models?"))
    story.append(hr())

    story.append(S(styles, "body",
        "A mental model is a simplified representation of how something works. It is a framework — a "
        "conceptual lens — that helps you understand cause and effect in a system. A latticework of mental "
        "models is the idea of weaving many such frameworks together into an interconnected whole, so that "
        "each model supports and informs the others."
    ))

    story.append(S(styles, "h2", "The Latticework Metaphor"))
    story.append(S(styles, "body",
        "Think of a garden trellis. A single stake in the ground is unstable — it can be blown over. "
        "But a latticework of interconnected stakes, woven together at multiple points, is robust. Each "
        "joint reinforces the others. The structure holds even under significant stress."
    ))
    story.append(S(styles, "body",
        "Munger's mental models work the same way. A single framework, applied alone, is fragile and "
        "prone to distortion. But when you bring together models from physics, psychology, economics, "
        "and biology — and you let them speak to each other — you get a structure that can hold the weight "
        "of genuinely complex problems."
    ))

    story.append(quote_box(styles,
        "You must know the big ideas in the big disciplines and use them routinely — all of them, not "
        "just a few. Most people are trained in one model — economics, for instance — and try to solve "
        "all problems in one way. You know the old saying: 'To the man with only a hammer, every problem "
        "looks like a nail.' This is a dumb way of handling problems."
        " — Charlie Munger"
    ))
    story.append(Spacer(1, 0.1 * inch))

    story.append(S(styles, "h2", "Why a Single Discipline Is Dangerous"))
    story.append(S(styles, "body",
        "The danger of single-discipline thinking is subtle. It is not that the hammer is useless — "
        "hammers are excellent tools. The problem is that when a hammer is your only tool, you begin "
        "to see nails everywhere, even where none exist. This cognitive bias has caused some of history's "
        "most spectacular failures:"
    ))
    story.append(S(styles, "bullet", "&#8226;  Economists who modeled the 2008 housing market as if it were "
        "perfectly rational missed the psychology of mass herding and incentive-caused bias."))
    story.append(S(styles, "bullet", "&#8226;  Engineers at NASA applied engineering rigor to hardware but "
        "failed to apply organizational psychology to internal reporting cultures — contributing to both "
        "the Challenger and Columbia disasters."))
    story.append(S(styles, "bullet", "&#8226;  Military strategists trained in conventional warfare "
        "repeatedly misread asymmetric conflicts because they lacked models from political science, "
        "anthropology, and game theory."))

    story.append(S(styles, "h2", "The Bedrock Principle"))
    story.append(S(styles, "body",
        "Investor Mohnish Pabrai, a devoted student of Munger, distilled one of the deepest principles "
        "in Munger's philosophy:"
    ))
    story.append(quote_box(styles,
        "Take a simple idea and take it seriously."
        " — Mohnish Pabrai (expanding on Munger)"
    ))
    story.append(Spacer(1, 0.1 * inch))
    story.append(S(styles, "body",
        "Most people understand ideas superficially. They nod at compound interest, then fail to apply "
        "it to their habits. They acknowledge loss aversion, then panic-sell their portfolio at the next "
        "market dip. Munger's framework is not about collecting ideas — it is about taking them seriously "
        "enough to let them change your behavior."
    ))

    story.append(Spacer(1, 0.15 * inch))
    story.append(takeaway_box(styles, [
        "A latticework is an interconnected web of models, each reinforcing the others.",
        "Single-discipline thinking creates blind spots that lead to catastrophic failures.",
        "The goal is not to collect models but to apply them seriously in daily decisions.",
    ]))
    story.append(Spacer(1, 0.2 * inch))
    return story


# ──────────────────────────────────────────────────────────────────────────────
# SECTION 4 (was 3): LOLLAPALOOZA
# ──────────────────────────────────────────────────────────────────────────────

def build_section4(styles):
    story = []
    story.append(S(styles, "h1", "4. The Lollapalooza Effect — When Models Cascade"))
    story.append(hr())

    story.append(S(styles, "body",
        "The most powerful and original concept in Munger's framework is the Lollapalooza Effect: the "
        "phenomenon that occurs when multiple psychological or economic forces align in the same direction "
        "simultaneously, producing outcomes that are wildly disproportionate to any single cause."
    ))
    story.append(S(styles, "body",
        "In mathematics, we say 1+1=2. In Lollapalooza territory, 1+1=11, and 1+1+1+1 can equal 1000+. "
        "The effect is non-linear and often explosive — in both positive and negative directions."
    ))

    story.append(S(styles, "h2", "Example 1: Tupperware Parties"))
    story.append(example_block(styles,
        "A Tupperware party is a masterclass in applied Lollapalooza. Consider the forces at work: "
        "(1) Reciprocity — you were invited to a friend's home and received refreshments; now you feel "
        "obligated to buy. (2) Social proof — everyone around you is buying or admiring the products. "
        "(3) Commitment bias — you publicly agreed to attend, which makes it psychologically difficult "
        "to leave without purchasing. (4) Liking bias — you are being sold to by a friend, not a stranger, "
        "dramatically lowering your sales resistance. No single one of these forces would close many sales. "
        "All four firing simultaneously produced one of the most effective consumer sales formats in history. "
        "At its peak, Tupperware was generating over $1 billion in annual sales using this model."
    ))

    story.append(S(styles, "h2", "Example 2: Stock Market Bubbles"))
    story.append(example_block(styles,
        "Market manias are Lollapalooza events operating at civilizational scale. During the 2000 dot-com "
        "bubble: social proof (everyone was buying tech stocks) combined with incentive bias (brokers earned "
        "commissions on every trade), availability bias (vivid stories of overnight millionaires dominated "
        "the news), commitment bias (investors who had already bought-in doubled down to avoid admitting "
        "error), and excessive self-regard tendency (people believed they were uniquely capable of picking "
        "winners). The NASDAQ peaked at 5,048 in March 2000 and collapsed 78% by October 2002. The same "
        "dynamic — with housing substituted for tech — drove the 2008 financial crisis."
    ))

    story.append(S(styles, "h2", "Example 3: Costco's Business Model"))
    story.append(example_block(styles,
        "Lollapalooza also operates constructively. Costco is built on a cascade of reinforcing forces: "
        "radical honesty and customer trust (no hidden markups above 14%) creates fanatically loyal customers; "
        "which creates enormous buying power with vendors; which creates lower prices; which creates more "
        "customers — a classic flywheel. Meanwhile, paying employees the highest wages in retail creates "
        "loyalty and low turnover; which reduces training costs; which creates a better customer experience; "
        "which strengthens the trust loop. Every force points in the same direction. The result: Costco's "
        "stock has compounded at roughly 17% annually for over two decades."
    ))

    story.append(S(styles, "h2", "Using the Lollapalooza Constructively"))
    story.append(S(styles, "body",
        "Munger's insight is that you can deliberately engineer Lollapalooza effects. When designing a "
        "business, a product, a career, or even a personal habit system, ask: how many reinforcing forces "
        "can I align in the same direction? When building a team, can you simultaneously engage people's "
        "intrinsic motivation, their reciprocity instinct, their social proof tendencies, and their "
        "commitment bias? When designing a sales funnel, can you stack trust, reciprocity, social proof, "
        "and scarcity? The business or person who learns to engineer cascading alignment — rather than "
        "relying on a single force — will consistently produce outsized outcomes."
    ))

    story.append(Spacer(1, 0.15 * inch))
    story.append(takeaway_box(styles, [
        "Multiple forces aligned in one direction produce non-linear, explosive results.",
        "Market manias, cults, and frauds are negative Lollapalooza events.",
        "Great businesses (Costco, Amazon, Apple) are positive Lollapalooza systems deliberately engineered.",
        "When designing anything important, ask: how many forces can I align in the same direction?",
    ]))
    story.append(Spacer(1, 0.2 * inch))
    return story


# ──────────────────────────────────────────────────────────────────────────────
# SECTION 5: THE BIG DISCIPLINES
# ──────────────────────────────────────────────────────────────────────────────

def build_section5(styles):
    story = []
    story.append(S(styles, "h1", "5. The Big Disciplines and Key Mental Models"))
    story.append(hr())
    story.append(S(styles, "body",
        "Munger identified roughly a hundred key mental models drawn from a dozen major disciplines. "
        "What follows is a deep exploration of the most important, organized by field, with real-world "
        "examples of each in action."
    ))

    # ── 5A: MATHEMATICS & PROBABILITY ──
    story.append(S(styles, "h2", "A. Mathematics &amp; Probability"))

    story.append(S(styles, "body",
        "Mathematics provides the backbone of rational thought. Munger believed that basic numeracy — "
        "particularly in probability and statistics — was one of the most under-appreciated skills in "
        "everyday life."
    ))

    story.append(S(styles, "h3", "Compound Interest"))
    story.append(S(styles, "body",
        "Albert Einstein reportedly called compound interest the 'eighth wonder of the world.' Munger "
        "applied this model far beyond finance: knowledge compounds (each new idea connects to existing "
        "ones, multiplying understanding), relationships compound (trust built over years becomes "
        "exponentially more valuable), reputation compounds, and habits compound. The key variable is "
        "time: start early, stay consistent, and let the mathematics do the heavy lifting."
    ))
    story.append(example_block(styles,
        "$10,000 invested at 20% per year for 30 years grows to approximately $2.37 million — a 237x "
        "return. The same $10,000 invested at 10% for 30 years grows to only $174,000 — less than 18x. "
        "The difference between 10% and 20% annual returns is not 2x — it is 13.6x, because the "
        "compounding multiplier accelerates exponentially. This is why Munger obsessed over finding "
        "businesses capable of sustained high returns on capital."
    ))

    story.append(S(styles, "h3", "Expected Value"))
    story.append(S(styles, "body",
        "Expected value is calculated as Probability x Magnitude of outcome. It forces you to think "
        "not just about whether something will work, but what happens if it does — and what you lose if "
        "it doesn't. Most people focus exclusively on probability ('Will this work?') and ignore "
        "magnitude ('How big is the win or loss?'). This is a critical error."
    ))
    story.append(example_block(styles,
        "When Jeff Bezos was deciding whether to leave his hedge fund job to start Amazon in 1994, he "
        "estimated the probability of success was low. But he used a thought experiment he called the "
        "'regret minimization framework' — essentially an expected value calculation on life satisfaction. "
        "He reasoned: if Amazon fails, I lose some money and career time, but I will have tried and "
        "learned. If Amazon succeeds and I don't try, I will regret it forever. The asymmetry of "
        "outcomes — enormous upside, bounded downside — justified the bet."
    ))

    story.append(S(styles, "h3", "Regression to the Mean"))
    story.append(S(styles, "body",
        "Extreme outcomes — whether in sports, business performance, or investment returns — tend to "
        "revert toward historical averages over time. This is not magic; it is mathematics. High "
        "performers attract more competition; lucky outcomes are unlikely to repeat; outlier results "
        "contain significant noise. Failing to understand this leads to systematic errors in hiring, "
        "investing, and strategy."
    ))
    story.append(example_block(styles,
        "An NFL team that wins 14 games in a season tends to win fewer the following year — not because "
        "they got worse, but because some of their wins included fortunate fumble recoveries, injury "
        "breaks, and statistical noise that will not repeat. Similarly, the mutual fund manager who "
        "tops the charts in year one typically reverts toward average in years two and three. "
        "Investors who chase last year's best performers consistently under-perform as a result."
    ))

    story.append(S(styles, "h3", "Power Laws and Fat Tails"))
    story.append(S(styles, "body",
        "In many natural and economic systems, outcomes do not follow a normal 'bell curve' distribution. "
        "Instead, a very small number of events account for the vast majority of total impact. This is "
        "the power law — also known as the Pareto Principle (80/20 rule) or the long tail. Understanding "
        "power laws changes how you think about portfolio construction, talent management, and strategy."
    ))
    story.append(example_block(styles,
        "In venture capital, fund returns are overwhelmingly driven by one or two investments per fund. "
        "A $500M fund might have 30 investments; 27 might return nothing or break even; two might return "
        "2-5x; and one — the Google, the Amazon, the Uber — returns 100x or more, generating the entire "
        "fund's profit. This is why the best venture investors spend more time finding the potential "
        "100x investment than optimizing the mediocre portfolio companies. Most of the distribution is "
        "irrelevant; the tail is everything."
    ))

    # ── 5B: PHYSICS & ENGINEERING ──
    story.append(S(styles, "h2", "B. Physics &amp; Engineering"))

    story.append(S(styles, "h3", "Critical Mass and Tipping Points"))
    story.append(S(styles, "body",
        "In nuclear physics, a chain reaction requires a critical mass of fissile material — enough "
        "that each fission event triggers more than one subsequent event. Below critical mass, the "
        "reaction dies. Above it, the reaction becomes self-sustaining and explosive. The same "
        "phenomenon appears throughout economics and social systems."
    ))
    story.append(example_block(styles,
        "Facebook's network effects are a social critical mass phenomenon. Below a certain threshold "
        "of users, a social network has limited value — you can't connect with the people you care "
        "about. Above the threshold, the value of the network grows with every new user (Metcalfe's "
        "Law: network value scales with the square of users). This is why Facebook could not be "
        "easily displaced once it crossed critical mass in the mid-2000s: the cost of switching was "
        "not just leaving Facebook, but losing access to your entire social graph."
    ))

    story.append(S(styles, "h3", "Inertia"))
    story.append(S(styles, "body",
        "Newton's first law: objects at rest stay at rest; objects in motion stay in motion. "
        "Organizations, like physical objects, resist changes to their current state. Corporate "
        "inertia is one of the most destructive forces in business — it kills companies that were "
        "once dominant, simply because they could not overcome the momentum of their existing processes, "
        "culture, and incentive structures."
    ))
    story.append(example_block(styles,
        "Kodak engineers invented the first digital camera in 1975. Rather than pursuing it, Kodak "
        "shelved the technology — the company's entire economic model was built on film sales, and "
        "digital photography would cannibalize that revenue. Decades of inertia — reinforced by "
        "organizational incentives, sunk costs, and management fear — meant that when digital "
        "photography exploded in the late 1990s, Kodak was fatally behind. The company that invented "
        "digital photography filed for bankruptcy in 2012."
    ))

    story.append(S(styles, "h3", "Feedback Loops (Positive and Negative)"))
    story.append(S(styles, "body",
        "A feedback loop occurs when a system's output becomes an input to the same system. Positive "
        "feedback loops amplify: small changes become large over time. Negative feedback loops "
        "stabilize: deviations are corrected. Understanding which type of loop is operating in a "
        "system is essential for predicting its behavior."
    ))
    story.append(example_block(styles,
        "Amazon's 'flywheel' — articulated by Jeff Bezos in 2001 — is a deliberately engineered "
        "positive feedback loop. More customers attract more third-party sellers; more sellers create "
        "more product selection; more selection drives more customer traffic; more traffic gives Amazon "
        "more data to lower costs; lower costs mean lower prices; lower prices attract more customers. "
        "Each element feeds back into the others, creating a self-reinforcing growth engine. Bezos "
        "reportedly drew this on a napkin and it became the strategic blueprint for the next two decades."
    ))

    story.append(S(styles, "h3", "Second-Order Thinking"))
    story.append(S(styles, "body",
        "First-order thinking asks: 'What happens next?' Second-order thinking asks: 'And then what?' "
        "Most people are first-order thinkers; genuinely important decisions require second- and "
        "third-order reasoning. Policies and strategies that look good at the first-order level "
        "often produce terrible outcomes when second-order effects are considered."
    ))
    story.append(example_block(styles,
        "Rent control is a classic case. First-order effect: existing tenants pay lower rent. "
        "Second-order effects: landlords reduce maintenance investment (lower revenue means less "
        "money for upkeep); new housing construction declines (lower expected returns reduce "
        "investment incentive); existing landlords convert rentals to condos or other uses; the "
        "housing stock slowly deteriorates and contracts. Third-order effect: the city experiences "
        "a housing shortage that makes housing more expensive overall — the exact opposite of the "
        "stated goal. San Francisco, one of the most heavily rent-controlled cities in America, "
        "also has some of the highest rents."
    ))

    # ── 5C: BIOLOGY & EVOLUTION ──
    story.append(S(styles, "h2", "C. Biology &amp; Evolution"))

    story.append(S(styles, "h3", "Adaptation and Natural Selection"))
    story.append(S(styles, "body",
        "Darwin's insight: in any competitive environment, organisms that cannot adapt to changing "
        "conditions are eliminated. Fitness is not an absolute quality — it is contextual. The "
        "organism perfectly adapted to yesterday's environment may be fatally maladapted to tomorrow's. "
        "The same law applies to businesses, careers, and ideas."
    ))
    story.append(example_block(styles,
        "Blockbuster Video was, in many ways, a perfectly adapted organism for the 1990s home "
        "entertainment market. It had scale, brand recognition, and a distribution network. But "
        "its environment changed — first to mail-order DVD rental (Netflix), then to streaming. "
        "Blockbuster's very strengths became liabilities: its physical store infrastructure was "
        "expensive overhead in a world that no longer needed it. Netflix, by contrast, had no "
        "stores to defend — it adapted to streaming almost effortlessly because it had no legacy "
        "structure to overcome. Blockbuster filed for bankruptcy in 2010."
    ))

    story.append(S(styles, "h3", "Ecosystems and Interconnectedness"))
    story.append(S(styles, "body",
        "No organism exists in isolation; all exist within ecosystems of mutually dependent species. "
        "Remove one element and the entire system can shift in unexpected ways. Munger applied this "
        "model to business ecosystems, regulatory environments, and social systems — anywhere complex "
        "interdependencies create non-obvious second-order effects."
    ))
    story.append(example_block(styles,
        "The reintroduction of wolves to Yellowstone National Park in 1995 triggered a 'trophic "
        "cascade' that reshaped the entire park. Wolves hunted elk, but more importantly, they "
        "changed elk behavior: elk stopped grazing in open valleys and river banks where they were "
        "vulnerable to predation. The river banks, no longer over-grazed, regenerated trees and "
        "shrubs. The tree roots stabilized riverbanks, reducing erosion and changing the course of "
        "rivers. Beaver populations recovered, creating wetlands that supported new species. The "
        "wolves literally changed the rivers. This is the ecosystem model: everything is connected."
    ))

    story.append(S(styles, "h3", "Parasites vs. Symbiotes"))
    story.append(S(styles, "body",
        "In biology, some relationships are symbiotic — both parties benefit and the ecosystem "
        "flourishes. Others are parasitic — one party extracts value at the expense of the other, "
        "ultimately weakening or destroying the host. Munger applied this lens to business "
        "relationships: suppliers, customers, employees, and partners can all be evaluated on "
        "this spectrum."
    ))
    story.append(example_block(styles,
        "Toyota's supplier relationships are famously symbiotic: Toyota invests in supplier "
        "capabilities, shares cost-reduction benefits, and builds multi-decade relationships. "
        "When the 2011 Tohoku earthquake disrupted Japan's supply chains, Toyota's supplier "
        "network recovered far faster than competitors' because of the trust built over decades."
    ))

    story.append(S(styles, "h3", "Red Queen Effect"))
    story.append(S(styles, "body",
        "From Lewis Carroll's <i>Through the Looking-Glass</i>: 'It takes all the running you can "
        "do, to keep in the same place.' In competitive markets, continuous improvement is required "
        "just to maintain market share — standing still means falling behind."
    ))
    story.append(example_block(styles,
        "Smartphone camera technology: every year, Samsung, Apple, and Google must dramatically "
        "improve their camera systems — adding new lenses, computational photography, night mode "
        "enhancements — simply to maintain competitive parity. A company that stopped improving "
        "for two years would fall from the top tier entirely, even without making any mistakes."
    ))

    story.append(S(styles, "h3", "Fitness Landscape"))
    story.append(S(styles, "body",
        "What is optimal depends on the terrain. In a fitness landscape, a species can climb toward "
        "a local peak only to find it is a low hill — while a much higher peak exists across a "
        "valley it cannot easily cross. Local optimization traps systems at sub-optimal peaks."
    ))
    story.append(example_block(styles,
        "Nokia was at the top of its fitness landscape for feature phones — the most advanced "
        "hardware, the largest distribution, the best carrier relationships. Then the landscape "
        "shifted with the iPhone in 2007. Nokia's peak became a low hill. To reach the new "
        "smartphone peak, Nokia would have needed to traverse a valley of capability-building "
        "that its culture, leadership, and incentives prevented it from crossing."
    ))

    story.append(S(styles, "h3", "Coevolution"))
    story.append(S(styles, "body",
        "Competitors continuously reshape each other's environment, forcing mutual adaptation. "
        "This is more than competition — it is a dynamic process where each participant's actions "
        "alter the fitness landscape for all others."
    ))
    story.append(example_block(styles,
        "Boeing vs. Airbus: each manufacturer's product launches force the other to innovate. "
        "Boeing's 787 Dreamliner forced Airbus to develop the A350; Airbus's A380 pushed Boeing "
        "to reconsider its own wide-body strategy. Similarly, Visa and Mastercard coevolve — "
        "each network's moves in merchant acceptance, fraud protection, and reward programs "
        "force the other to respond, raising the entire industry's standards."
    ))

    story.append(S(styles, "h3", "Hormesis"))
    story.append(S(styles, "body",
        "Small stressors can strengthen systems; too much destroys them. The dose makes the "
        "poison — and also the medicine. Biological systems evolved to use moderate stress as a "
        "signal to build resilience."
    ))
    story.append(example_block(styles,
        "Exercise is hormesis in action: controlled physical stress damages muscle fibers, "
        "triggering repair that leaves them stronger. Fasting activates cellular cleanup processes. "
        "In business, competitive markets keep companies sharp — a firm without competitive "
        "pressure (a monopoly) tends to become inefficient and complacent. Moderate adversity "
        "builds resilience; complete safety breeds fragility."
    ))

    story.append(S(styles, "h3", "Evolutionary Mismatch"))
    story.append(S(styles, "body",
        "Traits suited for one environment misfire in another. Our brains evolved for the "
        "ancestral environment of small tribes, physical dangers, and resource scarcity. Many "
        "cognitive instincts that were adaptive then are maladaptive in modern contexts."
    ))
    story.append(example_block(styles,
        "Our craving for sugar and fat evolved when caloric density was scarce. In modern "
        "environments of abundance, those cravings drive obesity and metabolic disease. "
        "Similarly, our loss aversion evolved for physical threats where losing a resource "
        "might be fatal — but misfires catastrophically in stock markets, causing investors "
        "to sell winners (lock in gains) and hold losers (avoid realizing pain), the exact "
        "opposite of rational portfolio management."
    ))

    # ── 5D: PSYCHOLOGY ──
    story.append(S(styles, "h2", "D. Psychology — The 25 Tendencies of Human Misjudgment"))
    story.append(S(styles, "body",
        "Munger's most celebrated contribution to practical wisdom is his analysis of human "
        "psychological tendencies that cause systematic errors in judgment. He identified 25 such "
        "tendencies in his landmark speech, 'The Psychology of Human Misjudgment.' "
        "Understanding these is, he argued, essential for anyone making important decisions."
    ))

    biases = [
        (
            "1. Reward & Punishment Superresponse Tendency",
            "We do what we are incentivized to do — and the incentive structure of a situation "
            "is usually the most reliable predictor of behavior, regardless of stated intentions. "
            "Munger's dictum: 'Show me the incentive and I'll show you the outcome.'",
            "Wells Fargo employees, under pressure to meet aggressive cross-selling quotas, opened "
            "approximately 3.5 million fraudulent customer accounts between 2002 and 2016. The bankers "
            "were not uniquely corrupt; they were responding rationally to the incentive structure "
            "management had created. The fraud was a predictable consequence of a perverse reward system."
        ),
        (
            "2. Liking/Loving Bias",
            "We favor people we like. We ignore their faults, overlook errors in their reasoning, "
            "and are far more easily persuaded by them. This bias is exploited in virtually every "
            "marketing campaign ever created.",
            "Companies spend billions hiring attractive, likable celebrities to endorse products. "
            "The 'halo effect' means that positive feelings toward the celebrity transfer to the "
            "product, regardless of the celebrity's expertise or the product's quality."
        ),
        (
            "3. Disliking/Hating Bias",
            "The mirror of loving bias: we distort our perception of reality against people or "
            "institutions we dislike, ignoring evidence that favors them and exaggerating their flaws.",
            "Investors who have a personal dislike of a CEO or a company's industry can systematically "
            "miss excellent investment opportunities. Competitors who hate each other may fail to copy "
            "genuinely good innovations from the rival, simply because of the distorting effect of "
            "the disliking bias."
        ),
        (
            "4. Doubt-Avoidance Tendency",
            "The brain is wired to resolve uncertainty quickly. Prolonged doubt is uncomfortable, "
            "so we reach for premature closure — making hasty decisions to eliminate the psychological "
            "discomfort of not knowing.",
            "Panic selling during market downturns is a perfect expression of doubt-avoidance. When "
            "markets fall sharply, investors experience acute uncertainty. Rather than tolerate the "
            "discomfort of not knowing what comes next, many decide quickly — usually wrongly — to "
            "sell and eliminate the uncertainty."
        ),
        (
            "5. Inconsistency-Avoidance Tendency",
            "Once we form a belief or make a commitment, we resist changing it — even in the face "
            "of contradictory evidence. This is also known as status quo bias or cognitive "
            "dissonance avoidance. It is the enemy of good thinking.",
            "The sunk cost fallacy — continuing a failing project because you've already invested "
            "in it — is a pure expression of inconsistency-avoidance. Managers who authorized a "
            "project find it psychologically painful to admit it was a mistake, so they continue "
            "funding it beyond all rational justification."
        ),
        (
            "6. Curiosity Tendency",
            "The drive to learn and understand is a powerful force that, when cultivated, leads "
            "consistently to wisdom. Munger viewed this tendency not as a bias to correct but as "
            "a virtue to amplify.",
            "Munger himself read voraciously across physics, biology, history, economics, "
            "psychology, and philosophy for his entire adult life. He estimated that 80% of his "
            "working hours were spent reading rather than in meetings or calls."
        ),
        (
            "7. Kantian Fairness Tendency",
            "Humans have a powerful and near-universal sense of fairness. We will reject transactions "
            "that feel unfair — even at a personal cost — because the emotional satisfaction of "
            "refusing an unfair offer outweighs the material loss.",
            "In the famous 'Ultimatum Game' from behavioral economics, one player is given $100 and "
            "asked to split it with a second player. People consistently reject splits perceived as "
            "unfair (typically below 30%), preferring to receive nothing rather than accept an insult."
        ),
        (
            "8. Envy and Jealousy Tendency",
            "We are more distressed by others having more than us than we are pleased by having "
            "more ourselves. Relative comparisons, not absolute well-being, drive much of human "
            "happiness and misery.",
            "Studies of employee satisfaction consistently find that workers care more about their "
            "salary relative to their peers than their absolute salary level. A $100,000 salary "
            "feels excellent until you discover your colleague makes $120,000 for similar work."
        ),
        (
            "9. Reciprocation Tendency",
            "We feel a powerful obligation to return favors — and insults. When someone gives us "
            "something, we feel compelled to give back. This is one of the most reliably exploitable "
            "human tendencies in sales and negotiation.",
            "Costco's free food samples are a masterclass in applied reciprocity. Studies suggest "
            "that free samples increase product sales by as much as 2,000% in some cases. When a "
            "Costco member receives a sample of smoked salmon, they have received a 'gift'; "
            "reciprocation tendency compels them to respond — by purchasing the product."
        ),
        (
            "10. Influence from Mere Association",
            "We associate the qualities of a messenger with the message they deliver — positively "
            "or negatively. The same information feels more credible from a source we admire "
            "and less credible from a source we distrust.",
            "The practice of 'killing the messenger' — punishing bearers of bad news — is a "
            "direct expression of this bias. Investment newsletters 'authored' by famous investors "
            "sell far better than identical content from unknown analysts."
        ),
        (
            "11. Simple Pain-Avoiding Psychological Denial",
            "When reality is too painful to accept, the human mind will distort it rather than "
            "face it. This denial feels entirely genuine to the person experiencing it.",
            "Investors who have watched a stock fall 80% will frequently construct elaborate "
            "narratives for why it will recover, rather than accept the loss and move on. "
            "Addicts insist they have their habit under control long after all objective evidence "
            "points the other way."
        ),
        (
            "12. Excessive Self-Regard Tendency (Dunning-Kruger Effect)",
            "We systematically overestimate our abilities, our judgment, and our knowledge. "
            "The less we know about a subject, the more confident we tend to be.",
            "A famous survey found that 93% of American drivers rate themselves as above-average "
            "drivers — a statistical impossibility. The overconfidence effect is largest for "
            "complex, ambiguous tasks — precisely the ones where accurate self-assessment matters most."
        ),
        (
            "13. Over-Optimism Tendency",
            "We systematically overestimate the probability of favorable outcomes and underestimate "
            "the probability of unfavorable ones — the planning fallacy.",
            "Research found that the five-year survival rate for new businesses is approximately "
            "50%, yet surveys of new entrepreneurs consistently find that 80-90% believe their "
            "specific business will succeed."
        ),
        (
            "14. Deprival Superreaction Tendency (Loss Aversion)",
            "Losses hurt approximately twice as much as equivalent gains feel good, as documented "
            "by Kahneman and Tversky's Prospect Theory.",
            "In investing, loss aversion produces the classic error of 'selling winners too early "
            "and holding losers too long.' The mathematically rational behavior — sell your losers, "
            "let your winners run — is the exact opposite of what loss aversion inclines us toward."
        ),
        (
            "15. Social Proof Tendency",
            "In conditions of uncertainty, we look to what other people are doing and assume it "
            "is correct. This becomes catastrophic when everyone is looking at everyone else and "
            "no one has an independent information source.",
            "Laugh tracks on television comedy shows demonstrate social proof: audiences rate the "
            "same jokes as funnier when accompanied by laughter than in silence. The same effect "
            "drives investment bubbles and viral social media content."
        ),
        (
            "16. Contrast Misreaction Tendency",
            "We evaluate things not in absolute terms but relative to what we just experienced. "
            "A small change in context can make something seem dramatically cheaper or more "
            "reasonable than it actually is.",
            "Luxury goods salespeople are trained to show expensive items first. After seeing a "
            "$5,000 watch, a $500 accessory feels inexpensive. Car dealerships exploit contrast "
            "by negotiating the car price first, then introducing add-ons that seem trivial by comparison."
        ),
        (
            "17. Stress-Influence Tendency",
            "Psychological stress amplifies all other cognitive biases. Under stress, we revert to "
            "simpler, faster heuristics and become more susceptible to social proof and loss aversion.",
            "Post-9/11, millions switched from flying to driving. Road fatalities increased by an "
            "estimated 1,595 deaths in the following 12 months — far more than died on the hijacked "
            "flights — because stress-distorted risk assessment led people to choose the more dangerous option."
        ),
        (
            "18. Availability-Misweighing Tendency",
            "We assess the probability of events based on how easily examples come to mind — not "
            "based on actual statistical frequency. Vivid, recent events are over-weighted.",
            "Fear of flying surges dramatically in the weeks following a widely-reported plane crash, "
            "even though the crash provides no new information about the overall safety of air travel."
        ),
        (
            "19. Use-It-or-Lose-It Tendency",
            "Skills and cognitive capabilities decay without practice. The brain allocates resources "
            "to what it uses and withdraws them from what it doesn't.",
            "Munger deliberately preserved his mathematical skills by doing mental arithmetic and "
            "probability calculations daily, decades after he needed them in any formal context."
        ),
        (
            "20. Drug-Misinfluence Tendency",
            "Substance use clouds judgment in ways the affected person consistently underestimates. "
            "Munger believed this was one of the most reliably destructive forces in human life.",
            "Munger included this tendency to ensure that no framework for clear thinking omits "
            "the most common source of cognitive impairment."
        ),
        (
            "21. Senescence-Misinfluence Tendency",
            "Aging affects cognitive flexibility and the ability to update beliefs in the face "
            "of new evidence. Munger was notably candid about this tendency in himself.",
            "Research in behavioral economics suggests that financial decision-making peaks in the "
            "mid-50s and declines measurably thereafter — not in raw intelligence, but in the "
            "ability to integrate new information and resist established patterns."
        ),
        (
            "22. Authority-Misinfluence Tendency",
            "We defer to authority figures — even when they are wrong, even when we know they "
            "are wrong. The tendency is deeply wired and extremely difficult to override.",
            "Milgram's famous obedience experiments found that approximately 65% of participants "
            "were willing to administer what they believed were severe electric shocks to an innocent "
            "person — simply because an authority figure told them to continue."
        ),
        (
            "23. Twaddle Tendency",
            "The tendency to talk and reason in vague, impressive-sounding language that obscures "
            "rather than illuminates. Twaddle fills space, signals effort, and mimics thought.",
            "Corporate strategy documents are a rich source of twaddle: 'We will leverage our "
            "core competencies to synergistically optimize our stakeholder value proposition.' "
            "Munger's test: can you explain this in plain English? If not, it is probably twaddle."
        ),
        (
            "24. Reason-Respecting Tendency",
            "People comply much more readily when given a reason — even a trivially bad reason. "
            "The word 'because' triggers a near-automatic compliance response.",
            "Psychologist Ellen Langer's copy machine study found that people complied with a "
            "request to cut in line 93% of the time when given a nonsensical reason: 'I need to "
            "make copies.' The brain pattern-matches on the form of a reason, not always its content."
        ),
        (
            "25. Lollapalooza Tendency",
            "The final tendency is the combining tendency — when multiple biases and forces align "
            "in the same direction, the outcome is not additive but multiplicative.",
            "Cult formation is a textbook Lollapalooza: authority bias, reciprocation, commitment/"
            "consistency, social proof, love bombing, fear, and isolation all operating together "
            "can override even highly intelligent individuals' critical faculties."
        ),
    ]

    for name, desc, ex in biases:
        story.append(S(styles, "bias_name", name))
        story.append(S(styles, "body_sm", desc))
        story.append(example_block(styles, ex))
        story.append(Spacer(1, 0.05 * inch))

    story.append(S(styles, "h2", "Additional Psychology Models"))
    story.append(S(styles, "body",
        "Beyond the 25 tendencies, several additional psychological models deserve prominence "
        "in any serious latticework."
    ))

    story.append(S(styles, "h3", "Illusion of Explanatory Depth"))
    story.append(S(styles, "body",
        "People think they understand complex things far better than they do. Test yourself: "
        "try to explain in detail how a toilet flushes, or how a zipper works. Most people "
        "find they cannot explain even familiar mechanisms in mechanistic detail — yet felt "
        "confident they understood them. This is the illusion of explanatory depth."
    ))
    story.append(example_block(styles,
        "Voters consistently believe they understand foreign policy, tax law, or healthcare "
        "better than they do. Managers overestimate their understanding of technical systems "
        "they supervise. This illusion is particularly dangerous because the person experiencing "
        "it has no awareness of the gap — the feeling of understanding is genuine."
    ))

    story.append(S(styles, "h3", "Narrative Fallacy"))
    story.append(S(styles, "body",
        "A compelling story beats correct inference. Coined by Nassim Taleb, the narrative "
        "fallacy describes our tendency to construct linear, causally clean stories from "
        "messy, random events — and then to believe those stories with far more confidence "
        "than the underlying evidence warrants."
    ))
    story.append(example_block(styles,
        "Companies with great stories get overvalued; bad companies with bad stories get "
        "undervalued. The 2020 electric vehicle boom saw many EV startups valued at billions "
        "based on compelling narratives about disruption — companies with no revenue, no "
        "product, and no proven technology. The narrative was compelling; the fundamentals "
        "were fiction."
    ))

    story.append(S(styles, "h3", "Affect Heuristic"))
    story.append(S(styles, "body",
        "Emotion acts as substitute computation. When you feel good about something, you "
        "underestimate its risks and overestimate its benefits. When you feel bad about "
        "something, the reverse. Paul Slovic documented this: the same activity was rated "
        "as lower risk AND higher benefit by people who liked it — and higher risk AND lower "
        "benefit by people who disliked it."
    ))
    story.append(example_block(styles,
        "Investors who love a brand often buy its stock at any price — Apple fans buying "
        "Apple stock at 30x earnings when the affect is positive, regardless of valuation. "
        "Conversely, investors who dislike an industry (tobacco, oil, defense) often "
        "systematically under-price genuinely attractive businesses."
    ))

    story.append(S(styles, "h3", "Halo Effect"))
    story.append(S(styles, "body",
        "One salient virtue contaminates judgment of unrelated traits. A person who is "
        "physically attractive is assumed to be more competent and trustworthy. A successful "
        "CEO is assumed to be moral. A great investor is assumed to be great at everything."
    ))
    story.append(example_block(styles,
        "Research consistently shows that physically attractive defendants receive lighter "
        "sentences; attractive job candidates receive higher salary offers for identical "
        "qualifications; tall CEOs are overrepresented in Fortune 500 companies. The halo "
        "of one trait radiates to all others — logic has very little to do with it."
    ))

    story.append(S(styles, "h3", "Identity-Protective Cognition"))
    story.append(S(styles, "body",
        "People bend facts to protect their tribe and self-concept. This goes beyond "
        "confirmation bias — it is an active distortion of reality in service of group "
        "membership. The more educated and intelligent a person is, the better they are "
        "at constructing sophisticated justifications for tribal conclusions."
    ))
    story.append(example_block(styles,
        "Climate scientists and gun researchers have documented this extensively: adding "
        "scientific evidence to debates where identities are at stake often increases "
        "polarization rather than reducing it. Each side processes identical evidence "
        "through the lens of 'what does my tribe believe?' — and rejects anything that "
        "threatens tribal belonging."
    ))

    # ── 5E: ECONOMICS & BUSINESS ──
    story.append(S(styles, "h2", "E. Economics &amp; Business"))

    story.append(S(styles, "h3", "Opportunity Cost"))
    story.append(S(styles, "body",
        "Every decision is a trade-off. When you choose to do something, you necessarily forgo the "
        "next-best alternative — that foregone alternative is the opportunity cost. Munger argued "
        "that most business and investment decisions are made without a clear accounting of what "
        "is being given up in the choosing."
    ))
    story.append(quote_box(styles,
        "I have no interest in a business that's merely good. I want the best. The opportunity "
        "cost of investing in a mediocre business is not investing in an excellent one."
        " — Charlie Munger"
    ))
    story.append(example_block(styles,
        "When a company allocates $500 million to a marginally profitable acquisition, the true "
        "cost includes not just the $500M paid but the alternative uses: returning it to shareholders, "
        "investing in R&amp;D, or holding cash to take advantage of future opportunities."
    ))

    story.append(S(styles, "h3", "Competitive Moats"))
    story.append(S(styles, "body",
        "A competitive moat is a structural, durable advantage that protects a business from "
        "competition — allowing it to earn above-average returns on capital over a long period. "
        "The four types of moat: brand (pricing power), network effects (value grows with users), "
        "switching costs (expensive to switch away), and cost advantages (lower costs than competitors)."
    ))
    story.append(example_block(styles,
        "Apple's ecosystem is a multi-moat fortress: brand generates pricing power (30-40% gross "
        "margins vs. competitors' 5-15%); the ecosystem creates switching costs so high that the "
        "average Apple customer remains for 7+ years; the App Store generates network effects; "
        "and scale provides component procurement cost advantages."
    ))

    story.append(S(styles, "h3", "Creative Destruction (Schumpeter)"))
    story.append(S(styles, "body",
        "Economist Joseph Schumpeter's insight: capitalism advances through cycles of creative "
        "destruction, where new technologies and business models destroy the old ones."
    ))
    story.append(example_block(styles,
        "Streaming video has destroyed the DVD rental business, severely damaged cable TV, and "
        "is transforming theatrical film distribution. Smartphones destroyed standalone GPS "
        "devices, point-and-shoot cameras, and the alarm clock, flashlight, and calculator industries."
    ))

    story.append(S(styles, "h3", "Incentive-Caused Bias"))
    story.append(S(styles, "body",
        "One of Munger's most repeated observations: incentives are more powerful predictors "
        "of behavior than intentions. Systems reliably produce the behaviors they incentivize."
    ))
    story.append(quote_box(styles,
        "Show me the incentive and I'll show you the outcome."
        " — Charlie Munger"
    ))

    story.append(S(styles, "h3", "Principal-Agent Problem"))
    story.append(S(styles, "body",
        "Agents optimize their own utility, not necessarily the principal's. When one party "
        "(the agent) is hired to act on behalf of another (the principal), their incentives "
        "diverge — sometimes dramatically. This misalignment is pervasive in business, "
        "medicine, law, and government."
    ))
    story.append(example_block(styles,
        "Real estate agents want fast sales (they earn commission regardless of price), "
        "not the best price (what the seller wants). Research shows that agents sell their "
        "own homes for 3-4% more than client homes and leave them on the market longer. "
        "CEOs chasing quarterly bonus targets may cut R&amp;D, defer maintenance, and pursue "
        "short-term earnings at the expense of long-term value creation."
    ))

    story.append(S(styles, "h3", "Moral Hazard"))
    story.append(S(styles, "body",
        "Insulation from downside encourages risk-taking. When parties don't bear the full "
        "consequences of their decisions, they systematically take more risk than they would "
        "if they did. This is the core structural problem behind many financial crises."
    ))
    story.append(example_block(styles,
        "'Too big to fail' banks in 2008 took enormous risks because implicit government "
        "guarantees insulated them from the worst outcomes. When they won, shareholders and "
        "management profited; when they lost, taxpayers absorbed the loss. Insured drivers "
        "drive faster; venture-backed startups swing for fences because the VC model already "
        "assumes most investments will fail."
    ))

    story.append(S(styles, "h3", "Adverse Selection"))
    story.append(S(styles, "body",
        "When hidden information poisons the pool. In markets where buyers and sellers have "
        "asymmetric information, the low-quality participants tend to crowd out the high-quality "
        "ones — because high-quality participants have better alternatives."
    ))
    story.append(example_block(styles,
        "George Akerlof's famous 'lemons problem': in the used car market, sellers know whether "
        "their car is a 'lemon' (defective); buyers don't. Buyers therefore offer only average "
        "prices; sellers of good cars refuse average prices; only sellers of lemons remain; "
        "the market collapses. Health insurance without mandates attracts only sick people "
        "(the healthy opt out), making premiums unaffordable, driving out more healthy people."
    ))

    story.append(S(styles, "h3", "Tragedy of the Commons"))
    story.append(S(styles, "body",
        "Uncoordinated self-interest destroys shared resources. When individuals freely use "
        "a shared resource in their own self-interest, they collectively deplete it — even "
        "though each individually would prefer the resource to persist."
    ))
    story.append(example_block(styles,
        "Overfishing the ocean: each fishing vessel has an incentive to catch as many fish "
        "as possible before competitors do. The collective result is stock depletion. Similarly, "
        "ocean and atmospheric pollution: each factory has an incentive to dump waste cheaply; "
        "collectively they destroy the shared resource. The tragedy requires coordination — "
        "usually through regulation, taxation, or property rights assignment."
    ))

    story.append(S(styles, "h3", "Winner-Take-Most Dynamics"))
    story.append(S(styles, "body",
        "A tiny edge can dominate in scalable markets. In digital markets with strong network "
        "effects, the winner earns a disproportionate share of total value — not because they "
        "are much better, but because network effects, data advantages, and brand reinforce "
        "the winner's position exponentially."
    ))
    story.append(example_block(styles,
        "Google holds approximately 90% of global search market share — not 40% or 60%, but "
        "90%. Facebook at its peak held similar dominance in social networking. Amazon "
        "in e-commerce. These are not markets where outcomes are proportional to quality; "
        "they are winner-take-most markets where small initial advantages compound into "
        "near-monopolies through network effects and data moats."
    ))

    story.append(S(styles, "h3", "Rent-Seeking"))
    story.append(S(styles, "body",
        "Competing to control existing value flows rather than create new value. Rent-seeking "
        "activities redirect resources from productive use toward redistribution — they enrich "
        "the rent-seeker at the expense of the broader system."
    ))
    story.append(example_block(styles,
        "Lobbyists who spend millions to shape regulations in ways that benefit their clients "
        "are pure rent-seekers: they create no new value; they simply redirect existing value "
        "flows toward their paymasters. Patent trolls (entities that accumulate patents not "
        "to innovate but to extract licensing fees) similarly extract without producing. "
        "Munger viewed rent-seeking as one of the most corrosive forces in any economy."
    ))

    # ── 5F: SYSTEMS THINKING ──
    story.append(S(styles, "h2", "F. Systems Thinking &amp; Cybernetics"))
    story.append(S(styles, "body",
        "Systems thinking is perhaps the newest discipline in Munger's latticework — and one of the "
        "most powerful. It provides tools for understanding how complex, interconnected systems "
        "behave in ways that cannot be predicted by examining their parts in isolation. Munger "
        "drew heavily on these ideas without always naming them explicitly."
    ))

    story.append(S(styles, "h3", "Emergence"))
    story.append(S(styles, "body",
        "Whole-system behavior is not obvious from inspecting the parts. Emergent properties "
        "arise from interactions between components — they cannot be reduced to any individual "
        "element. This is why reductionist analysis fails for complex systems."
    ))
    story.append(example_block(styles,
        "Traffic jams emerge from individual cars, none of which intends to create a jam. "
        "Markets emerge from individual buyers and sellers, none of whom creates the price. "
        "Consciousness emerges from neurons, none of which is conscious. Understanding that "
        "these phenomena are emergent — not designed, not attributable to any one actor — "
        "is essential for diagnosing and intervening in complex systems."
    ))

    story.append(S(styles, "h3", "Goodhart's Law"))
    story.append(S(styles, "body",
        "When a measure becomes a target, it ceases to be a good measure. As soon as "
        "any performance metric is used to evaluate and reward behavior, rational actors "
        "begin optimizing the metric rather than the underlying goal the metric was "
        "designed to approximate."
    ))
    story.append(example_block(styles,
        "Wells Fargo's cross-selling metric (accounts per customer) was designed to measure "
        "customer engagement — but became a target with massive financial incentives, leading "
        "employees to open fraudulent accounts to hit the number. Schools 'teaching to the "
        "test' produce students who score well on standardized tests but lack deep understanding. "
        "GDP as a measure of wellbeing: once governments optimize for GDP growth, they can "
        "produce growth that increases GDP while decreasing actual human welfare."
    ))

    story.append(S(styles, "h3", "Campbell's Law"))
    story.append(S(styles, "body",
        "An extension and formalization of Goodhart's Law: 'The more any quantitative social "
        "indicator is used for social decision-making, the more subject it will be to corruption "
        "pressures and the more apt it will be to distort and corrupt the social processes it "
        "is intended to monitor.' Metrics used for control become corrupted over time."
    ))

    story.append(S(styles, "h3", "Feedback Delay"))
    story.append(S(styles, "body",
        "By the time the signal appears, the cause is buried. In complex systems, there is "
        "often a significant delay between an action and its visible consequences. This "
        "mismatch makes learning from feedback extremely difficult and often causes "
        "overcorrection or undercorrection."
    ))
    story.append(example_block(styles,
        "Climate change: CO2 emissions today cause warming decades later because of the "
        "ocean's heat absorption capacity. By the time consequences are fully visible, the "
        "cause is decades in the past. Drug addiction similarly — the behavioral and "
        "neurological effects appear long after the habit forms, making the link less "
        "obvious to the person experiencing it."
    ))

    story.append(S(styles, "h3", "Cascades"))
    story.append(S(styles, "body",
        "Small triggers propagate massively through connected systems. In tightly coupled "
        "networks, a failure at one node can propagate to adjacent nodes faster than "
        "corrective action can be taken, producing system-wide collapse."
    ))
    story.append(example_block(styles,
        "The 2008 financial crisis: subprime mortgage defaults triggered losses in "
        "mortgage-backed securities, which triggered margin calls at investment banks, "
        "which triggered a credit freeze, which triggered a global recession. No single "
        "actor caused the crisis; the cascade was the crisis. The entire system was "
        "coupled tightly enough that a relatively small initial shock propagated to every corner."
    ))

    story.append(S(styles, "h3", "Pathological Coupling"))
    story.append(S(styles, "body",
        "Tightly coupled systems fail catastrophically. When components are so interdependent "
        "that there is no slack, no buffer, no alternative path, a failure anywhere "
        "propagates everywhere instantly."
    ))
    story.append(example_block(styles,
        "The 2008 bank system failure: institutions were so interconnected through derivatives "
        "that no major bank could fail without threatening all others. The COVID-era semiconductor "
        "shortage: just-in-time global supply chains had eliminated all redundancy; a factory "
        "closure in Malaysia idled car plants in Germany. Tight coupling maximizes efficiency "
        "in calm conditions and maximizes fragility under stress."
    ))

    story.append(S(styles, "h3", "Slack and Redundancy"))
    story.append(S(styles, "body",
        "Apparent inefficiency preserves resilience. Redundant systems look wasteful in "
        "normal conditions — a backup generator that never runs, an ICU bed that sits "
        "empty, a spare part that gathers dust. But under stress, that slack is what "
        "prevents systemic failure."
    ))
    story.append(example_block(styles,
        "Hospitals that had maintained ICU slack before 2020 handled COVID patient surges "
        "without collapsing; those that had optimized for maximum utilization went into "
        "crisis immediately. Airlines that keep spare planes available recover from "
        "mechanical failures faster. Munger kept large cash reserves at Berkshire — "
        "'dry powder' — specifically to take advantage of crisis opportunities."
    ))

    story.append(S(styles, "h3", "Optionality"))
    story.append(S(styles, "body",
        "Preserving future choices has real, quantifiable value under uncertainty. An "
        "option is the right, but not the obligation, to act. Options become more "
        "valuable when uncertainty is high — which is almost always the case in "
        "genuinely important decisions."
    ))
    story.append(example_block(styles,
        "Jeff Bezos building AWS as an internal infrastructure project gave Amazon an "
        "option to become a cloud computing company — which it eventually exercised, "
        "creating a business now worth more than the entire retail operation. Munger "
        "holding cash at Berkshire Hathaway preserved the option to make large "
        "acquisitions when opportunities appeared during market dislocations."
    ))

    story.append(S(styles, "h3", "Black Swans and Tail Exposure"))
    story.append(S(styles, "body",
        "Sensitivity to rare, extreme events that models typically ignore. Nassim Taleb "
        "coined this term to describe events that are: outside normal expectations, "
        "carry extreme impact, and are retrospectively rationalized as predictable. "
        "Most models are calibrated on historical data that does not contain the "
        "relevant tail events."
    ))
    story.append(example_block(styles,
        "Long-Term Capital Management (LTCM): a hedge fund run by two Nobel Prize-winning "
        "economists and a team of PhDs. Their mathematical models were extremely sophisticated "
        "but implicitly assumed tail risk was negligible. In 1998, a Russian debt default "
        "triggered exactly the kind of multi-correlated extreme event the models said "
        "was essentially impossible. LTCM lost $4.6 billion and required a Federal Reserve-"
        "coordinated bailout to prevent broader financial contagion."
    ))

    story.append(S(styles, "h3", "Suboptimization"))
    story.append(S(styles, "body",
        "Optimizing one component can damage the whole. When a subsystem is optimized "
        "for its own performance metric without regard to its effect on the larger "
        "system, overall performance often decreases even as the component's measured "
        "performance improves."
    ))
    story.append(example_block(styles,
        "Cutting R&amp;D to boost quarterly earnings improves the earnings metric while "
        "destroying future earning capacity. A runner who over-trains one muscle group "
        "for speed may develop imbalances that cause injury. A manufacturer who "
        "reduces component quality to cut costs improves unit margin but destroys "
        "brand reputation and long-term revenue."
    ))

    story.append(S(styles, "h3", "Meta-Rationality"))
    story.append(S(styles, "body",
        "The highest-order skill: knowing which model to apply to which problem. "
        "It is not enough to have many models — you must know when each one applies, "
        "when its assumptions break down, and when to switch frameworks. This is "
        "Munger's actual competitive advantage — not the models themselves, but the "
        "judgment about when to use them."
    ))
    story.append(quote_box(styles,
        "I have no use for people who won't apply the right framework."
        " — Charlie Munger"
    ))

    story.append(S(styles, "h3", "OODA Loop"))
    story.append(S(styles, "body",
        "Observe, Orient, Decide, Act — a decision cycle from military strategy developed "
        "by fighter pilot and strategist John Boyd. The key insight: faster iteration beats "
        "brute force. The side that cycles through OODA faster gains an overwhelming "
        "advantage because the opponent is always reacting to a reality that has already changed."
    ))
    story.append(example_block(styles,
        "Tesla vs. traditional automakers: Tesla deploys software updates to its entire "
        "fleet overnight, iterating on features, performance, and safety at a pace "
        "traditional car manufacturers — with 3-5 year product development cycles — "
        "cannot match. Tesla's OODA loop runs in weeks; competitors' run in years. "
        "The competitive advantage is not any individual feature, but the iteration speed."
    ))

    # ── 5G: THINKING TOOLS (was 4F) ──
    story.append(S(styles, "h2", "G. Essential Thinking Tools"))

    story.append(S(styles, "h3", "Inversion — Think Backwards"))
    story.append(S(styles, "body",
        "Instead of asking 'How do I succeed?', ask 'What would guarantee failure?' Then avoid "
        "those things. Inversion is one of Munger's most frequently applied tools. It works "
        "because it is easier to identify the causes of failure than the conditions for success, "
        "and because avoiding catastrophic errors is more reliably achievable than engineering "
        "brilliant successes."
    ))
    story.append(S(styles, "body",
        "<b>Origin:</b> The German mathematician Carl Jacobi — 'Man muss immer umkehren' — "
        "Invert, always invert. Jacobi used inversion as a systematic technique for solving "
        "difficult mathematical problems. Munger borrowed and generalized the idea to all "
        "domains of decision-making."
    ))
    story.append(quote_box(styles,
        "Invert, always invert. Tell me where I'm going to die, and I'll never go there."
        " — Charlie Munger (paraphrasing Jacobi)"
    ))
    story.append(S(styles, "body",
        "Warren Buffett's two rules of investing are pure inversion: <b>Rule #1: Don't lose "
        "money. Rule #2: Don't forget Rule #1.</b> Rather than seeking maximum gains, focus "
        "on eliminating catastrophic losses. The gains take care of themselves."
    ))
    story.append(S(styles, "body",
        "Munger's inversion on life: 'Instead of looking for success, make a list of how "
        "to fail — through sloth, envy, resentment, self-pity, entitlement, all the mental "
        "habits of self-defeat. Avoid these qualities and you will succeed.'"
    ))
    story.append(S(styles, "body",
        "<b>Application practice:</b> Before any major decision, spend 10 minutes writing down "
        "every way it could fail. Then design specifically to prevent those failure modes. "
        "This technique is far more productive than trying to optimize for success, "
        "because failure modes are usually concrete and preventable."
    ))
    story.append(example_block(styles,
        "When designing a product, rather than asking 'What features will make users love this?', "
        "ask 'What would make users hate this and never return?' The answers are usually more "
        "concrete: slow load times, confusing navigation, hidden fees, poor customer service, "
        "unreliability. Eliminating these failure modes is both more tractable and more "
        "impactful than trying to optimize for delight."
    ))

    story.append(S(styles, "h3", "Circle of Competence"))
    story.append(S(styles, "body",
        "Everyone has areas where they genuinely understand cause and effect — where their mental "
        "models are accurate and their judgment reliable. This is their circle of competence. "
        "Outside this circle, their models are approximate at best and dangerously wrong at worst. "
        "Munger's rule: know where your circle ends, and be extremely cautious outside it."
    ))
    story.append(example_block(styles,
        "For the first 15 years of his investing career, Warren Buffett would not invest in "
        "technology companies — including Microsoft, despite being close friends with Bill Gates. "
        "His reason: he did not understand the competitive dynamics of the tech industry well "
        "enough to know whether a technology business would be worth more or less in ten years. "
        "This discipline of restraint allowed Buffett to avoid the dot-com crash of 2000-2002."
    ))

    story.append(S(styles, "h3", "First Principles Thinking"))
    story.append(S(styles, "body",
        "Rather than reasoning by analogy ('This is how it has always been done'), first principles "
        "thinking breaks a problem down to its fundamental, unchallengeable truths, then rebuilds "
        "from scratch. It is slow and cognitively expensive, but it produces genuinely new solutions "
        "rather than incremental improvements on existing approaches."
    ))
    story.append(example_block(styles,
        "When Elon Musk was considering whether SpaceX was financially viable, he confronted the "
        "dominant assumption that rocket launches cost $65 million because that was the market rate. "
        "Using first principles, he asked: what do the raw materials for a rocket actually cost? "
        "His analysis found approximately 2% of the retail launch price. SpaceX rebuilt from "
        "first principles and now launches for approximately $2,700 per kilogram, versus $54,500/kg "
        "for the Space Shuttle."
    ))

    story.append(S(styles, "h3", "Occam's Razor"))
    story.append(S(styles, "body",
        "The simplest explanation that is consistent with all the evidence is usually correct. "
        "Munger applied this as a check against over-engineering explanations: before accepting "
        "a complex theory, ask whether a simpler one fits the facts equally well."
    ))

    story.append(S(styles, "h3", "Falsifiability (Karl Popper)"))
    story.append(S(styles, "body",
        "A hypothesis is only scientifically meaningful if it can, in principle, be proven wrong. "
        "A theory that explains everything, regardless of what happens, explains nothing. "
        "Munger applied this to investment theses, business strategies, and theories about the "
        "world: always ask, 'What evidence would change my mind?'"
    ))

    story.append(Spacer(1, 0.15 * inch))
    story.append(takeaway_box(styles, [
        "Mathematics: compound interest, expected value, and power laws are the most important quantitative tools.",
        "Physics: second-order thinking and feedback loops prevent policy and strategy errors.",
        "Biology: the Red Queen, fitness landscape, and evolutionary mismatch explain competitive dynamics.",
        "Psychology: the 25 tendencies plus narrative fallacy, halo effect, and identity-protective cognition.",
        "Economics: principal-agent, moral hazard, and adverse selection explain most institutional failures.",
        "Systems: Goodhart's Law, cascades, optionality, and tail risk are essential for complex environments.",
        "Thinking tools: inversion (with its Jacobi origin) is the single most deployable daily practice.",
    ]))
    story.append(Spacer(1, 0.2 * inch))
    return story


# ──────────────────────────────────────────────────────────────────────────────
# SECTION 6 (NEW): DECISION FRAMEWORK
# ──────────────────────────────────────────────────────────────────────────────

def build_section6_framework(styles):
    story = []
    story.append(S(styles, "h1", "6. The Multidisciplinary Decision Framework — A Step-by-Step Method"))
    story.append(hr())

    story.append(S(styles, "body",
        "The latticework is only valuable when applied. This section presents a practical "
        "three-step framework for using mental models in real decisions — taking Munger's "
        "philosophy from inspiration to executable process."
    ))

    story.append(S(styles, "h2", "Step 1 — Define the Problem Precisely"))
    story.append(S(styles, "body",
        "Before reaching for any model, state the problem with precision. Vague problems "
        "produce vague analysis. A well-formed question constrains which models are relevant "
        "and what a good answer looks like."
    ))
    story.append(S(styles, "body",
        "<b>Example question:</b> 'Should we invest in Company X?' becomes 'Does Company X "
        "have a durable competitive advantage, a capable and honest management team, "
        "a reasonable valuation, and does this investment represent our best use of capital "
        "relative to alternatives?'"
    ))

    story.append(S(styles, "h2", "Step 2 — Apply Models Sequentially Across Disciplines"))
    story.append(S(styles, "body",
        "Work through the major disciplines systematically, asking what each discipline's "
        "key models reveal about the problem. The goal is not to apply every model — it "
        "is to apply the most relevant models from each major discipline."
    ))

    fw_headers = ["Discipline", "Model Applied", "Question Asked"]
    fw_rows = [
        ["Economics", "Competitive moats", "Does the business have pricing power and durable advantages?"],
        ["Mathematics", "Expected value", "What is the expected return across probability-weighted outcomes?"],
        ["Psychology", "Overconfidence", "Are investors or management exhibiting overconfidence bias?"],
        ["Biology", "Adaptation", "Is the company adaptable to a changing competitive environment?"],
        ["Physics", "Momentum / Inertia", "Does it have operational momentum, or institutional inertia?"],
        ["Systems", "Feedback loops", "Does it have self-reinforcing advantages (a flywheel)?"],
        ["Psychology", "Incentives", "Are management incentives aligned with long-term shareholder value?"],
        ["Economics", "Opportunity cost", "Is there a better use for this capital elsewhere?"],
    ]
    story.append(build_data_table(styles, fw_headers, fw_rows,
        col_widths=[1.3*inch, 1.7*inch, 3.5*inch]))
    story.append(Spacer(1, 0.12 * inch))

    story.append(S(styles, "h2", "Step 3 — Look for Model Convergence (The Lollapalooza Signal)"))
    story.append(S(styles, "body",
        "When multiple models point in the same direction, confidence should increase. "
        "When models conflict, it signals genuine uncertainty — which is itself valuable "
        "information, because it tells you to investigate further before deciding."
    ))
    story.append(S(styles, "body",
        "<b>The 'fat pitch' signal:</b> Strong incentives + network effects + compounding growth "
        "+ wide moat + great culture + attractive valuation + management integrity = a rare "
        "convergence across all major disciplines. Munger called these 'fat pitches' — "
        "situations where all the relevant models align. Swing hard when you see them; "
        "wait patiently for everything else."
    ))
    story.append(S(styles, "body",
        "<b>The conflict signal:</b> If the economics look excellent but the psychology models "
        "reveal overconfidence and narrative fallacy in management's projections, that conflict "
        "is a warning. Do not paper over model conflicts with selective attention — "
        "they usually indicate something important is being missed."
    ))

    story.append(Spacer(1, 0.15 * inch))
    story.append(takeaway_box(styles, [
        "Define the problem precisely before reaching for models — vague questions produce vague analysis.",
        "Work through major disciplines systematically; each reveals a different dimension.",
        "Model convergence is a high-confidence signal. Model conflict is a warning to investigate deeper.",
        "The fat pitch: rare, obvious convergence across all disciplines. Swing hard; wait for everything else.",
    ]))
    story.append(Spacer(1, 0.2 * inch))
    return story


# ──────────────────────────────────────────────────────────────────────────────
# SECTION 7 (NEW): CHECKLIST METHOD
# ──────────────────────────────────────────────────────────────────────────────

def build_section7_checklist(styles):
    story = []
    story.append(S(styles, "h1", "7. The Checklist Method — Munger's Tool for Avoiding Error"))
    story.append(hr())

    story.append(S(styles, "body",
        "Munger avoids mistakes using mental checklists — a practice directly borrowed from "
        "aviation, where checklists prevent crashes by ensuring no critical step is omitted "
        "under pressure. The checklist is not a creativity tool; it is an error-avoidance "
        "tool. Its purpose is to ensure you do not forget to ask an important question "
        "when the stakes are high."
    ))
    story.append(quote_box(styles,
        "It is remarkable how much long-term advantage people like us have gotten by trying "
        "to be consistently not stupid, instead of trying to be very intelligent."
        " — Charlie Munger"
    ))

    story.append(S(styles, "h2", "The Core Investing Checklist"))
    story.append(S(styles, "body",
        "Before any significant investment decision, work through this checklist. "
        "The goal is not to find reasons to invest — it is to find reasons to pass. "
        "If you cannot answer each question satisfactorily, you do not have sufficient "
        "understanding to make the decision."
    ))

    inv_headers = ["Mental Model", "Checklist Question"]
    inv_rows = [
        ["Incentives", "Are management incentives genuinely aligned with long-term shareholder value?"],
        ["Circle of Competence", "Do I truly understand this business model and its competitive dynamics?"],
        ["Moat / Competition", "Is there a durable competitive advantage that will persist for 10+ years?"],
        ["Psychology (Self)", "Am I being influenced by overconfidence, narrative fallacy, or affect heuristic right now?"],
        ["Mathematics", "What is the expected value? Is the price right given the range of outcomes?"],
        ["Opportunity Cost", "Is there a better place for this capital? What am I giving up?"],
        ["Inversion", "How could this investment lose me 50% of my capital? How probable is that?"],
        ["Second-Order Effects", "What happens to this business in 5 years if key assumptions change?"],
        ["Principal-Agent", "Are the people managing this company acting in my interest or theirs?"],
        ["Feedback Loops", "Does this business have self-reinforcing advantages — a flywheel?"],
    ]
    story.append(build_data_table(styles, inv_headers, inv_rows,
        col_widths=[1.9*inch, 4.6*inch]))
    story.append(Spacer(1, 0.12 * inch))

    story.append(S(styles, "h2", "The Core Life Decision Checklist"))
    story.append(S(styles, "body",
        "The same checklist approach applies to major life decisions: career moves, "
        "partnerships, significant purchases, location choices. High-stakes decisions "
        "deserve systematic analysis, not just intuition."
    ))

    life_headers = ["Mental Model", "Checklist Question"]
    life_rows = [
        ["Inversion", "What is the worst realistic outcome? How do I prevent it?"],
        ["Incentives", "What incentives are driving each party involved in this decision?"],
        ["Social Proof", "Am I following the crowd without independent reasoning?"],
        ["Opportunity Cost", "What am I giving up by choosing this path over the alternatives?"],
        ["Circle of Competence", "Am I operating within my genuine knowledge and skill area?"],
        ["Second-Order Effects", "What are the downstream consequences 2-5 years from now?"],
        ["Reversibility", "Is this decision reversible? If not, am I applying extra caution?"],
        ["Compounding", "Does this choice compound positively over time, or does it decay?"],
    ]
    story.append(build_data_table(styles, life_headers, life_rows,
        col_widths=[1.9*inch, 4.6*inch]))
    story.append(Spacer(1, 0.12 * inch))

    story.append(S(styles, "h2", "Why Checklists Work"))
    story.append(S(styles, "body",
        "Atul Gawande's research on surgical checklists — documented in <i>The Checklist "
        "Manifesto</i> — found that a simple 19-item pre-surgery checklist reduced major "
        "complications by 36% and deaths by 47% across hospitals in eight countries. "
        "The errors it prevented were not obscure or difficult — they were things "
        "the surgeons already knew but failed to do under the time pressure and "
        "cognitive load of an operating room. The same dynamic applies to business "
        "and investment decisions: the errors are usually not failures of intelligence "
        "but failures of attention under pressure."
    ))

    story.append(Spacer(1, 0.15 * inch))
    story.append(takeaway_box(styles, [
        "Checklists prevent errors of omission — important questions you know to ask but forget to ask under pressure.",
        "The goal is to find reasons to pass, not reasons to proceed. If you can't answer a question, you're not ready.",
        "Munger's edge: trying to be consistently not stupid is more reliable than trying to be brilliant.",
        "Apply the checklist to life decisions as rigorously as investment decisions.",
    ]))
    story.append(Spacer(1, 0.2 * inch))
    return story


# ──────────────────────────────────────────────────────────────────────────────
# SECTION 8 (was 5): PABRAI EXTENSIONS
# ──────────────────────────────────────────────────────────────────────────────

def build_section8(styles):
    story = []
    story.append(S(styles, "h1", "8. The Mohnish Pabrai Extensions — Building a Personal Latticework"))
    story.append(hr())

    story.append(S(styles, "body",
        "Mohnish Pabrai — founder of Pabrai Investment Funds and author of <i>The Dhandho Investor</i> "
        "— is perhaps the most devoted and articulate student of Charlie Munger's framework. In a landmark "
        "talk at South by Southwest (SXSW), Pabrai extended Munger's framework with twelve additional "
        "mental models of his own, drawing on the Upanishads, game theory, and his own experience "
        "as an entrepreneur and investor."
    ))

    extensions = [
        (
            "1. Truth on a Log Scale — The Power of Radical Honesty",
            "Most people think of honesty as binary: you either lie or you don't. Pabrai argues "
            "that honesty operates on a logarithmic scale. Eliminating small, habitual dishonesty "
            "— white lies, exaggerations, diplomatic evasions — builds trust at an exponential rate. "
            "Costco's pricing policy (never marking up products more than 14%) is radical honesty "
            "in commercial form. Customers know they will never be price-gouged; this single "
            "policy generates a level of trust that would cost billions in advertising to replicate."
        ),
        (
            "2. Your Deepest Desire is Your Destiny",
            "From the ancient Brihadaranyaka Upanishad: 'As is your desire, so is your will. As "
            "is your will, so is your deed. As is your deed, so is your destiny.' Pabrai interprets "
            "this as one of the most powerful mental models for personal development: identify what "
            "you truly want — not what you think you should want — and the will, deeds, and destiny "
            "will follow from that clarity. Most people lack not ability but clarity of desire."
        ),
        (
            "3. Belief Before Capability",
            "Virtually every great achiever — from Muhammad Ali to Elon Musk to Steve Jobs — "
            "believed they could do something long before they had the capability to do it. "
            "Pabrai calls this the 'fake it till you make it' model, but in its deeper form: "
            "the belief is not fake — it is a genuine conviction that precedes and enables "
            "the development of the capability. Ali repeatedly declared he was 'The Greatest' "
            "before he had the record to prove it; the declaration was part of how he became it."
        ),
        (
            "4. Asymmetric Bets — Heads I Win, Tails I Don't Lose Much",
            "The highest-quality decisions are those where the downside is strictly bounded "
            "and the upside is potentially unlimited. Pabrai calls this the 'Dhandho' approach "
            "(from Gujarati: 'endeavors that create wealth with minimal risk'). The goal is not "
            "to eliminate risk but to configure decisions so that bad outcomes are recoverable "
            "and good outcomes are transformative. "
            "EXAMPLE: Starting a side business while keeping your job is an asymmetric bet: "
            "downside is limited to your time investment; upside is potentially unlimited."
        ),
        (
            "5. The 168-Hour Week",
            "There are 168 hours in a week. A full-time employer claims 40 of them. That leaves "
            "128 hours — more than three times as much time as your employer gets. Pabrai argues "
            "that most transformative businesses, skills, and careers are built in those 128 hours. "
            "EXAMPLE: Jeff Bezos worked at D.E. Shaw while writing the business plan for Amazon on "
            "evenings and weekends. Warren Buffett built the Buffett Partnership while still "
            "employed at Buffett-Falk & Company."
        ),
        (
            "6. Be a Shameless Cloner",
            "Pabrai is explicit: the fastest path to excellence is to find the best in the world "
            "at what you want to do, study them obsessively, and copy what works. "
            "EXAMPLE: Sam Walton openly studied every competitor he could find and borrowed "
            "relentlessly from the best ideas. Microsoft's early success came largely from "
            "cloning: MS-DOS was based on QDOS; Excel was modeled on Lotus 1-2-3; "
            "Windows was inspired by the Apple Macintosh GUI."
        ),
        (
            "7. Curate Your Social Circle Ruthlessly",
            "Pabrai argues that the people you spend time with are among the most powerful "
            "determinants of your thinking, your standards, and your trajectory. He uses the "
            "term 'yo-yos' for people who pull you down and advocates for deliberately building "
            "relationships with people who are better than you at what matters most. "
            "EXAMPLE: Munger and Buffett each credit the other as a profound intellectual "
            "catalyst — the relationship raised both of their thinking."
        ),
        (
            "8. Incentives Are Superpowers",
            "Pabrai extends Munger's incentive model: incentives are not just important — "
            "they are the single most powerful lever available to a leader or designer. "
            "Getting incentives right can substitute for talent, management, and strategy. "
            "Getting them wrong will corrupt all three. "
            "EXAMPLE: Costco's incentive structure, which includes above-market wages and "
            "generous benefits, produces employee retention and customer service levels that "
            "would be impossible to mandate through supervision."
        ),
        (
            "9. Extreme Market Segmentation",
            "One of the most common entrepreneurial errors is targeting a large, diffuse market "
            "and hoping to capture 1-2% of it. Pabrai argues for the exact opposite: find a "
            "narrow, specific segment and aim to own 70-80% of it. "
            "EXAMPLE: When Amazon launched, it didn't target 'the retail market' — it targeted "
            "'books sold online to early internet users.' Dominant command of that niche built "
            "the infrastructure and trust that then expanded into adjacent categories."
        ),
        (
            "10. Listen Mode — Your Initial Idea Is Wrong",
            "Pabrai tells entrepreneurs: your initial product or business idea is almost certainly "
            "wrong. The question is not whether it's wrong, but how quickly you can find out "
            "through radical listening and customer feedback. The companies that succeed are "
            "rarely those with the best initial idea — they are the ones that iteratively "
            "improved in response to market signal."
        ),
        (
            "11. Introduce Randomness — Fight Confirmation Bias",
            "We naturally consume information that confirms what we already believe. Pabrai "
            "argues for deliberately introducing randomness into your information diet: read "
            "books you would not normally choose, listen to podcasts from people whose views "
            "differ from yours, study industries and disciplines adjacent to your own. "
            "EXAMPLE: Pabrai cites the Founders Podcast (David Senra) as a model — each "
            "episode profiles a different entrepreneur across wildly different industries, "
            "providing a randomized sample that bypasses confirmation bias."
        ),
        (
            "12. The Purpose of Business Is Service",
            "Pabrai's final and most philosophical extension: businesses that start with the "
            "explicit goal of getting rich usually don't. Businesses that start with a genuine "
            "focus on serving customers — creating real value for real people — tend to create "
            "durable wealth as a byproduct. "
            "EXAMPLE: Costco's co-founder Jim Sinegal was repeatedly pressured by analysts to "
            "raise prices and reduce employee benefits. He refused on principle. Costco's stock "
            "has massively outperformed the S&amp;P 500 since its 1985 IPO."
        ),
    ]

    for name, body in extensions:
        story.append(S(styles, "h3", name))
        story.append(S(styles, "body_sm", body))
        story.append(Spacer(1, 0.05 * inch))

    story.append(Spacer(1, 0.15 * inch))
    story.append(takeaway_box(styles, [
        "Radical honesty builds trust exponentially, not linearly.",
        "Desire precedes will, which precedes deed, which precedes destiny.",
        "Configure decisions asymmetrically: cap the downside, open the upside.",
        "The 128 hours outside your employer's claim are where transformation is built.",
        "Great outcomes require radical listening and willingness to abandon initial assumptions.",
    ]))
    story.append(Spacer(1, 0.2 * inch))
    return story


# ──────────────────────────────────────────────────────────────────────────────
# SECTION 9 (NEW): AI CASE STUDY
# ──────────────────────────────────────────────────────────────────────────────

def build_section9_ai(styles):
    story = []
    story.append(S(styles, "h1", "9. Applied Case Study — The AI Industry Through the Latticework"))
    story.append(hr())

    story.append(S(styles, "body",
        "The true test of any thinking framework is whether it generates useful, non-obvious "
        "insight when applied to a real-world problem. Here we apply the full latticework to "
        "one of the most consequential and contested questions of the current era."
    ))
    story.append(S(styles, "h2", "Question: Is the AI Boom a Sustainable Revolution or a Bubble?"))
    story.append(S(styles, "body",
        "Rather than relying on a single framework — economic analysis alone, or technology "
        "forecasting alone — we apply ten mental models from different disciplines to build "
        "a multi-dimensional picture."
    ))

    ai_headers = ["Model", "Discipline", "Insight"]
    ai_rows = [
        ["Scaling laws",
         "Physics / Math",
         "More compute produces better AI models, but returns are diminishing and costs are growing superlinearly. Physical constraints (energy, chip production) are real ceilings."],
        ["Network effects",
         "Economics",
         "Data moats and ecosystem lock-in strongly favor incumbents (Google, Microsoft, OpenAI). Being second in AI may mean being permanently second."],
        ["Evolutionary selection",
         "Biology",
         "Hundreds of AI startups exist; most will fail through the fitness landscape's brutal selection. A few will dominate; the fitness landscape will shift several times before stabilizing."],
        ["Hype cycle / Social proof",
         "Psychology",
         "The 2024-2025 AI excitement mirrors the 1999 internet boom in structure — but the underlying technology is more immediately deployable than early web tech was."],
        ["Principal-Agent / Moral hazard",
         "Economics",
         "VC-backed AI companies are burning capital at extraordinary rates to win market share. Many are optimizing for valuation (the agent's metric) rather than sustainable economics."],
        ["Compounding",
         "Mathematics",
         "AI capabilities are compounding — small improvements today have large effects in 5 years. Missing the compounding curve is catastrophic; riding it is transformative."],
        ["Critical mass / Tipping point",
         "Physics",
         "Some AI applications (coding assistants, search augmentation) have crossed the tipping point of utility. Others (autonomous vehicles, medical diagnosis) are still below it."],
        ["Regulatory capture",
         "Systems",
         "Incumbent AI companies are lobbying for AI regulations specifically designed to require compliance infrastructure that only large, well-capitalized companies can afford. Classic rent-seeking."],
        ["Energy constraints",
         "Physics",
         "AI data centers consume enormous and rapidly growing power. This is a hard physical constraint that will shape which AI architectures and applications are viable long-term."],
        ["Comparative advantage",
         "Economics",
         "Countries and companies will specialize: US (frontier models), Taiwan (advanced chips), China (applications and scale), EU (regulation and data governance). No single actor dominates all layers."],
    ]
    story.append(build_data_table(styles, ai_headers, ai_rows,
        col_widths=[1.3*inch, 1.3*inch, 3.9*inch]))
    story.append(Spacer(1, 0.15 * inch))

    story.append(S(styles, "h2", "The Latticework Synthesis"))
    story.append(S(styles, "body",
        "When we overlay these ten models, a coherent picture emerges that neither the "
        "bulls nor the bears fully capture:"
    ))
    story.append(quote_box(styles,
        "AI is neither pure bubble nor pure revolution. It is a genuine technological "
        "transition — analogous to electricity in the 1900s — where most current companies "
        "will fail but the underlying technology will fundamentally restructure the economy. "
        "The winners will be those with data moats, compute access, and distribution "
        "advantages — not those with the best algorithms alone. The current valuations "
        "reflect both genuine future value and significant narrative fallacy."
    ))
    story.append(S(styles, "body",
        "Notice what the latticework adds that single-lens analysis misses:"
    ))
    story.append(S(styles, "bullet", "&#8226;  The <b>economist</b> sees network effects and comparative advantage — "
        "incumbents win, but specialization will distribute gains globally."))
    story.append(S(styles, "bullet", "&#8226;  The <b>physicist</b> adds hard constraints — energy and compute costs "
        "will shape which applications are economically viable."))
    story.append(S(styles, "bullet", "&#8226;  The <b>biologist</b> adds selection — most current AI companies "
        "are doomed by evolutionary competition, regardless of technology quality."))
    story.append(S(styles, "bullet", "&#8226;  The <b>psychologist</b> adds hype correction — current excitement "
        "is partly genuine and partly social proof and narrative fallacy."))
    story.append(S(styles, "bullet", "&#8226;  The <b>systems thinker</b> adds regulatory capture — policy will "
        "be shaped to entrench today's winners, not optimize for society."))

    story.append(Spacer(1, 0.15 * inch))
    story.append(takeaway_box(styles, [
        "The latticework generates insights no single discipline can: the combination is non-additive.",
        "AI is a genuine technology transition, not just a bubble — but valuation expectations are narrative-inflated.",
        "Physical constraints (energy, chips), not just software, will determine the eventual winners.",
        "Most current AI companies will fail through evolutionary selection; incumbents with data moats are best positioned.",
        "This case study can be reapplied to any major industry question by substituting the relevant models.",
    ]))
    story.append(Spacer(1, 0.2 * inch))
    return story


# ──────────────────────────────────────────────────────────────────────────────
# SECTION 10 (NEW): MATHEMATICAL FORMALIZATION
# ──────────────────────────────────────────────────────────────────────────────

def build_section10_math(styles):
    story = []
    story.append(S(styles, "h1", "10. The Mathematical Formalization — What Munger Never Wrote Down"))
    story.append(hr())

    story.append(S(styles, "body",
        "Munger always described his framework in natural language and through examples. "
        "He never attempted to formalize it mathematically. This section offers a "
        "rigorous framing for readers who think in formal structures — it is not a "
        "replacement for the intuitive framework, but a complementary lens."
    ))

    story.append(S(styles, "h2", "The Latticework as a Knowledge Graph"))
    story.append(S(styles, "body",
        "The latticework can be expressed as a directed graph:"
    ))
    story.append(S(styles, "body",
        "<b>Insight = Graph(Mental Models)</b>"
    ))
    story.append(S(styles, "body",
        "Where: <b>Nodes</b> = individual mental models; "
        "<b>Edges</b> = interactions, reinforcements, and conflicts between models."
    ))
    story.append(S(styles, "body",
        "This structure resembles: knowledge graphs in AI systems; "
        "category theory in abstract mathematics (where the morphisms between objects matter "
        "as much as the objects themselves); and systems thinking in engineering "
        "(where feedback loops connect state variables)."
    ))

    story.append(S(styles, "h2", "Why Graph Density Matters"))
    story.append(S(styles, "body",
        "A single mental model is a node with no edges — a fact without context. "
        "It provides some information but no leverage. A latticework is a densely "
        "connected graph. When multiple models point at the same conclusion "
        "(edge convergence), confidence should be high. When models conflict "
        "(contradictory edges), that signals genuine uncertainty — which is itself "
        "valuable information. The practitioner who has only nodes (isolated facts) "
        "is less capable than one who has built the edges (relationships between models)."
    ))

    story.append(S(styles, "h2", "The \"Write Models as Equations\" Technique"))
    story.append(S(styles, "body",
        "Instead of just knowing the name of a model, write it as a relationship. "
        "This forces precision and reveals which variables actually matter. "
        "Vague models produce vague predictions; precise equations produce testable predictions."
    ))

    eq_rows = [
        ["Compounding", "V_t = V_0 x (1+r)^t", "Time and rate are the variables; patience and quality are the levers."],
        ["Expected Value", "EV = sum(p_i x x_i)", "Both probability AND magnitude matter; most analysis ignores magnitude."],
        ["Incentives", "Outcome ~ f(Incentives + Constraints + Feedback)", "Behavior is a function of the system, not individual intention."],
        ["Ecosystems", "Success = f(Producers, Consumer loyalty, Network density, Switching costs)", "Reveals which competitive dimensions are most load-bearing."],
        ["Compounding Knowledge", "K_t = K_0 x (1 + connections)^t", "Each new model multiplies value of existing models through connections."],
        ["Lollapalooza", "Effect = product(f_1, f_2, ..., f_n)", "Multiplicative, not additive — forces aligned multiply, not sum."],
    ]
    eq_headers = ["Model", "Equation / Relationship", "What It Reveals"]
    story.append(build_data_table(styles, eq_headers, eq_rows,
        col_widths=[1.4*inch, 2.1*inch, 3.0*inch]))
    story.append(Spacer(1, 0.12 * inch))

    story.append(S(styles, "h2", "Implications for Practice"))
    story.append(S(styles, "body",
        "The mathematical framing has several practical implications:"
    ))
    story.append(S(styles, "bullet", "&#8226;  <b>Model quality vs. model quantity:</b> A densely connected "
        "graph with 20 well-understood models is more powerful than a sparse graph with "
        "100 superficially known models. Build edges, not just nodes."))
    story.append(S(styles, "bullet", "&#8226;  <b>Conflict as information:</b> When models produce contradictory "
        "outputs, that contradiction carries information — it means the problem has genuine "
        "uncertainty, or that one of your models is mis-specified."))
    story.append(S(styles, "bullet", "&#8226;  <b>The update problem:</b> New information should update "
        "all connected models through the graph, not just the directly implicated one. "
        "Bayesian reasoning is the formal tool for this; the latticework provides the structure."))

    story.append(Spacer(1, 0.15 * inch))
    story.append(takeaway_box(styles, [
        "The latticework is a knowledge graph: nodes are models, edges are relationships and reinforcements.",
        "Graph density matters more than graph size — build connections between models, not just collections of them.",
        "Writing models as equations forces precision and reveals which variables are actually load-bearing.",
        "Model conflicts are information, not problems — they signal genuine uncertainty worth investigating.",
    ]))
    story.append(Spacer(1, 0.2 * inch))
    return story


# ──────────────────────────────────────────────────────────────────────────────
# SECTION 11 (was 6): PRACTICAL GUIDE (EXPANDED)
# ──────────────────────────────────────────────────────────────────────────────

def build_section11(styles):
    story = []
    story.append(S(styles, "h1", "11. How to Build Your Own Latticework — A Practical Guide"))
    story.append(hr())

    story.append(S(styles, "body",
        "Understanding mental models intellectually is valuable. But Munger's point was always "
        "practical: the models must become intuitive tools — reflexes of thought that activate "
        "automatically when you face a problem. Building that level of fluency requires "
        "deliberate, sustained practice. Here is a seven-step framework for doing it."
    ))

    steps = [
        (
            "Step 1: Master 1-2 Models Deeply Before Adding More",
            "The temptation is to collect as many models as possible as quickly as possible. "
            "Resist it. A model you understand superficially is a dangerous tool — it gives you "
            "the confidence of having a framework without the accuracy needed to apply it well. "
            "Start with the models most directly relevant to your current decisions: if you work "
            "in product development, master feedback loops and second-order thinking. If you "
            "invest, master expected value and competitive moats. Apply them until they become "
            "automatic before adding new ones."
        ),
        (
            "Step 2: Apply Each Model to Your Daily Decisions for 30 Days",
            "For each new model you acquire, spend 30 days explicitly applying it to every "
            "significant decision you face. If you are working with inversion, ask 'What would "
            "guarantee failure here?' before every major meeting, project, or purchase. If you "
            "are working with incentive-caused bias, ask 'What incentive structure is shaping "
            "the behavior I'm observing?' The 30-day practice builds the neural pathway from "
            "abstract understanding to automatic application."
        ),
        (
            "Step 3: Read Across Disciplines — Not Just Business Books",
            "Munger was explicit: reading only business books produces only business thinking. "
            "The most powerful mental models come from first principles, which are found in "
            "physics, biology, mathematics, history, philosophy, and psychology. Read Richard "
            "Feynman on physics; read Darwin on evolution; read Kahneman on psychology; read "
            "Thucydides on strategy and human nature. The cross-disciplinary pattern recognition "
            "that results is exactly what Munger means by 'latticework.'"
        ),
        (
            "Step 4: Keep a Decision Journal — Record Your Thinking, Review Outcomes",
            "The most reliable way to improve decision-making is to track your decisions, "
            "your reasoning at the time of decision, and the actual outcomes. Without this "
            "record, you will selectively remember your successes and rationalize your failures, "
            "making it impossible to learn from either. A decision journal forces honesty and "
            "creates a feedback loop that accelerates learning. Review your journal quarterly "
            "and ask: which models served me well? Which failed? Where were my reasoning errors?"
        ),
        (
            "Step 5: Find Your 'Slide 10' — The Core Insight",
            "Every great thinking framework has a central load-bearing insight — the idea that "
            "everything else flows from. For Munger, it was that multi-disciplinary thinking "
            "creates durable advantage. For Buffett, it was that intrinsic value and market "
            "price diverge, creating opportunity. For Pabrai, it was the asymmetric bet. "
            "Spend time identifying yours: what is the single most important idea in your "
            "domain? What insight, if truly internalized, would change everything else?"
        ),
        (
            "Step 6: Practice Inversion Daily",
            "For every plan you make, ask what could go wrong. For every strategy, ask what "
            "would make it fail. For every hire, ask what their failure mode looks like. "
            "Inversion is most valuable when practiced habitually — when it becomes a reflex "
            "rather than an occasional technique. Munger applied it to virtually everything: "
            "'What should I avoid doing if I want to have a miserable life?' is a far more "
            "tractable question than 'How do I have a happy life?' — and the answers are more "
            "concrete and actionable."
        ),
        (
            "Step 7: Build Your Circle of Competence Map",
            "Draw a map of your knowledge. In the center, mark the areas where you genuinely "
            "understand cause and effect at a deep, predictive level. In the middle ring, mark "
            "areas where you have working knowledge but significant gaps. In the outer ring, "
            "mark areas where you have only surface familiarity. Most importantly: be honest "
            "about the edges. The most dangerous zone is the boundary between the inner and "
            "middle rings — where you know enough to feel confident but not enough to be right."
        ),
    ]

    for title, body in steps:
        story.append(S(styles, "h3", title))
        story.append(S(styles, "body", body))

    # ── THE PRIORITY 100 LIST ──
    story.append(S(styles, "h2", "The Priority 100 List — Models to Master First"))
    story.append(S(styles, "body",
        "Munger said there are roughly 80-100 core models. The following list — organized "
        "by discipline — provides a structured curriculum for systematic model-building. "
        "Work through one discipline at a time, mastering the models before moving to the next."
    ))

    disciplines_models = [
        ("Mathematics & Statistics (20)",
         "Orders of magnitude, Ratios, Exponents & logarithms, Compounding, Optimization, "
         "Constraints, Convexity, Nonlinearity, Power laws, Fat tails, Expected value, "
         "Variance, Bayesian updating, Base rates, Regression to the mean, Sampling bias, "
         "Selection bias, Survivorship bias, Conditional probability, Simpson's paradox"),
        ("Physics & Engineering (15)",
         "Inertia, Momentum, Friction, Leverage, Critical mass, Activation energy, "
         "Bottlenecks, Conservation laws, Feedback loops, Equilibrium, Phase transition, "
         "Reliability & redundancy, Entropy, Scaling laws, Signal-to-noise ratio"),
        ("Biology & Ecology (15)",
         "Evolution, Adaptation, Fitness landscape, Coevolution, Ecosystems, Symbiosis, "
         "Red Queen effect, Homeostasis, Carrying capacity, Resource competition, "
         "Life-history tradeoffs, Honest signaling, Immunity, Modularity, Evolutionary mismatch"),
        ("Economics & Game Theory (20)",
         "Incentives, Incentive-caused bias, Opportunity cost, Comparative advantage, "
         "Supply & demand, Marginal analysis, Diminishing returns, Economies of scale, "
         "Switching costs, Network effects, Externalities, Principal-agent, Moral hazard, "
         "Adverse selection, Creative destruction, Winner-take-most, Rent-seeking, "
         "Tragedy of the commons, Real options, Auction dynamics"),
        ("Psychology & Cognition (20)",
         "Reward & punishment response, Liking bias, Disliking bias, Doubt avoidance, "
         "Inconsistency avoidance, Social proof, Loss aversion, Availability bias, "
         "Confirmation bias, Anchoring, Overconfidence, Dunning-Kruger, Narrative fallacy, "
         "Halo effect, Affect heuristic, Identity-protective cognition, Illusion of "
         "explanatory depth, Envy & jealousy, Reciprocation, Commitment bias"),
        ("Systems & Cybernetics (10)",
         "Emergence, Goodhart's Law, Feedback delay, Cascades, Pathological coupling, "
         "Slack & redundancy, Optionality, Suboptimization, Black swans, Meta-rationality"),
    ]

    for disc, models_text in disciplines_models:
        story.append(S(styles, "h3", disc))
        story.append(S(styles, "body_compact", models_text))

    story.append(S(styles, "h2", "Recommended Resources"))
    story.append(S(styles, "body",
        "Building a latticework is a lifelong project. The following are among the highest-"
        "value resources for each layer of the framework:"
    ))

    resources = [
        ("<b>Poor Charlie's Almanack</b> (Charlie Munger / Peter Kaufman, ed.)",
         "The primary source — Munger's speeches, talks, and letters. Dense, demanding, and "
         "transformative. Read it slowly."),
        ("<b>Seeking Wisdom: From Darwin to Munger</b> (Peter Bevelin)",
         "The best secondary source — more systematically organized than Munger's own writing. "
         "Ideal first stop after the USC speech."),
        ("<b>The Great Mental Models, Volumes 1-4</b> (Farnam Street / Shane Parrish)",
         "The most comprehensive contemporary treatment of mental models, organized by discipline. "
         "Munger-inspired and rigorously researched."),
        ("<b>Influence: The Psychology of Persuasion</b> (Robert Cialdini)",
         "The definitive guide to the psychology of compliance and persuasion. Directly maps "
         "to many of Munger's 25 tendencies."),
        ("<b>Thinking, Fast and Slow</b> (Daniel Kahneman)",
         "The academic foundation for behavioral economics and cognitive bias. Essential context "
         "for the psychology section of Munger's framework."),
        ("<b>The Dhandho Investor</b> (Mohnish Pabrai)",
         "Pabrai's framework for asymmetric investing — the clearest articulation of the "
         "'Heads I win, tails I don't lose much' model."),
        ("<b>Thinking in Systems</b> (Donella Meadows)",
         "The canonical introduction to systems thinking — covers emergence, feedback delays, "
         "Goodhart's Law, and stocks and flows. Essential for Section 5F."),
        ("<b>The Black Swan</b> (Nassim Taleb)",
         "The definitive treatment of tail risk, narrative fallacy, and the limits of "
         "historical models. Complements and extends the systems thinking section."),
    ]

    for title, desc in resources:
        story.append(S(styles, "h3", f"&#8226;  {title}"))
        story.append(S(styles, "body", desc))

    story.append(Spacer(1, 0.15 * inch))
    story.append(takeaway_box(styles, [
        "Master 1-2 models deeply before collecting more — superficial knowledge is dangerous.",
        "Apply each new model for 30 consecutive days to build the intuitive reflex.",
        "A decision journal is the fastest feedback loop available — use it.",
        "Read outside your field: physics, biology, history, and philosophy are where the best models originate.",
        "The Priority 100 List provides a complete curriculum: work through one discipline at a time.",
    ]))
    story.append(Spacer(1, 0.2 * inch))
    return story


# ──────────────────────────────────────────────────────────────────────────────
# SECTION 12 (was 7): CONCLUSION
# ──────────────────────────────────────────────────────────────────────────────

def build_section12(styles):
    story = []
    story.append(S(styles, "h1", "12. Conclusion — The Competitive Advantage of Clear Thinking"))
    story.append(hr())

    story.append(S(styles, "body",
        "Charlie Munger lived 99 years and spent virtually every one of them learning. He was a "
        "lawyer who became an investor, a generalist who outperformed specialists, a contrarian "
        "who was consistently right, and a teacher who demanded that his students actually change "
        "their behavior rather than merely nod at his ideas."
    ))
    story.append(S(styles, "body",
        "The latticework of mental models is not a checklist or a curriculum. It is a practice — "
        "a lifelong commitment to the idea that the world is genuinely complex, that no single "
        "lens is sufficient for understanding it, and that the work of building better thinking "
        "tools is never complete. Munger never stopped adding models, never stopped questioning "
        "his existing ones, and never stopped applying them to new situations."
    ))

    story.append(quote_box(styles,
        "I have known no wise person over a broad subject who didn't read all the time. "
        "None. Zero. You'd be amazed at how much Warren reads — and how much I read. "
        "My children laugh at me. They think I'm a book with a pair of legs sticking out."
        " — Charlie Munger"
    ))
    story.append(Spacer(1, 0.1 * inch))

    story.append(S(styles, "h2", "The Edge of the Generalist"))
    story.append(S(styles, "body",
        "We live in an age of extreme specialization. Educational systems are designed to produce "
        "specialists. Professional incentives reward depth over breadth. Career ladders are "
        "built within single disciplines. The result is a world populated by highly skilled "
        "people who see their domain with extraordinary clarity — and everything outside it "
        "through the distorting lens of their hammer."
    ))
    story.append(S(styles, "body",
        "In this environment, the person who has built a genuine latticework — who can think "
        "like a physicist about leverage, like a biologist about adaptation, like a "
        "psychologist about human incentives, and like an economist about opportunity cost "
        "— has a profound and growing competitive advantage. Not because they are smarter, "
        "but because they can see problems from more angles, generate more solutions, "
        "anticipate more second-order effects, and make fewer catastrophic errors."
    ))

    story.append(S(styles, "h2", "The Lollapalooza of a Life Well-Examined"))
    story.append(S(styles, "body",
        "Perhaps Munger's deepest insight is that the latticework is not just a professional "
        "tool — it is a framework for living. When you apply inversion to your relationships "
        "(What would make this friendship fail?), you find yourself investing in it more "
        "carefully. When you apply compound interest to your habits (What small daily practice "
        "would be transformative in ten years?), you find better uses for your time. When you "
        "apply expected value to your career decisions (What is the magnitude of the opportunity, "
        "not just its probability?), you find yourself taking better-calibrated risks."
    ))
    story.append(S(styles, "body",
        "The models cascade. Each one makes the others more powerful. The person who has "
        "internalized them — who applies them not as deliberate techniques but as natural "
        "reflexes of thought — achieves their own Lollapalooza: a compounding of clear "
        "thinking, good decisions, and well-lived experience that builds, year by year, "
        "into a life of extraordinary depth and impact."
    ))

    story.append(quote_box(styles,
        "It's not supposed to be easy. Anyone who finds it easy is stupid."
        " — Charlie Munger"
    ))
    story.append(Spacer(1, 0.1 * inch))

    story.append(S(styles, "body",
        "Munger was right: it is not easy. Building a real latticework requires years of "
        "disciplined reading, honest self-assessment, and the humility to change your mind "
        "when the evidence demands it. But the difficulty is precisely what makes it valuable. "
        "The tools that are hardest to build are also the hardest for others to replicate — "
        "and therefore the most durable source of advantage."
    ))
    story.append(S(styles, "body",
        "Start today. Pick one model. Take it seriously. Apply it for thirty days. Then add another."
    ))

    story.append(Spacer(1, 0.2 * inch))
    story.append(takeaway_box(styles, [
        "The latticework is a lifelong practice, not a checklist. It is never finished.",
        "In a world of specialists, the multi-disciplinary thinker has a durable structural advantage.",
        "The models compound — each one makes the others more powerful.",
        "Start simple: one model, applied seriously for thirty days, changes how you see the world.",
        "Munger's final word: read constantly, think carefully, stay humble, and avoid catastrophic errors.",
    ]))
    story.append(Spacer(1, 0.3 * inch))

    # Final attribution line
    story.append(hr(0.5, NAVY_MID))
    story.append(S(styles, "body",
        "<i>This document draws on Charlie Munger's writings and speeches compiled in "
        "<b>Poor Charlie's Almanack</b> (ed. Peter Kaufman), Mohnish Pabrai's SXSW talk and "
        "<b>The Dhandho Investor</b>, Shane Parrish's Farnam Street blog and "
        "<b>The Great Mental Models</b> series, Peter Bevelin's <b>Seeking Wisdom</b>, "
        "Daniel Kahneman's <b>Thinking, Fast and Slow</b>, Nassim Taleb's <b>The Black Swan</b>, "
        "and Robert Cialdini's <b>Influence</b>.</i>"
    ))

    return story


# ──────────────────────────────────────────────────────────────────────────────
# PART II — HELPER STYLES & BUILDERS
# ──────────────────────────────────────────────────────────────────────────────

def _art_h1(text):
    """Bold navy article section header (Part II)."""
    return Paragraph(text, ParagraphStyle(
        "art_h1", fontName="Helvetica-Bold", fontSize=16, leading=22,
        textColor=HexColor("#0D1B2A"), spaceBefore=24, spaceAfter=8,
    ))


def _art_h2(text):
    """Navy-mid sub-header for article sections (Part II)."""
    return Paragraph(text, ParagraphStyle(
        "art_h2", fontName="Helvetica-Bold", fontSize=12, leading=17,
        textColor=HexColor("#1B3A5C"), spaceBefore=14, spaceAfter=6,
    ))


def _art_h3(text):
    """Blue-light sub-sub-header (Part II)."""
    return Paragraph(text, ParagraphStyle(
        "art_h3", fontName="Helvetica-Bold", fontSize=10.5, leading=15,
        textColor=HexColor("#2E6DA4"), spaceBefore=10, spaceAfter=4,
    ))


def _art_body(text, styles):
    """Justified body prose for the article chapter."""
    return Paragraph(_md_inline(text), styles["body"])


def _art_quote(text):
    """Styled quote box: light blue background, gold left border, navy right border."""
    para = Paragraph(f'<i>&#8220;{_md_inline(text)}&#8221;</i>',
                     ParagraphStyle("aq", fontName="Helvetica-Oblique", fontSize=10.5,
                                    leading=16, textColor=HexColor("#1B3A5C"),
                                    leftIndent=10, rightIndent=10))
    t = Table([[para]], colWidths=[6.5 * inch])
    t.setStyle(TableStyle([
        ("BACKGROUND",    (0, 0), (-1, -1), HexColor("#EAF0F6")),
        ("LEFTPADDING",   (0, 0), (-1, -1), 18),
        ("RIGHTPADDING",  (0, 0), (-1, -1), 18),
        ("TOPPADDING",    (0, 0), (-1, -1), 12),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 12),
        ("LINEBEFORE",    (0, 0), (0, -1), 4, HexColor("#C9A84C")),
        ("LINEAFTER",     (0, 0), (0, -1), 1, HexColor("#1B3A5C")),
    ]))
    return t


def _art_callout(label, text, styles):
    """Lightly shaded callout box for vivid stories — green-tinted, gold left border."""
    lbl = Paragraph(f'<b><font color="#0D1B2A">{label}</font></b>',
                    ParagraphStyle("cl", fontName="Helvetica-Bold", fontSize=9,
                                   leading=13, textColor=HexColor("#0D1B2A"), spaceAfter=3))
    bod = Paragraph(_md_inline(text), styles["body_sm"])
    t = Table([[lbl], [bod]], colWidths=[6.5 * inch])
    t.setStyle(TableStyle([
        ("BACKGROUND",    (0, 0), (-1, -1), HexColor("#F0F6EE")),
        ("LEFTPADDING",   (0, 0), (-1, -1), 14),
        ("RIGHTPADDING",  (0, 0), (-1, -1), 14),
        ("TOPPADDING",    (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
        ("LINEBEFORE",    (0, 0), (0, -1), 4, HexColor("#C9A84C")),
        ("BOX",           (0, 0), (-1, -1), 0.5, HexColor("#B8D4B8")),
    ]))
    return t


def _part2_divider(styles):
    """Full-width Part II divider page with navy background and gold accents."""
    story = []
    story.append(PageBreak())
    banner = Table(
        [
            [Paragraph("PART II", ParagraphStyle(
                "div_part", fontName="Helvetica-Bold", fontSize=13, leading=18,
                textColor=HexColor("#C9A84C"), alignment=TA_CENTER))],
            [Paragraph("Munger In His Own Words", ParagraphStyle(
                "div_title", fontName="Helvetica-Bold", fontSize=28, leading=36,
                textColor=HexColor("#FFFFFF"), alignment=TA_CENTER, spaceBefore=8))],
            [Paragraph("The Article", ParagraphStyle(
                "div_sub", fontName="Helvetica-Oblique", fontSize=16, leading=22,
                textColor=HexColor("#F0D080"), alignment=TA_CENTER, spaceBefore=6))],
            [Spacer(1, 0.3 * inch)],
            [Paragraph(
                "Eight polished sections drawing directly from Munger's 1994 USC speech, "
                "Mohnish Pabrai's SXSW talk, and cross-disciplinary research — "
                "presented as flowing magazine-style prose.",
                ParagraphStyle("div_desc", fontName="Helvetica-Oblique", fontSize=11,
                               leading=16, textColor=HexColor("#C9A84C"),
                               alignment=TA_CENTER, spaceBefore=6))],
        ],
        colWidths=[6.5 * inch],
    )
    banner.setStyle(TableStyle([
        ("BACKGROUND",    (0, 0), (-1, -1), HexColor("#0D1B2A")),
        ("TOPPADDING",    (0, 0), (-1, -1), 22),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 22),
        ("LEFTPADDING",   (0, 0), (-1, -1), 30),
        ("RIGHTPADDING",  (0, 0), (-1, -1), 30),
        ("LINEABOVE",     (0, 2), (-1, 2), 2, HexColor("#C9A84C")),
        ("LINEBELOW",     (0, 2), (-1, 2), 2, HexColor("#C9A84C")),
    ]))
    story.append(Spacer(1, 1.8 * inch))
    story.append(banner)
    story.append(PageBreak())
    return story


def _md_inline(text):
    """Convert markdown inline formatting to ReportLab XML tags."""
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"(?<!\*)\*(?!\*)(.+?)(?<!\*)\*(?!\*)", r"<i>\1</i>", text)
    text = text.replace(" -- ", " \u2014 ")
    text = text.replace("--", "\u2014")
    # Escape bare & that aren't already entities
    text = re.sub(r"&(?!(?:amp|lt|gt|quot|apos|#\d+|#x[0-9a-fA-F]+);)", "&amp;", text)
    return text


# ── Vivid story patterns (keywords that trigger callout boxes) ──
_CALLOUT_PATTERNS = re.compile(
    r"^(The FedEx|The Federal Express|The Washington Post|See.s Candies|"
    r"Bill Paley|CBS under|The Tupperware|CF Braun|Costco|Walmart|Sam Walton|"
    r"Ted Williams|The Slide|Marc Andreessen|IKEA|Gillette|Blockbuster|"
    r"Katharine Graham|The dot.com|The 2008)",
    re.IGNORECASE
)

# ── Munger quote patterns (first-person Munger, attributed) ──
_QUOTE_LEAD = re.compile(r'^"(.+)"$')


def _md_to_flowables_rich(md_text, styles, section_number, section_title):
    """Convert a markdown section into richly styled ReportLab flowables for Part II."""
    flowables = []
    lines = md_text.strip().split("\n")
    i = 0
    first_h1 = True

    while i < len(lines):
        line = lines[i].rstrip()

        # ── blank line ──
        if not line:
            i += 1
            continue

        # ── H1 (section title) ──
        if line.startswith("# ") and not line.startswith("## "):
            title_text = line[2:].strip()
            if first_h1:
                num_label = f"{section_number}."
                flowables.append(_art_h1(f"{num_label}  {title_text}"))
                flowables.append(hr())
                first_h1 = False
            else:
                flowables.append(_art_h2(title_text))
            i += 1
            continue

        # ── H2 ──
        if line.startswith("## "):
            flowables.append(_art_h2(line[3:].strip()))
            i += 1
            continue

        # ── H3 ──
        if line.startswith("### "):
            flowables.append(_art_h3(line[4:].strip()))
            i += 1
            continue

        # ── Blockquote → styled quote box ──
        if line.startswith("> "):
            quote_lines = []
            while i < len(lines) and lines[i].rstrip().startswith("> "):
                quote_lines.append(lines[i].rstrip()[2:])
                i += 1
            quote_text = " ".join(quote_lines).strip().strip('"').strip()
            flowables.append(_art_quote(quote_text))
            flowables.append(Spacer(1, 0.1 * inch))
            continue

        # ── Bullet / numbered list ──
        if line.startswith("- ") or line.startswith("* "):
            bullet_text = line[2:].strip()
            flowables.append(
                Paragraph(f"&#8226;  {_md_inline(bullet_text)}", styles["bullet"]))
            i += 1
            continue
        if re.match(r"^\d+\.\s", line):
            item_text = re.sub(r"^\d+\.\s*", "", line).strip()
            flowables.append(
                Paragraph(f"&#8226;  {_md_inline(item_text)}", styles["bullet"]))
            i += 1
            continue

        # ── Regular paragraph ──
        para_lines = []
        while i < len(lines):
            l = lines[i].rstrip()
            if (not l or l.startswith("#") or l.startswith("> ")
                    or l.startswith("- ") or l.startswith("* ")
                    or re.match(r"^\d+\.\s", l)):
                break
            para_lines.append(l)
            i += 1

        if not para_lines:
            continue

        para_text = " ".join(para_lines).strip()

        # Decide whether this paragraph deserves a callout box
        if _CALLOUT_PATTERNS.match(para_text) and len(para_text) > 200:
            # Use first sentence as the label, rest as body
            first_dot = para_text.find(". ")
            if first_dot > 0 and first_dot < 120:
                label = para_text[:first_dot + 1].strip()
                body = para_text[first_dot + 2:].strip()
            else:
                label = "CASE IN POINT"
                body = para_text
            flowables.append(_art_callout(label, body, styles))
            flowables.append(Spacer(1, 0.1 * inch))
        else:
            flowables.append(_art_body(para_text, styles))

    return flowables


# Callout labels for specific vivid stories per section
_SECTION_CALLOUTS = {
    1: [
        ("Washington Post", "THE WASHINGTON POST — AUTUMN 1973"),
        ("Bill Paley", "THE CBS COCOON"),
    ],
    2: [
        ("Tupperware", "THE TUPPERWARE LOLLAPALOOZA"),
    ],
    3: [
        ("CF Braun", "CF BRAUN ENGINEERING — FIVE W'S"),
        ("Saturday Evening Post", "ECOLOGICAL NARROWING IN PRINT MEDIA"),
        ("Buffett's engineers", "THE TEXTILE LOOM PROBLEM"),
    ],
    4: [
        ("Federal Express", "THE FEDEX PAY STRUCTURE"),
        ("Bill Paley", "CBS AND THE INFORMATION COCOON"),
    ],
    5: [
        ("Washington Post", "THE WASHINGTON POST INVESTMENT — 1973"),
        ("See's Candies", "SEE'S CANDIES — THE TURNING POINT"),
    ],
    6: [
        ("Costco", "THE COSTCO FLYWHEEL"),
        ("Sam Walton", "WALMART'S PALOOKAS STRATEGY"),
        ("dot-com", "THE DOT-COM LOLLAPALOOZA"),
    ],
    7: [
        ("168 hours", "THE 168-HOUR WEEK"),
        ("Slide 10", "THE SLIDE 10 PIVOT"),
    ],
    8: [],
}


def build_usc_chapter(styles):
    """Build Part II — Munger In His Own Words — from the 8 final_section_*.md files."""
    story = []

    # ── Part II Divider Page ──
    story.extend(_part2_divider(styles))

    section_dir = os.path.join(_HERE, "sections")  # final_section_*.md live here

    section_titles = [
        "The Man Who Read Everything",
        "The Latticework — What It Is and Why It Matters",
        "The Mental Disciplines — Building the Toolkit",
        "The Psychology of Human Misjudgment",
        "The Investing Mind — How Munger Actually Uses Mental Models",
        "The Lollapalooza Effect — When Models Cascade",
        "Mohnish Pabrai's Extensions — A Modern Latticework",
        "Building Your Own Latticework — A Practical Guide",
    ]

    for idx in range(1, 9):
        # Try final_section first, fall back to draft_section
        filepath = os.path.join(section_dir, f"final_section_{idx}.md")
        if not os.path.exists(filepath):
            filepath = os.path.join(section_dir, f"draft_section_{idx}.md")
        if not os.path.exists(filepath):
            story.append(S(styles, "h2",
                f"[Section {idx} file not found — expected final_section_{idx}.md]"))
            continue

        with open(filepath, "r", encoding="utf-8") as f:
            md_text = f.read()

        if idx > 1:
            story.append(PageBreak())

        flowables = _md_to_flowables_rich(md_text, styles, idx, section_titles[idx - 1])
        story.extend(flowables)
        story.append(Spacer(1, 0.25 * inch))

    return story


# ──────────────────────────────────────────────────────────────────────────────
# MAIN DOCUMENT ASSEMBLY
# ──────────────────────────────────────────────────────────────────────────────

def build_pdf():
    styles = build_styles()

    # Doc with first-page template (navy background) and normal template
    doc = BaseDocTemplate(
        OUTPUT_PATH,
        pagesize=letter,
        leftMargin=inch,
        rightMargin=inch,
        topMargin=inch,
        bottomMargin=inch,
    )

    # Two page templates: cover (no footer frame), normal
    cover_frame = Frame(
        doc.leftMargin, doc.bottomMargin,
        doc.width, doc.height,
        id="cover_frame",
        leftPadding=0, rightPadding=0,
        topPadding=0, bottomPadding=0,
    )
    normal_frame = Frame(
        doc.leftMargin, doc.bottomMargin + 0.5 * inch,
        doc.width, doc.height - 0.2 * inch,
        id="normal_frame",
    )

    cover_template = PageTemplate(
        id="Cover",
        frames=[cover_frame],
        onPage=on_page_first,
    )
    normal_template = PageTemplate(
        id="Normal",
        frames=[normal_frame],
        onPage=on_page,
    )

    doc.addPageTemplates([cover_template, normal_template])

    story = []

    # Cover (NextPageTemplate("Normal") is appended inside build_cover before the PageBreak)
    story += build_cover(styles)

    # TOC
    story += build_toc(styles)

    # Sections — new order
    story += build_section1(styles)          # 1. Introduction
    story += build_section2_sources(styles)  # 2. Canonical Sources (NEW)
    story += build_section3(styles)          # 3. What is a Latticework
    story += build_section4(styles)          # 4. Lollapalooza Effect
    story += build_section5(styles)          # 5. The Big Disciplines (expanded)
    story += build_section6_framework(styles) # 6. Decision Framework (NEW)
    story += build_section7_checklist(styles) # 7. Checklist Method (NEW)
    story += build_section8(styles)          # 8. Pabrai Extensions
    story += build_section9_ai(styles)       # 9. AI Case Study (NEW)
    story += build_section10_math(styles)    # 10. Mathematical Formalization (NEW)
    story += build_section11(styles)         # 11. Practical Guide (expanded)
    story += build_section12(styles)         # 12. Conclusion
    story += build_usc_chapter(styles)      # 13. Munger in His Own Words (NEW)

    doc.build(story)
    print(f"PDF generated successfully: {OUTPUT_PATH}")
    size_kb = os.path.getsize(OUTPUT_PATH) / 1024
    print(f"File size: {size_kb:.1f} KB")


if __name__ == "__main__":
    build_pdf()
