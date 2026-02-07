"""
Shared utilities: data loading, image export, and PDF document building.
No UI or analytics logic—only I/O and document assembly.
"""
import io
import os
import plotly.io as pio
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.utils import ImageReader
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image as RLImage

# Config: override in app if needed
CSV_PATH = "placement_data.csv"


def load_data(path):
    """
    Load CSV from path into a DataFrame.
    Returns None if file is missing, unreadable, or empty.
    """
    if not os.path.isfile(path):
        return None
    try:
        import pandas as pd
        df = pd.read_csv(path)
        return None if df.empty else df
    except Exception:
        return None


def fig_to_bytes(fig, format="png", width=700, height=400):
    """Export a Plotly figure to image bytes (requires kaleido)."""
    return pio.to_image(fig, format=format, width=width, height=height)


def build_pdf_document(charts_info):
    """
    Build a PDF from a list of (title, figure) tuples.
    charts_info: [(str, plotly Figure), ...]
    Returns PDF as bytes. Each figure is rendered as an image and appended to the report.
    """
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=50,
        leftMargin=50,
        topMargin=50,
        bottomMargin=50,
    )
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        name="ReportTitle",
        parent=styles["Heading1"],
        fontSize=18,
        spaceAfter=12,
    )
    story = []
    story.append(Paragraph("College Placement Analytics Report", title_style))
    story.append(Spacer(1, 0.3 * inch))

    for title, fig in charts_info:
        if fig is None:
            story.append(Paragraph(f"{title} — no data", styles["Normal"]))
            story.append(Spacer(1, 0.2 * inch))
            continue
        try:
            img_bytes = fig_to_bytes(fig, width=700, height=400)
            img = RLImage(
                ImageReader(io.BytesIO(img_bytes)),
                width=6 * inch,
                height=3.2 * inch,
            )
            story.append(Paragraph(title, styles["Heading2"]))
            story.append(Spacer(1, 0.15 * inch))
            story.append(img)
            story.append(Spacer(1, 0.4 * inch))
        except Exception:
            story.append(
                Paragraph(f"{title} (chart could not be generated)", styles["Normal"])
            )
            story.append(Spacer(1, 0.2 * inch))

    doc.build(story)
    buffer.seek(0)
    return buffer.getvalue()
