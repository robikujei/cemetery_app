"""Fallback renderer when LibreOffice is unavailable.

Converts a DOCX into styled HTML and prints it to a standards-sized PDF using
WeasyPrint. The source DOCX remains the editable submission copy.
"""
from pathlib import Path
import sys
import mammoth
from weasyprint import HTML

if len(sys.argv) != 3:
    raise SystemExit('Usage: render_docx_to_pdf.py INPUT.docx OUTPUT.pdf')

source = Path(sys.argv[1]).resolve()
output = Path(sys.argv[2]).resolve()
with source.open('rb') as stream:
    result = mammoth.convert_to_html(stream)

css = '''
@page { size: A4; margin: 1in; @bottom-center { content: "Page " counter(page); font-family: Arial; font-size: 9pt; } }
body { font-family: Arial, sans-serif; font-size: 12pt; line-height: 1.5; color: #111; }
h1 { font-size: 15pt; color: #1f4e37; page-break-before: always; margin: 20pt 0 8pt; }
h1:first-of-type { page-break-before: avoid; }
h2 { font-size: 13pt; color: #1f4e37; margin: 16pt 0 6pt; break-after: avoid; }
h3 { font-size: 12pt; color: #1f4e37; margin: 12pt 0 4pt; break-after: avoid; }
p { margin: 0 0 7pt; }
img { max-width: 100%; height: auto; display: block; margin: 8pt auto; }
table { border-collapse: collapse; width: 100%; margin: 7pt 0 12pt; font-size: 8pt; line-height: 1.25; }
th { background: #1f4e37; color: white; font-weight: bold; }
th, td { border: 0.5pt solid #d0d0d0; padding: 4pt; vertical-align: top; }
tr:nth-child(even) td { background: #f2f7f1; }
ul { margin-top: 0; }
'''
html = f'<!doctype html><html><head><meta charset="utf-8"><style>{css}</style></head><body>{result.value}</body></html>'
HTML(string=html, base_url=str(source.parent)).write_pdf(output)
print(output)
