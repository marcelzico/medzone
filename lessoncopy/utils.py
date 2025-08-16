from docx import Document
from pptx import Presentation
import fitz  # PyMuPDF
from lecon.models import  Chapter
from .models import Copy, Importer
import os
import json
from io import BytesIO
from PIL import Image
from zipfile import ZipFile
from django.core.files.base import ContentFile


def extract_docx_to_model(docx_path, chapter_id):

    doc = Document(docx_path)
    parent_stack = {}  # key = level, value = DB object
    current_heading = None
    current_heading_level = None
    buffer = []
    chapter = Chapter.objects.get (id = chapter_id)

    def save_entry():
        nonlocal current_heading, current_heading_level, buffer
        if current_heading is None:
            return

        # parent = parent_stack.get(current_heading_level - 1)
        content_text = '\n'.join(buffer).strip() if buffer else None

        entry = Copy.objects.create(
            chapter = chapter,
            heading=current_heading,
            heading_level=current_heading_level,
            content=content_text,
            # parent=parent
        )

        parent_stack[current_heading_level] = entry
        buffer.clear()

    for para in doc.paragraphs:
        if para.style.name.startswith("Heading"):
            if current_heading:
                save_entry()
            current_heading = para.text.strip()
            current_heading_level = int(para.style.name.replace("Heading", "").strip())
        else:
            if current_heading:
                buffer.append(para.text.strip())

    if current_heading:
        save_entry()


    # # Extract tables
    for table in doc.tables:
        table_data = []
        for row in table.rows:
            row_data = [cell.text.strip() for cell in row.cells]
            table_data.append(row_data)

        Copy.objects.create(
            chapter=chapter,
            heading=current_heading,
            heading_level=current_heading_level,
            table=table_data
        )

    # Extract images from .docx zip
    with ZipFile(docx_path, 'r') as docx_zip:
        image_files = [f for f in docx_zip.namelist() if f.startswith('word/media/')]
        for image_file in image_files:
            image_data = docx_zip.read(image_file)
            image = Image.open(BytesIO(image_data))
            image_filename = os.path.basename(image_file)

            # Save image as Django file
            django_file = ContentFile(image_data)
            django_file.name = image_filename

            Copy.objects.create(
                chapter=chapter,
                heading=current_heading,
                heading_level=current_heading_level,
                image=django_file,
                caption=image_filename  # fallback
            )



def prepare_table_data(data, padding=2, max_col_width=30, header=False):
    """Process data into a format suitable for template rendering."""
    if not data:
        return None

    # Determine column count
    cols = max(len(row) if isinstance(row, (list, tuple)) else 1 for row in data)
    processed_data = []
    col_widths = [0] * cols
    
    for row in data:
        if not isinstance(row, (list, tuple)):
            row = [row]
        
        processed_row = []
        for i, cell in enumerate(row[:cols]):  # Ensure we don't exceed column count
            cell_str = str(cell)
            lines = cell_str.split('\n')
            processed_row.append(lines)
            # Update column width (longest line in this cell)
            col_widths[i] = max(col_widths[i], *[min(len(line), max_col_width) for line in lines])
        
        # Pad with empty cells if needed
        processed_row += [[] for _ in range(cols - len(row))]
        processed_data.append(processed_row)
    
    # Apply padding to column widths
    col_widths = [w + padding * 2 for w in col_widths]
    
    return {
        'rows': processed_data,
        'col_widths': col_widths,
        'header': header,
        'max_col_width': max_col_width
    }



def extract_pptx_to_model(pptx_path, chapter_id):
    chapter = Chapter.objects.get(id=chapter_id)
    prs = Presentation(pptx_path)
    for i, slide in enumerate(prs.slides):
        title = None
        content = []

        for shape in slide.shapes:
            if not shape.has_text_frame:
                continue
            text = shape.text.strip()
            if not text:
                continue
            if not title:
                title = text
            else:
                content.append(text)

        Copy.objects.create(
            chapter=chapter,
            heading=title or f"Slide {i+1}",
            heading_level="H2",
            content="\n\n".join(content) if content else None
        )



def extract_pdf_to_model(pdf_path, chapter_id):
    chapter = Chapter.objects.get(id=chapter_id)
    doc = fitz.open(pdf_path)
    for i, page in enumerate(doc):
        text = page.get_text().strip()
        if text:
            Copy.objects.create(
                chapter=chapter,
                heading=f"Page {i+1}",
                heading_level="H2",
                content=text
            )

