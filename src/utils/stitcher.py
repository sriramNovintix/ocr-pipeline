"""
Text Stitcher Module
Merges direct text and OCR text while preserving correct page order.
"""


def stitch_page_texts(page_results):
    """
    Stitch extracted texts from all pages in correct order.
    
    Args:
        page_results: List of dicts containing page_number, text, and source
                     Each dict should have:
                     - page_number: int
                     - text: str
                     - source: str ('direct' or 'ocr')
                     - confidence: float (optional, for OCR pages)
    
    Returns:
        str: Single stitched text output with page markers
    """
    # Sort by page number to ensure correct order
    sorted_results = sorted(page_results, key=lambda x: x['page_number'])
    
    stitched_output = []
    
    for result in sorted_results:
        page_num = result['page_number']
        text = result['text']
        source = result.get('source', 'unknown')
        
        # Add page marker
        page_marker = f"--- Page {page_num} ---"
        stitched_output.append(page_marker)
        
        # Add text content
        if text and text.strip():
            stitched_output.append(text.strip())
        else:
            stitched_output.append("[No text extracted]")
        
        # Add blank line between pages for readability
        stitched_output.append("")
    
    return '\n'.join(stitched_output)


def create_page_result(page_number, text, source, confidence=None):
    """
    Create a standardized page result dictionary.
    
    Args:
        page_number: Page number (1-indexed)
        text: Extracted text
        source: Source of text ('direct' or 'ocr')
        confidence: OCR confidence score (optional)
        
    Returns:
        dict: Standardized page result
    """
    result = {
        'page_number': page_number,
        'text': text,
        'source': source
    }
    
    if confidence is not None:
        result['confidence'] = confidence
    
    return result
