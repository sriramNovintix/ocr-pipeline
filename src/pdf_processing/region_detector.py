"""
Region Detector Module
Detects text regions and image regions in PDF pages for intelligent processing.
"""

import fitz  # PyMuPDF
from PIL import Image
import io


def get_text_blocks_with_positions(page):
    """
    Extract text blocks with their bounding box positions.
    
    Args:
        page: PyMuPDF page object
        
    Returns:
        list: List of dicts with 'bbox' (x0, y0, x1, y1) and 'text'
    """
    try:
        blocks = page.get_text("blocks")  # Returns list of (x0, y0, x1, y1, "text", block_no, block_type)
    except Exception as e:
        print(f"Warning: Could not get text blocks: {e}")
        return []
    
    text_blocks = []
    for block in blocks:
        try:
            if len(block) >= 5:
                bbox = (block[0], block[1], block[2], block[3])
                text = block[4].strip()
                if text:  # Only include blocks with actual text
                    text_blocks.append({
                        'bbox': bbox,
                        'text': text
                    })
        except Exception as e:
            print(f"Warning: Could not parse text block: {e}")
            continue
    
    return text_blocks


def get_image_regions(page):
    """
    Get bounding boxes of all images in the page.
    
    Args:
        page: PyMuPDF page object
        
    Returns:
        list: List of image bounding boxes (x0, y0, x1, y1)
    """
    image_list = page.get_images(full=False)
    image_regions = []
    
    if not image_list:
        return image_regions
    
    # Try to get image positions using different methods
    for img_index, img in enumerate(image_list):
        xref = img[0]
        
        try:
            # Method 1: Try get_image_rects (newer PyMuPDF)
            if hasattr(page, 'get_image_rects'):
                rects = page.get_image_rects(xref)
                for rect in rects:
                    image_regions.append((rect.x0, rect.y0, rect.x1, rect.y1))
            else:
                # Method 2: Parse page content to find image positions (fallback)
                # This is more complex, so for now use page bounds
                page_rect = page.rect
                image_regions.append((page_rect.x0, page_rect.y0, page_rect.x1, page_rect.y1))
                break  # Only add once for all images
        except Exception as e:
            print(f"Warning: Could not get position for image {xref}: {e}")
            # Fallback: use entire page
            page_rect = page.rect
            image_regions.append((page_rect.x0, page_rect.y0, page_rect.x1, page_rect.y1))
            break
    
    return image_regions


def crop_image_regions(page, image_regions, dpi=300):
    """
    Crop only the image regions from a page.
    
    Args:
        page: PyMuPDF page object
        image_regions: List of bounding boxes (x0, y0, x1, y1)
        dpi: Resolution for image conversion
        
    Returns:
        list: List of dicts with 'bbox' and 'image' (PIL Image)
    """
    zoom = dpi / 72
    mat = fitz.Matrix(zoom, zoom)
    
    cropped_images = []
    
    for bbox in image_regions:
        try:
            # Create a rectangle for the region
            rect = fitz.Rect(bbox)
            
            # Get pixmap of just this region
            pix = page.get_pixmap(matrix=mat, clip=rect)
            
            # Convert to PIL Image
            img_data = pix.tobytes("png")
            image = Image.open(io.BytesIO(img_data))
            
            cropped_images.append({
                'bbox': bbox,
                'image': image
            })
        except Exception as e:
            print(f"Warning: Could not crop region {bbox}: {e}")
            continue
    
    return cropped_images


def sort_elements_top_to_bottom(elements):
    """
    Sort text blocks and image regions from top to bottom, left to right.
    
    Args:
        elements: List of dicts with 'bbox', 'type', and 'content'/'image'
        
    Returns:
        list: Sorted elements
    """
    # Sort by y0 (top position) first, then by x0 (left position)
    return sorted(elements, key=lambda e: (e['bbox'][1], e['bbox'][0]))


def analyze_page_regions(page):
    """
    Analyze a page and separate text regions from image regions.
    
    Args:
        page: PyMuPDF page object
        
    Returns:
        dict: Contains 'text_blocks', 'image_regions', and 'sorted_elements'
    """
    # Get text blocks with positions
    text_blocks = get_text_blocks_with_positions(page)
    
    # Get image regions
    image_regions = get_image_regions(page)
    
    # Combine into sorted elements for proper stitching
    all_elements = []
    
    # Add text blocks
    for block in text_blocks:
        all_elements.append({
            'type': 'text',
            'bbox': block['bbox'],
            'content': block['text']
        })
    
    # Add image regions (will be filled with OCR text later)
    for bbox in image_regions:
        all_elements.append({
            'type': 'image',
            'bbox': bbox,
            'content': None  # Will be filled with OCR result
        })
    
    # Sort from top to bottom
    sorted_elements = sort_elements_top_to_bottom(all_elements)
    
    return {
        'text_blocks': text_blocks,
        'image_regions': image_regions,
        'sorted_elements': sorted_elements
    }
