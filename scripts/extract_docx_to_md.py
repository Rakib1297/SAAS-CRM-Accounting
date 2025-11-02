#!/usr/bin/env python3
"""
Script to convert .docx files to Markdown format.

This script reads .docx files and converts them to Markdown while preserving:
- Headings (H1-H6)
- Paragraphs
- Lists (ordered and unordered)
- Tables (converts to GitHub-flavored Markdown tables)
- Images (notes them as placeholders)
"""

import os
import sys
from docx import Document
from docx.oxml.text.paragraph import CT_P
from docx.oxml.table import CT_Tbl
from docx.table import _Cell, Table
from docx.text.paragraph import Paragraph


def get_heading_level(paragraph):
    """Extract heading level from paragraph style."""
    style = paragraph.style.name
    if style.startswith('Heading'):
        try:
            level = int(style.split()[-1])
            return level
        except (ValueError, IndexError):
            return None
    elif style == 'Title':
        return 1
    return None


def paragraph_to_markdown(paragraph):
    """Convert a paragraph to Markdown format."""
    text = paragraph.text.strip()
    if not text:
        return ""
    
    # Check if it's a heading
    heading_level = get_heading_level(paragraph)
    if heading_level:
        return f"{'#' * heading_level} {text}\n"
    
    # Check if it's a list item
    style = paragraph.style.name
    if 'List' in style or paragraph.text.strip().startswith('•') or paragraph.text.strip().startswith('-'):
        # Handle bullet points
        clean_text = text.lstrip('•-').strip()
        return f"- {clean_text}\n"
    elif any(paragraph.text.strip().startswith(f"{i}.") for i in range(1, 10)):
        # Handle numbered lists
        return f"{text}\n"
    
    # Regular paragraph
    return f"{text}\n"


def table_to_markdown(table):
    """Convert a Word table to Markdown table format."""
    try:
        if not table.rows:
            return "\n[Empty table]\n"
        
        markdown_lines = []
        
        # Process rows
        for i, row in enumerate(table.rows):
            cells = [cell.text.strip().replace('\n', ' ') for cell in row.cells]
            markdown_lines.append("| " + " | ".join(cells) + " |")
            
            # Add separator after first row (header)
            if i == 0:
                separator = "| " + " | ".join(["---"] * len(cells)) + " |"
                markdown_lines.append(separator)
        
        return "\n" + "\n".join(markdown_lines) + "\n"
    except Exception as e:
        return f"\n[Table conversion error: {str(e)}. Manual review needed.]\n"


def has_image(paragraph):
    """Check if paragraph contains an image."""
    for run in paragraph.runs:
        if 'graphic' in run._element.xml or 'pic:pic' in run._element.xml:
            return True
    return False


def convert_docx_to_markdown(docx_path, output_path):
    """Convert a .docx file to Markdown."""
    print(f"Converting {docx_path} to {output_path}...")
    
    try:
        doc = Document(docx_path)
    except Exception as e:
        print(f"Error reading {docx_path}: {e}")
        return False
    
    markdown_content = []
    
    # Iterate through document elements
    for element in doc.element.body:
        if isinstance(element, CT_P):
            # Paragraph
            paragraph = Paragraph(element, doc)
            
            # Check for images
            if has_image(paragraph):
                markdown_content.append("\n[Image omitted: image was present in original document]\n")
            
            md_text = paragraph_to_markdown(paragraph)
            if md_text:
                markdown_content.append(md_text)
        
        elif isinstance(element, CT_Tbl):
            # Table
            table = Table(element, doc)
            md_table = table_to_markdown(table)
            markdown_content.append(md_table)
    
    # Write to output file
    try:
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write('\n'.join(markdown_content))
        print(f"Successfully converted to {output_path}")
        return True
    except Exception as e:
        print(f"Error writing {output_path}: {e}")
        return False


def main():
    """Main function to convert all specified .docx files."""
    # Define the conversions to perform
    conversions = [
        ("SRS/CRM Requirements (Foundational Spec).docx", "docs/srs-foundation.md"),
        ("SRS/SRS-Accounting-Module_Version1.docx", "docs/srs-accounting-v1.md"),
        ("SRS/SRS-CRM-Accounting-SaaS_Version2.docx", "docs/srs-crm-accounting-v2.md"),
        ("MVP.docx", "docs/mvp.md"),
    ]
    
    # Get the base directory (parent of scripts/)
    script_dir = os.path.dirname(os.path.abspath(__file__))
    base_dir = os.path.dirname(script_dir)
    
    success_count = 0
    for docx_file, md_file in conversions:
        docx_path = os.path.join(base_dir, docx_file)
        md_path = os.path.join(base_dir, md_file)
        
        if not os.path.exists(docx_path):
            print(f"Warning: {docx_path} not found, skipping...")
            continue
        
        if convert_docx_to_markdown(docx_path, md_path):
            success_count += 1
    
    print(f"\nConversion complete: {success_count}/{len(conversions)} files converted successfully.")
    return 0 if success_count == len(conversions) else 1


if __name__ == "__main__":
    sys.exit(main())
