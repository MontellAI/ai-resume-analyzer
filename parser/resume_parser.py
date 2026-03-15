import io
from typing import Union
import streamlit as st


class ResumeParser:
    """
    Extracts raw text from PDF and DOCX resume files.
    Handles multi-column layouts and inconsistent formatting.
    """

    def extract(self, file) -> str:
        filename = file.name.lower()
        if filename.endswith(".pdf"):
            return self._parse_pdf(file)
        elif filename.endswith(".docx"):
            return self._parse_docx(file)
        else:
            raise ValueError(f"Unsupported file type: {filename}")

    def _parse_pdf(self, file) -> str:
        try:
            import fitz  # PyMuPDF
            pdf_bytes = file.read()
            doc = fitz.open(stream=pdf_bytes, filetype="pdf")
            text = ""
            for page in doc:
                # Use dict extraction to handle multi-column layouts
                blocks = page.get_text("dict")["blocks"]
                for block in blocks:
                    if block.get("type") == 0:  # text block
                        for line in block.get("lines", []):
                            for span in line.get("spans", []):
                                text += span.get("text", "") + " "
                        text += "\n"
            return text.strip()
        except ImportError:
            raise ImportError("PyMuPDF not installed. Run: pip install pymupdf")

    def _parse_docx(self, file) -> str:
        try:
            from docx import Document
            doc = Document(io.BytesIO(file.read()))
            paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
            # Also extract from tables (skills often in table format)
            for table in doc.tables:
                for row in table.rows:
                    for cell in row.cells:
                        if cell.text.strip():
                            paragraphs.append(cell.text.strip())
            return "\n".join(paragraphs)
        except ImportError:
            raise ImportError("python-docx not installed. Run: pip install python-docx")
