#!/usr/bin/env python3
"""Convert the F1000 Research manuscript from markdown to a formatted DOCX file."""

import os
from docx import Document
from docx.shared import Pt, Inches, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
import re

doc = Document()

# --- Page setup ---
for section in doc.sections:
    section.top_margin = Cm(2.54)
    section.bottom_margin = Cm(2.54)
    section.left_margin = Cm(2.54)
    section.right_margin = Cm(2.54)

# --- Define styles ---
style = doc.styles['Normal']
font = style.font
font.name = 'Times New Roman'
font.size = Pt(12)
style.paragraph_format.space_after = Pt(6)
style.paragraph_format.line_spacing = 1.5

# Heading 1
h1 = doc.styles['Heading 1']
h1.font.name = 'Times New Roman'
h1.font.size = Pt(14)
h1.font.bold = True
h1.font.color.rgb = RGBColor(0, 0, 0)
h1.paragraph_format.space_before = Pt(18)
h1.paragraph_format.space_after = Pt(6)

# Heading 2
h2 = doc.styles['Heading 2']
h2.font.name = 'Times New Roman'
h2.font.size = Pt(13)
h2.font.bold = True
h2.font.color.rgb = RGBColor(0, 0, 0)
h2.paragraph_format.space_before = Pt(12)
h2.paragraph_format.space_after = Pt(6)

# Heading 3
h3 = doc.styles['Heading 3']
h3.font.name = 'Times New Roman'
h3.font.size = Pt(12)
h3.font.bold = True
h3.font.italic = True
h3.font.color.rgb = RGBColor(0, 0, 0)
h3.paragraph_format.space_before = Pt(10)
h3.paragraph_format.space_after = Pt(4)


def add_formatted_text(paragraph, text):
    """Parse markdown inline formatting and add runs to paragraph."""
    # Process bold+italic, bold, italic, superscript patterns
    parts = re.split(r'(\*\*\*.*?\*\*\*|\*\*.*?\*\*|\*.*?\*|\^[0-9,]+\^|~[0-9A-Za-z]+~)', text)
    for part in parts:
        if not part:
            continue
        if part.startswith('***') and part.endswith('***'):
            run = paragraph.add_run(part[3:-3])
            run.bold = True
            run.italic = True
        elif part.startswith('**') and part.endswith('**'):
            run = paragraph.add_run(part[2:-2])
            run.bold = True
        elif part.startswith('*') and part.endswith('*'):
            run = paragraph.add_run(part[1:-1])
            run.italic = True
        elif part.startswith('^') and part.endswith('^'):
            run = paragraph.add_run(part[1:-1])
            run.font.superscript = True
        elif part.startswith('~') and part.endswith('~'):
            run = paragraph.add_run(part[1:-1])
            run.font.subscript = True
        else:
            paragraph.add_run(part)


def add_table(doc, header_line, data_lines):
    """Create a formatted table from markdown table lines."""
    def parse_row(line):
        cells = [c.strip() for c in line.strip().strip('|').split('|')]
        return cells

    headers = parse_row(header_line)
    rows = [parse_row(l) for l in data_lines]

    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = 'Light Shading'
    table.alignment = WD_TABLE_ALIGNMENT.CENTER

    # Header row
    for i, h in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = ''
        p = cell.paragraphs[0]
        run = p.add_run(h)
        run.bold = True
        run.font.size = Pt(10)
        run.font.name = 'Times New Roman'
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER

    # Data rows
    for r_idx, row in enumerate(rows):
        for c_idx, val in enumerate(row):
            cell = table.rows[r_idx + 1].cells[c_idx]
            cell.text = ''
            p = cell.paragraphs[0]
            add_formatted_text(p, val)
            for run in p.runs:
                run.font.size = Pt(10)
                run.font.name = 'Times New Roman'
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER

    # Set font size for all cells
    doc.add_paragraph()  # spacing after table


# ==================== BUILD DOCUMENT ====================

# Title
title_para = doc.add_paragraph()
title_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
title_run = title_para.add_run(
    'River channelization drives a fundamental shift from freshwater to marine '
    'bacterial communities: eDNA metabarcoding evidence from Hong Kong'
)
title_run.bold = True
title_run.font.size = Pt(16)
title_run.font.name = 'Times New Roman'

# Author placeholder
author_para = doc.add_paragraph()
author_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = author_para.add_run('[Author name(s)]')
run.font.size = Pt(12)
run.font.name = 'Times New Roman'

affil_para = doc.add_paragraph()
affil_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = affil_para.add_run('[Affiliation(s)]')
run.font.size = Pt(11)
run.font.name = 'Times New Roman'
run.italic = True

doc.add_paragraph()  # blank line

# ---- Read and process the markdown ----
with open('/Users/annabel/Downloads/Report copy/F1000 Research/manuscript.md', 'r') as f:
    lines = f.readlines()

i = 0
while i < len(lines):
    line = lines[i].rstrip('\n')

    # Skip the title (already added) and horizontal rules
    if i < 3 or line.strip() == '---':
        i += 1
        continue

    # Heading 1: ## Section
    if line.startswith('## ') and not line.startswith('### '):
        heading_text = line[3:].strip()
        doc.add_heading(heading_text, level=1)
        i += 1
        continue

    # Heading 2: ### Subsection
    if line.startswith('### '):
        heading_text = line[4:].strip()
        doc.add_heading(heading_text, level=2)
        i += 1
        continue

    # Heading 3: #### Sub-subsection
    if line.startswith('#### '):
        heading_text = line[5:].strip()
        doc.add_heading(heading_text, level=3)
        i += 1
        continue

    # Table: detect | in line
    if line.strip().startswith('|') and i + 1 < len(lines) and '---' in lines[i + 1]:
        header_line = line
        i += 2  # skip separator
        data_lines = []
        while i < len(lines) and lines[i].strip().startswith('|'):
            data_lines.append(lines[i].rstrip('\n'))
            i += 1
        add_table(doc, header_line, data_lines)
        continue

    # Image: ![alt](path)
    img_match = re.match(r'^!\[.*?\]\((.+?)\)\s*$', line.strip())
    if img_match:
        img_rel = img_match.group(1)
        script_dir = os.path.dirname(os.path.abspath('/Users/annabel/Downloads/Report copy/F1000 Research/manuscript.md'))
        img_path = os.path.normpath(os.path.join(script_dir, img_rel))
        if os.path.exists(img_path):
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = p.add_run()
            run.add_picture(img_path, width=Inches(5.5))
        i += 1
        continue

    # Empty line
    if not line.strip():
        i += 1
        continue

    # Reference list items (numbered)
    if re.match(r'^\d+\.\s', line.strip()):
        p = doc.add_paragraph(style='List Number')
        # Remove the number prefix
        text = re.sub(r'^\d+\.\s*', '', line.strip())
        add_formatted_text(p, text)
        p.paragraph_format.space_after = Pt(2)
        for run in p.runs:
            run.font.size = Pt(10)
            run.font.name = 'Times New Roman'
        i += 1
        continue

    # Bullet list
    if line.strip().startswith('- '):
        p = doc.add_paragraph(style='List Bullet')
        text = line.strip()[2:]
        add_formatted_text(p, text)
        i += 1
        continue

    # Regular paragraph
    p = doc.add_paragraph()
    add_formatted_text(p, line.strip())
    for run in p.runs:
        run.font.name = 'Times New Roman'
        run.font.size = Pt(12)
    i += 1

# ---- Save ----
output_path = '/Users/annabel/Downloads/Report copy/F1000 Research/manuscript.docx'
doc.save(output_path)
print(f'Saved to {output_path}')
