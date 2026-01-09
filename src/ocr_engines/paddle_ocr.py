"""
OCR Engine Module
PaddleOCR initialization and OCR execution on images.
"""

from paddleocr import PaddleOCR
import numpy as np


class OCREngine:
    """Wrapper class for PaddleOCR engine."""
    
    def __init__(self, lang='en', use_angle_cls=True):
        """
        Initialize PaddleOCR engine.
        
        Args:
            lang: Language code (default: 'en')
            use_angle_cls: Whether to use angle classification
        """
        self.ocr = PaddleOCR(
            lang=lang,
            use_angle_cls=use_angle_cls
        )
    
    def extract_text_from_image(self, image):
        """
        Extract text from image using PaddleOCR.
        
        Args:
            image: PIL.Image object or numpy array
            
        Returns:
            dict: Contains 'text' (extracted text) and 'confidence' (average confidence score)
        """
        try:
            # Convert PIL Image to numpy array if needed
            if hasattr(image, 'convert'):
                # Ensure image is in RGB mode
                if image.mode != 'RGB':
                    image = image.convert('RGB')
                img_array = np.array(image)
            else:
                img_array = image
            
            # Ensure image is 3D array (height, width, channels)
            if len(img_array.shape) == 2:
                # Grayscale image - convert to RGB
                img_array = np.stack([img_array] * 3, axis=-1)
            elif len(img_array.shape) == 3 and img_array.shape[2] == 4:
                # RGBA image - convert to RGB
                img_array = img_array[:, :, :3]
            
            # Validate image shape
            if len(img_array.shape) != 3 or img_array.shape[2] != 3:
                print(f"Warning: Invalid image shape {img_array.shape}, skipping OCR")
                return {
                    'text': "",
                    'confidence': 0.0
                }
            
            # Run OCR
            result = self.ocr.ocr(img_array)
            
            # Extract text and confidence scores
            extracted_lines = []
            confidence_scores = []
            
            if result and len(result) > 0:
                # Get first page result
                page_result = result[0]
                
                # Check if it's the new OCRResult format (dict with 'rec_texts' and 'rec_scores')
                if isinstance(page_result, dict):
                    if 'rec_texts' in page_result and 'rec_scores' in page_result:
                        extracted_lines = page_result['rec_texts']
                        confidence_scores = page_result['rec_scores']
                    else:
                        print(f"Warning: Unknown dict format: {list(page_result.keys())}")
                
                # Check if it's the old format (list of [bbox, (text, confidence)])
                elif isinstance(page_result, list):
                    for line in page_result:
                        if line and isinstance(line, (list, tuple)) and len(line) >= 2:
                            try:
                                text_info = line[1]
                                if isinstance(text_info, (list, tuple)) and len(text_info) >= 2:
                                    text = str(text_info[0])
                                    confidence = float(text_info[1])
                                    extracted_lines.append(text)
                                    confidence_scores.append(confidence)
                            except (IndexError, TypeError, ValueError) as e:
                                print(f"Warning: Could not parse OCR line: {e}")
                                continue
            
            # Combine lines into single text
            full_text = '\n'.join(extracted_lines) if extracted_lines else ""
            avg_confidence = sum(confidence_scores) / len(confidence_scores) if confidence_scores else 0.0
            
            return {
                'text': full_text,
                'confidence': avg_confidence
            }
        
        except Exception as e:
            print(f"Error during OCR: {e}")
            import traceback
            traceback.print_exc()
            return {
                'text': "",
                'confidence': 0.0
            }


def initialize_ocr_engine(lang='en'):
    """
    Initialize and return OCR engine instance.
    
    Args:
        lang: Language code for OCR
        
    Returns:
        OCREngine: Initialized OCR engine
    """
    return OCREngine(lang=lang)
