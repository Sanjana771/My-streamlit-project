"""
Resume Parser Module
Extracts plain text and candidate metadata from PDF, DOCX, and TXT resumes
with clear error handling for invalid, empty, or scanned files.
"""

import io
import re
from typing import Dict, Any, Tuple

SUPPORTED_EXTENSIONS = {"pdf", "docx", "txt"}


def extract_text_from_pdf(file_bytes: bytes) -> str:
    """Extract text from PDF bytes using pdfplumber."""
    if not file_bytes:
        raise ValueError("Uploaded PDF file is empty.")

    try:
        import pdfplumber
    except ImportError as exc:
        raise RuntimeError("pdfplumber is required to parse PDF files.") from exc

    text_parts = []
    try:
        with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
            if len(pdf.pages) == 0:
                raise ValueError("The PDF file contains no pages.")
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text and page_text.strip():
                    text_parts.append(page_text.strip())
    except ValueError:
        raise
    except Exception as exc:
        raise ValueError(f"Could not read PDF file (it may be corrupted or password-protected): {exc}") from exc

    extracted = "\n".join(text_parts).strip()
    if not extracted:
        raise ValueError(
            "No selectable text was found in this PDF. It may be a scanned image PDF; "
            "please upload a text-based PDF, DOCX, or TXT file."
        )
    return extracted


def extract_text_from_docx(file_bytes: bytes) -> str:
    """Extract paragraph and table text from DOCX bytes using python-docx."""
    if not file_bytes:
        raise ValueError("Uploaded DOCX file is empty.")

    try:
        import docx
    except ImportError as exc:
        raise RuntimeError("python-docx is required to parse DOCX files.") from exc

    try:
        doc = docx.Document(io.BytesIO(file_bytes))
    except Exception as exc:
        raise ValueError(f"Could not open DOCX file (ensure it is a valid .docx file): {exc}") from exc

    full_text = []
    for para in doc.paragraphs:
        if para.text and para.text.strip():
            full_text.append(para.text.strip())
    for table in doc.tables:
        for row in table.rows:
            row_text = [cell.text.strip() for cell in row.cells if cell.text and cell.text.strip()]
            if row_text:
                full_text.append(" | ".join(row_text))

    extracted = "\n".join(full_text).strip()
    if not extracted:
        raise ValueError("The DOCX file contains no readable text.")
    return extracted


def extract_text_from_file(file_obj, filename: str) -> str:
    """
    Read an uploaded file (Streamlit UploadedFile, bytes, or path) and return extracted text.
    Raises ValueError on unsupported extensions, empty files, or unreadable documents.
    """
    if not filename or "." not in filename:
        raise ValueError("Invalid filename. Please upload a .pdf, .docx, or .txt file.")

    ext = filename.lower().rsplit(".", 1)[-1]
    if ext == "doc":
        raise ValueError("Legacy .doc files are not supported. Please save as .docx or .pdf and re-upload.")
    if ext not in SUPPORTED_EXTENSIONS:
        raise ValueError(f"Unsupported file type '.{ext}'. Allowed types: PDF, DOCX, TXT.")

    if hasattr(file_obj, "seek"):
        file_obj.seek(0)
    if hasattr(file_obj, "read"):
        file_bytes = file_obj.read()
    elif isinstance(file_obj, bytes):
        file_bytes = file_obj
    elif isinstance(file_obj, str):
        with open(file_obj, "rb") as f:
            file_bytes = f.read()
    else:
        raise ValueError("Invalid file input provided.")

    if not file_bytes:
        raise ValueError("The uploaded file is empty (0 bytes).")

    if ext == "pdf":
        return extract_text_from_pdf(file_bytes)
    if ext == "docx":
        return extract_text_from_docx(file_bytes)

    # Plain text resume
    try:
        text = file_bytes.decode("utf-8").strip()
    except UnicodeDecodeError:
        text = file_bytes.decode("latin-1", errors="ignore").strip()

    if not text:
        raise ValueError("The uploaded TXT file is empty.")
    return text


def safe_extract_text(file_obj, filename: str) -> Tuple[str, str]:
    """
    Safe wrapper around extract_text_from_file returning (text, error_message).
    Returns ('', error_message) when parsing fails so UI code stays clean.
    """
    try:
        return extract_text_from_file(file_obj, filename), ""
    except Exception as exc:
        return "", str(exc)


def extract_candidate_metadata(text: str) -> Dict[str, Any]:
    """Extract candidate name, email, phone, USN, and CGPA from resume text if available."""
    metadata: Dict[str, Any] = {
        "name": "Candidate",
        "email": "Not Found",
        "phone": "Not Found",
        "usn": "Not Found",
        "detected_cgpa": None,
        "degree": "B.E. / B.Tech"
    }

    if not text or not text.strip():
        return metadata

    # Email extraction
    email_match = re.search(r"[\w.\-+]+@[\w.\-]+\.\w+", text)
    if email_match:
        metadata["email"] = email_match.group(0)

    # Phone extraction (supports +91 and standard 10-digit formats)
    phone_match = re.search(r"(?:\+?\d{1,3}[-.\s]?)?\(?\d{3,5}\)?[-.\s]?\d{3,5}[-.\s]?\d{4}", text)
    if phone_match:
        metadata["phone"] = phone_match.group(0).strip()

    # VTU / VVCE USN extraction if present (e.g., 4VV25CI414)
    usn_match = re.search(r"\b\d[A-Za-z]{2}\d{2}[A-Za-z]{2,3}\d{3}\b", text)
    if usn_match:
        metadata["usn"] = usn_match.group(0).upper()

    # CGPA detection if present (e.g., CGPA: 8.6 / 10)
    cgpa_match = re.search(r"(?:cgpa|gpa)\s*[:\-]?\s*(\d(?:\.\d{1,2})?)", text, re.IGNORECASE)
    if cgpa_match:
        try:
            cgpa_val = float(cgpa_match.group(1))
            if 4.0 <= cgpa_val <= 10.0:
                metadata["detected_cgpa"] = cgpa_val
        except ValueError:
            pass

    # Candidate name heuristic from top non-empty lines
    lines = [line.strip() for line in text.split("\n") if line.strip()]
    skip_words = r"resume|curriculum|vitae|page|contact|email|phone|usn|objective|summary|education|skills"
    for line in lines[:5]:
        if len(line.split()) in [2, 3, 4] and not re.search(skip_words, line, re.I):
            clean_name = re.sub(r"[^a-zA-Z\s.]", "", line).strip()
            if len(clean_name) > 3:
                metadata["name"] = clean_name.title()
                break

    return metadata
