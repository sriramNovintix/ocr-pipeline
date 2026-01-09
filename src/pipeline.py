"""
OCR Pipeline Module
Orchestrates the full OCR flow and handles routing logic.
"""

from pdf_analyzer import analyze_pdf
from pdf_to_image import convert_pages_to_images
from preprocessing import preprocess_image
from ocr_engine import initialize_ocr_engine
from stitcher import stitch_page_texts, create_page_result


class OCRPipeline:
    """Main OCR pipeline orchestrator."""
    
    def __init__(self, lang='en', apply_preprocessing=False):
        """
        Initialize OCR pipeline.
        
        Args:
            lang: Language code for OCR
            apply_preprocessing: Whether to apply image preprocessing
        """
        self.lang = lang
        self.apply_preprocessing = apply_preprocessing
        self.ocr_engine = None
    
    def process_pdf(self, pdf_path):
        """
        Process PDF document through the complete OCR pipeline.
        
        Args:
            pdf_path: Path to PDF file
            
        Returns:
            str: Stitched text output from all pages
        """
        # Step 1: Analyze PDF to detect selectable text and images
        print(f"Analyzing PDF: {pdf_path}")
        pdf_document, page_analysis = analyze_pdf(pdf_path)
        
        # Step 2: Process each page based on its content
        pages_needing_ocr = []
        page_results = []
        
        for page_info in page_analysis:
            page_num = page_info['page_number']
            has_text = page_info['has_selectable_text']
            has_images = page_info['has_images']
            needs_ocr = page_info['needs_ocr']
            
            if needs_ocr:
                # Page needs OCR (either no text, or has images)
                if has_images and has_text:
                    print(f"Page {page_num}: Has text + images, will combine both")
                elif has_images:
                    print(f"Page {page_num}: Has images only, marked for OCR")
                else:
                    print(f"Page {page_num}: No text, marked for OCR")
                pages_needing_ocr.append(page_num)
            else:
                # Pure text page, no images
                print(f"Page {page_num}: Extracting selectable text only")
                result = create_page_result(
                    page_number=page_num,
                    text=page_info['text'],
                    source='direct'
                )
                page_results.append(result)
        
        # Step 3: Process pages that need OCR
        if pages_needing_ocr:
            # Initialize OCR engine only if needed
            if self.ocr_engine is None:
                print("Initializing OCR engine...")
                self.ocr_engine = initialize_ocr_engine(lang=self.lang)
            
            # Convert pages to images
            print(f"Converting {len(pages_needing_ocr)} pages to images...")
            page_images = convert_pages_to_images(pdf_document, pages_needing_ocr)
            
            # Process each image with OCR
            for page_num in pages_needing_ocr:
                print(f"Page {page_num}: Running OCR...")
                image = page_images[page_num]
                
                # Apply preprocessing if enabled
                if self.apply_preprocessing:
                    image = preprocess_image(image, apply_grayscale=True, apply_thresholding=False)
                
                # Run OCR
                ocr_result = self.ocr_engine.extract_text_from_image(image)
                
                # Get the page info to check if we need to combine with existing text
                page_info = page_analysis[page_num - 1]
                
                # Combine OCR text with existing text if page has both
                if page_info['has_selectable_text'] and page_info['has_images']:
                    combined_text = page_info['text'] + "\n\n[OCR from images:]\n" + ocr_result['text']
                    source = 'hybrid'
                else:
                    combined_text = ocr_result['text']
                    source = 'ocr'
                
                # Create page result
                result = create_page_result(
                    page_number=page_num,
                    text=combined_text,
                    source=source,
                    confidence=ocr_result['confidence']
                )
                page_results.append(result)
                print(f"Page {page_num}: OCR complete (confidence: {ocr_result['confidence']:.2f})")
        
        # Step 4: Close PDF document
        pdf_document.close()
        
        # Step 5: Stitch all page texts in correct order
        print("Stitching page texts...")
        stitched_output = stitch_page_texts(page_results)
        
        print("Pipeline complete!")
        return stitched_output


def run_ocr_pipeline(pdf_path, lang='en', apply_preprocessing=False):
    """
    Convenience function to run the complete OCR pipeline.
    
    Args:
        pdf_path: Path to PDF file
        lang: Language code for OCR
        apply_preprocessing: Whether to apply image preprocessing
        
    Returns:
        str: Stitched text output from all pages
    """
    pipeline = OCRPipeline(lang=lang, apply_preprocessing=apply_preprocessing)
    return pipeline.process_pdf(pdf_path)
