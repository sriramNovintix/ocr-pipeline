"""
PDF Analyzer Module
Detects selectable text per page and extracts direct text when available.
Also detects embedded images that need OCR processing.
"""

import fitz  # PyMuPDF


def has_selectable_text(page):
    """
    Check if a PDF page contains selectable/embedded text.
    
    Args:
        page: PyMuPDF page object
        
    Returns:
        bool: True if page has selectable text, False otherwise
    """
    text = page.get_text().strip()
    return len(text) > 0


def has_images(page):
    """
    Check if a PDF page contains embedded images.
    
    Args:
        page: PyMuPDF page object
        
    Returns:
        bool: True if page has images, False otherwise
    """
    image_list = page.get_images(full=False)
    return len(image_list) > 0


def extract_text_from_page(page):
    """
    Extract text directly from a PDF page with selectable text.
    
    Args:
        page: PyMuPDF page object
        
    Returns:
        str: Extracted text from the page
    """
    return page.get_text()


def analyze_pdf(pdf_path):
    """
    Analyze PDF document and determine which pages have selectable text and/or images.
    
    Args:
        pdf_path: Path to the PDF file
        
    Returns:
        tuple: (pdf_document, page_analysis)
            - pdf_document: PyMuPDF document object
            - page_analysis: List of dicts with page info
    """
    pdf_document = fitz.open(pdf_path)
    page_analysis = []
    
    for page_num in range(len(pdf_document)):
        page = pdf_document[page_num]
        has_text = has_selectable_text(page)
        has_imgs = has_images(page)
        
        # Determine if page needs OCR:
        # - If page has no text at all, needs OCR
        # - If page has images, needs OCR for those images (even if it has some text)
        needs_ocr = not has_text or has_imgs
        
        page_info = {
            'page_number': page_num + 1,
            'has_selectable_text': has_text,
            'has_images': has_imgs,
            'needs_ocr': needs_ocr,
            'text': extract_text_from_page(page) if has_text else None
        }
        page_analysis.append(page_info)
    
    return pdf_document, page_analysis
