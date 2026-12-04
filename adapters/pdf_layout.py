"""One visible footer after composing pages from independently paginated PDFs."""
from io import BytesIO
from pypdf import PdfReader
from reportlab.pdfgen import canvas


def renumber_pages(writer, project, label='Estudo - não liberado'):
    for index, page in enumerate(writer.pages, 1):
        memory = BytesIO()
        width, height = float(page.mediabox.width), float(page.mediabox.height)
        overlay = canvas.Canvas(memory, pagesize=(width, height))
        # Covers old footers at y=22, 24 and 25, including right-aligned digits.
        # This is a visual overlay, not secure redaction of sensitive content.
        overlay.setFillColorRGB(1, 1, 1)
        overlay.rect(0, 0, width, 37, stroke=0, fill=1)
        overlay.setFillColorRGB(.32, .39, .37)
        overlay.setFont('Helvetica', 8)
        overlay.drawString(40, 22, f"{project['project_id']} R{project['revision']:03d} | {label}")
        overlay.drawRightString(width - 40, 22, str(index))
        overlay.save()
        memory.seek(0)
        page.merge_page(PdfReader(memory).pages[0])
