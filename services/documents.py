"""
services/documents.py  –  PDF and Excel generation for Saathi.
"""

import io
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

# ── Photo to PDF ──────────────────────────────────────────────────

def make_photos_pdf(image_bytes_list: list[bytes], title: str = "Photos_Document") -> io.BytesIO:
    """
    Generate a clean multi-page A4 PDF from a list of photo bytes uploaded by the user.
    Each photo is scaled nicely onto an A4 page with aspect ratio preserved.
    """
    from PIL import Image, ImageOps

    pages = []
    # Standard A4 at 150 DPI: 1240 x 1754 px
    a4_w, a4_h = 1240, 1754
    margin = 40
    target_w = a4_w - 2 * margin
    target_h = a4_h - 2 * margin

    for img_bytes in image_bytes_list:
        try:
            img = Image.open(io.BytesIO(img_bytes))
            img = ImageOps.exif_transpose(img)
            img = img.convert("RGB")

            # Scale to fit inside target_w x target_h
            img_ratio = img.width / img.height
            target_ratio = target_w / target_h

            if img_ratio > target_ratio:
                new_w = target_w
                new_h = int(target_w / img_ratio)
            else:
                new_h = target_h
                new_w = int(target_h * img_ratio)

            resized = img.resize((new_w, new_h), Image.Resampling.LANCZOS)

            # Create white A4 canvas and center the photo
            page = Image.new("RGB", (a4_w, a4_h), (255, 255, 255))
            offset_x = (a4_w - new_w) // 2
            offset_y = (a4_h - new_h) // 2
            page.paste(resized, (offset_x, offset_y))
            pages.append(page)
        except Exception as exc:
            logger.error("Failed to process photo for PDF: %s", exc)

    if not pages:
        pages.append(Image.new("RGB", (a4_w, a4_h), (255, 255, 255)))

    buf = io.BytesIO()
    pages[0].save(
        buf,
        format="PDF",
        save_all=True,
        append_images=pages[1:],
        resolution=150.0,
    )
    buf.seek(0)
    buf.name = f"{title}.pdf"
    return buf


# ── PDF ──────────────────────────────────────────────────────────

def make_pdf(title: str, content: str) -> io.BytesIO:

    """
    Generate a PDF from pipe-delimited content.
    First line = headers. Remaining lines = rows.
    """
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import cm
    from reportlab.lib import colors
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    import os

    buf = io.BytesIO()
    doc = SimpleDocTemplate(
        buf,
        pagesize=A4,
        rightMargin=2 * cm,
        leftMargin=2 * cm,
        topMargin=2 * cm,
        bottomMargin=2 * cm,
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "SaathiTitle",
        parent=styles["Title"],
        fontSize=18,
        textColor=colors.HexColor("#1a237e"),
        spaceAfter=12,
    )
    footer_style = ParagraphStyle(
        "Footer",
        parent=styles["Normal"],
        fontSize=9,
        textColor=colors.grey,
    )

    elements = []
    elements.append(Paragraph(title, title_style))
    elements.append(Spacer(1, 0.4 * cm))

    # Parse pipe-delimited content
    lines = [l.strip() for l in content.strip().splitlines() if l.strip()]
    if lines:
        table_data = [row.split("|") for row in lines]
        # Pad rows to same length
        max_cols = max(len(r) for r in table_data)
        table_data = [r + [""] * (max_cols - len(r)) for r in table_data]

        col_width = (A4[0] - 4 * cm) / max(max_cols, 1)
        table = Table(table_data, colWidths=[col_width] * max_cols)
        table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#3949ab")),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("FONTSIZE", (0, 0), (-1, 0), 12),
                    ("FONTSIZE", (0, 1), (-1, -1), 11),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#e8eaf6")]),
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                    ("TOPPADDING", (0, 0), (-1, -1), 6),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                    ("LEFTPADDING", (0, 0), (-1, -1), 8),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                ]
            )
        )
        elements.append(table)

    elements.append(Spacer(1, 0.5 * cm))
    elements.append(
        Paragraph(
            f"साथी | Saathi Bot · {datetime.now().strftime('%d %b %Y')}",
            footer_style,
        )
    )

    doc.build(elements)
    buf.seek(0)
    return buf


# ── Excel ────────────────────────────────────────────────────────

def make_excel(title: str, content: str) -> io.BytesIO:
    """
    Generate an XLSX from pipe-delimited content.
    First line = headers. Remaining lines = rows.
    """
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

    wb = Workbook()
    ws = wb.active
    ws.title = title[:31]  # Excel sheet name limit

    lines = [l.strip() for l in content.strip().splitlines() if l.strip()]
    if not lines:
        lines = [title]

    header_fill = PatternFill("solid", fgColor="3949AB")
    header_font = Font(bold=True, color="FFFFFF", size=12)
    alt_fill = PatternFill("solid", fgColor="E8EAF6")
    thin = Side(border_style="thin", color="AAAAAA")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)

    for row_idx, line in enumerate(lines, start=1):
        cols = line.split("|")
        for col_idx, cell_val in enumerate(cols, start=1):
            cell = ws.cell(row=row_idx, column=col_idx, value=cell_val.strip())
            cell.alignment = Alignment(vertical="center", wrap_text=True)
            cell.border = border
            if row_idx == 1:
                cell.font = header_font
                cell.fill = header_fill
            elif row_idx % 2 == 0:
                cell.fill = alt_fill

    # Auto-size columns (approximate)
    for col in ws.columns:
        max_len = max((len(str(c.value or "")) for c in col), default=10)
        ws.column_dimensions[col[0].column_letter].width = min(max_len + 4, 40)

    ws.row_dimensions[1].height = 24

    # Add title row at top
    ws.insert_rows(1)
    ws.cell(row=1, column=1, value=title).font = Font(bold=True, size=14, color="1A237E")
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=max(len(lines[0].split("|")), 1))

    buf = io.BytesIO()
    wb.save(buf)
    buf.seek(0)
    buf.name = f"{title[:20]}.xlsx"
    return buf


# ── Helpers ──────────────────────────────────────────────────────

def filename_for(title: str, doc_type: str) -> str:
    safe = "".join(c for c in title if c.isalnum() or c in " _-")[:30].strip()
    ext = "pdf" if doc_type == "pdf" else "xlsx"
    return f"{safe}.{ext}" if safe else f"document.{ext}"
