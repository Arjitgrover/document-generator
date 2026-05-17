from __future__ import annotations

from io import BytesIO
from typing import Iterable
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import LETTER
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


def build_pdf(story: list, title: str) -> bytes:
    buffer = BytesIO()
    document = SimpleDocTemplate(
        buffer,
        pagesize=LETTER,
        leftMargin=0.75 * inch,
        rightMargin=0.75 * inch,
        topMargin=0.75 * inch,
        bottomMargin=0.75 * inch,
        title=title,
    )
    document.build(story)
    return buffer.getvalue()


def make_styles():
    styles = getSampleStyleSheet()
    styles.add(
        ParagraphStyle(
            name="DocTitle",
            parent=styles["Title"],
            alignment=TA_CENTER,
            fontName="Helvetica-Bold",
            fontSize=18,
            leading=22,
            textColor=colors.HexColor("#1f2937"),
            spaceAfter=18,
        )
    )
    styles.add(
        ParagraphStyle(
            name="DocHeading",
            parent=styles["Heading2"],
            alignment=TA_LEFT,
            fontName="Helvetica-Bold",
            fontSize=12,
            leading=15,
            textColor=colors.HexColor("#111827"),
            spaceBefore=10,
            spaceAfter=8,
        )
    )
    styles.add(
        ParagraphStyle(
            name="DocBody",
            parent=styles["BodyText"],
            fontName="Helvetica",
            fontSize=10.5,
            leading=15,
            textColor=colors.HexColor("#374151"),
            spaceAfter=8,
        )
    )
    styles.add(
        ParagraphStyle(
            name="DocMeta",
            parent=styles["BodyText"],
            fontName="Helvetica",
            fontSize=9.5,
            leading=12,
            textColor=colors.HexColor("#4b5563"),
        )
    )
    return styles


def text_to_paragraphs(text: str, style) -> list[Paragraph]:
    chunks = [chunk.strip() for chunk in text.split("\n\n") if chunk.strip()]
    if not chunks:
        return [Paragraph(escape(text.strip()), style)]
    return [Paragraph(_normalize_text(chunk), style) for chunk in chunks]


def section_story(title: str, body: str, styles) -> list:
    story = [Paragraph(escape(title), styles["DocHeading"])]
    story.extend(text_to_paragraphs(body, styles["DocBody"]))
    return story


def title_story(title: str, subtitle: str, styles) -> list:
    return [
        Paragraph(escape(title), styles["DocTitle"]),
        Paragraph(_normalize_text(subtitle), styles["DocMeta"]),
        Spacer(1, 0.16 * inch),
    ]


def key_value_table(rows: Iterable[tuple[str, str]], styles) -> Table:
    data = [
        [
            Paragraph(f"<b>{escape(label)}</b>", styles["DocMeta"]),
            Paragraph(_normalize_text(value), styles["DocMeta"]),
        ]
        for label, value in rows
    ]
    table = Table(data, colWidths=[1.9 * inch, 4.8 * inch], hAlign="LEFT")
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#f3f4f6")),
                ("BOX", (0, 0), (-1, -1), 0.5, colors.HexColor("#d1d5db")),
                ("INNERGRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#d1d5db")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                ("LEFTPADDING", (0, 0), (-1, -1), 8),
                ("RIGHTPADDING", (0, 0), (-1, -1), 8),
            ]
        )
    )
    return table


def bullet_lines(items: list[str]) -> str:
    if not items:
        return "Not specified."
    return "\n".join(f"- {item.strip()}" for item in items if item.strip())


def currency(value: float, currency_code: str = "USD") -> str:
    return f"{currency_code} {value:,.2f}"


def _normalize_text(text: str) -> str:
    escaped = escape(text.strip())
    return escaped.replace("\n", "<br/>")
