"""
PDF to Image Converter Module
Converts non-selectable PDF pages to images for OCR processing.
"""

import fitz  # PyMuPDF
from PIL import Image
import io


def convert_page_to_image(page, dpi=300):
    """
    Convert a single PDF page to a PIL Image.
    
    Args:
        page: PyMuPDF page object
        dpi: Resolution for image conversion (default: 300)
        
    Returns:
        PIL.Image: Image representation of the PDF page
    """
    # Convert page to pixmap with specified DPI
    zoom = dpi / 72  # 72 is the default DPI
    mat = fitz.Matrix(zoom, zoom)
    pix = page.get_pixmap(matrix=mat)
    
    # Convert pixmap to PIL Image
    img_data = pix.tobytes("png")
    image = Image.open(io.BytesIO(img_data))
    
    return image


def convert_pages_to_images(pdf_document, page_numbers):
    """
    Convert multiple PDF pages to images.
    
    Args:
        pdf_document: PyMuPDF document object
        page_numbers: List of page numbers (1-indexed) to convert
        
    Returns:
        dict: Mapping of page_number -> PIL.Image
    """
    images = {}
    
    for page_num in page_numbers:
        page = pdf_document[page_num - 1]  # Convert to 0-indexed
        image = convert_page_to_image(page)
        images[page_num] = image
    
    return images
