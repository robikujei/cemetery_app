"""Self-contained DOCX-to-PDF fallback for the IT411 deliverable."""
from pathlib import Path
import sys
from docx import Document
from docx.table import Table as DocxTable
from docx.text.paragraph import Paragraph
from docx.oxml.ns import qn
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph as PdfParagraph, Spacer, Table, TableStyle,
    Image, PageBreak, KeepTogether,
)

if len(sys.argv) != 3:
    raise SystemExit('Usage: render_docx_to_pdf_reportlab.py INPUT.docx OUTPUT.pdf')

source, output = map(lambda p: Path(p).resolve(), sys.argv[1:])
document = Document(source)
styles = getSampleStyleSheet()
normal = ParagraphStyle('GeoNormal', parent=styles['BodyText'], fontName='Helvetica', fontSize=10.5, leading=15, spaceAfter=6)
title = ParagraphStyle('GeoTitle', parent=styles['Title'], fontName='Helvetica-Bold', fontSize=18, leading=22, alignment=TA_CENTER, spaceAfter=12)
heading1 = ParagraphStyle('GeoH1', parent=styles['Heading1'], fontName='Helvetica-Bold', fontSize=15, leading=18, textColor=colors.HexColor('#1F4E37'), spaceBefore=16, spaceAfter=7, keepWithNext=True)
heading2 = ParagraphStyle('GeoH2', parent=styles['Heading2'], fontName='Helvetica-Bold', fontSize=13, leading=16, textColor=colors.HexColor('#1F4E37'), spaceBefore=12, spaceAfter=5, keepWithNext=True)
heading3 = ParagraphStyle('GeoH3', parent=styles['Heading3'], fontName='Helvetica-Bold', fontSize=11.5, leading=14, textColor=colors.HexColor('#1F4E37'), spaceBefore=9, spaceAfter=4, keepWithNext=True)
table_text = ParagraphStyle('GeoTable', parent=normal, fontSize=6.7, leading=8)
table_head = ParagraphStyle('GeoTableHead', parent=table_text, fontName='Helvetica-Bold', textColor=colors.white)

def blocks(parent):
    body = parent.element.body
    for child in body.iterchildren():
        if child.tag == qn('w:p'):
            yield Paragraph(child, parent)
        elif child.tag == qn('w:tbl'):
            yield DocxTable(child, parent)

def text(value):
    return (value or '').replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('\n', '<br/>')

image_iter = iter(document.inline_shapes)
image_files = []
for n, shape in enumerate(document.inline_shapes):
    blip = shape._inline.xpath('.//a:blip')[0]
    part = document.part.related_parts[blip.get(qn('r:embed'))]
    path = source.parent / f'_diagram_{n}.{part.content_type.split("/")[-1]}'
    path.write_bytes(part.blob)
    image_files.append(path)
image_iter = iter(image_files)

story = []
for block in blocks(document):
    if isinstance(block, Paragraph):
        # python-docx represents explicit add_page_break() calls as an empty
        # paragraph containing a page-type break. Preserve it in the PDF.
        if block._p.xpath('.//w:br[@w:type="page"]'):
            story.append(PageBreak())
            continue
        if block._p.xpath('.//w:drawing'):
            try:
                image_path = next(image_iter)
                story.append(Image(str(image_path), width=6.1*inch, height=3.45*inch, kind='proportional'))
                story.append(Spacer(1, 6))
            except StopIteration:
                pass
            continue
        value = text(block.text.strip())
        if not value:
            story.append(Spacer(1, 4)); continue
        name = block.style.name
        style = title if name == 'Title' else heading1 if name == 'Heading 1' else heading2 if name == 'Heading 2' else heading3 if name == 'Heading 3' else normal
        story.append(PdfParagraph(value, style))
    else:
        rows=[]
        for row_index, row in enumerate(block.rows):
            cells=[]
            for cell in row.cells:
                cell_value='<br/>'.join(text(p.text.strip()) for p in cell.paragraphs if p.text.strip()) or '&nbsp;'
                cells.append(PdfParagraph(cell_value, table_head if row_index == 0 else table_text))
            rows.append(cells)
        count=max(1,len(rows[0]))
        widths=[6.27*inch/count]*count
        t=Table(rows, colWidths=widths, repeatRows=1, hAlign='CENTER')
        commands=[('GRID',(0,0),(-1,-1),0.25,colors.HexColor('#CFCFCF')),('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),3),('RIGHTPADDING',(0,0),(-1,-1),3),('TOPPADDING',(0,0),(-1,-1),3),('BOTTOMPADDING',(0,0),(-1,-1),3),('BACKGROUND',(0,0),(-1,0),colors.HexColor('#1F4E37'))]
        for idx in range(2,len(rows),2): commands.append(('BACKGROUND',(0,idx),(-1,idx),colors.HexColor('#F2F7F1')))
        t.setStyle(TableStyle(commands)); story.append(t); story.append(Spacer(1,8))

def footer(canvas, doc):
    canvas.saveState(); canvas.setFont('Helvetica',9); canvas.drawCentredString(A4[0]/2, .55*inch, f'Page {doc.page}'); canvas.restoreState()

SimpleDocTemplate(str(output), pagesize=A4, leftMargin=inch, rightMargin=inch, topMargin=inch, bottomMargin=.82*inch).build(story, onFirstPage=footer, onLaterPages=footer)
for path in image_files:
    path.unlink(missing_ok=True)
print(output)
