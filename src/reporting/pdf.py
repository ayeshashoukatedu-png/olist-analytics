from pathlib import Path
from reportlab.lib.pagesizes import letter
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas

from src.config import REPORTS_DIR


def build_pdf_report(
    summary_lines: list[str],
    chart_paths: list[Path] | None = None,
    output_path: Path = REPORTS_DIR / "Olist_Report.pdf",
) -> Path:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    c = canvas.Canvas(str(output_path), pagesize=letter)
    width, height = letter

    y = height - 60
    c.setFont("Helvetica-Bold", 16)
    c.drawString(50, y, "Olist Multi-Table E-Commerce Analytics & Anomaly Report")
    y -= 30

    c.setFont("Helvetica", 11)
    for line in summary_lines:
        if y < 80:
            c.showPage()
            y = height - 60
            c.setFont("Helvetica", 11)
        c.drawString(50, y, line[:105])
        y -= 18

    for img_path in chart_paths or []:
        if not img_path.exists():
            continue
        c.showPage()
        c.setFont("Helvetica-Bold", 12)
        c.drawString(50, height - 50, f"Chart: {img_path.name}")
        img = ImageReader(str(img_path))
        iw, ih = img.getSize()
        max_w = width - 100
        max_h = height - 130
        scale = min(max_w / iw, max_h / ih)
        draw_w = iw * scale
        draw_h = ih * scale
        c.drawImage(str(img_path), 50, height - 70 - draw_h, width=draw_w, height=draw_h)

    c.save()
    return output_path