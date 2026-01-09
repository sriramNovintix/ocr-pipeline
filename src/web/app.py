"""
Flask Web Application for OCR Pipeline
Simple UI to upload PDF and view extracted text page by page.
"""

from flask import Flask, render_template, request, jsonify
from werkzeug.utils import secure_filename
import os
from pathlib import Path
import tempfile

from src.pdf_processing.analyzer import analyze_pdf
from src.pdf_processing.region_detector import analyze_page_regions, crop_image_regions
from src.utils.preprocessing import preprocess_image, resize_image_to_optimal_size, pad_image_to_min_size, detect_inverted_colors, invert_image
from src.ocr_engines.paddle_ocr import initialize_ocr_engine
from src.utils.stitcher import create_page_result

app = Flask(__name__, template_folder='../../templates')
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50MB max file size
app.config['UPLOAD_FOLDER'] = tempfile.gettempdir()

# Initialize OCR engine once at startup
ocr_engine = None
ocr_engine_type = 'paddle'  # Options: 'paddle' or 'deepseek'


def get_ocr_engine():
    """Lazy initialization of OCR engine."""
    global ocr_engine
    if ocr_engine is None:
        if ocr_engine_type == 'paddle':
            ocr_engine = initialize_ocr_engine(lang='en')
        elif ocr_engine_type == 'deepseek':
            from src.ocr_engines.deepseek_ocr import initialize_deepseek_ocr
            ocr_engine = initialize_deepseek_ocr()
    return ocr_engine


@app.route('/')
def index():
    """Render the main page."""
    return render_template('index.html')


@app.route('/upload', methods=['POST'])
def upload_pdf():
    """Handle PDF upload and process it."""
    if 'pdf_file' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400
    
    file = request.files['pdf_file']
    
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    if not file.filename.lower().endswith('.pdf'):
        return jsonify({'error': 'File must be a PDF'}), 400
    
    try:
        # Save uploaded file temporarily
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        # Process PDF
        apply_preprocessing = request.form.get('preprocess', 'false') == 'true'
        page_results = process_pdf_for_ui(filepath, apply_preprocessing)
        
        # Clean up temporary file
        os.remove(filepath)
        
        return jsonify({
            'success': True,
            'pages': page_results
        })
    
    except Exception as e:
        import traceback
        error_details = traceback.format_exc()
        print(f"Error processing PDF: {error_details}")
        return jsonify({'error': str(e), 'details': error_details}), 500


def process_pdf_for_ui(pdf_path, apply_preprocessing=False):
    """
    Process PDF with intelligent region detection and OCR.
    Extracts editable text directly, OCRs only embedded images.
    
    Args:
        pdf_path: Path to PDF file
        apply_preprocessing: Whether to apply image preprocessing
        
    Returns:
        list: List of dicts with page_number, text, source, and confidence
    """
    import fitz
    import os
    from pathlib import Path
    
    pdf_document = fitz.open(pdf_path)
    page_results = []
    
    # Create debug folder for preprocessed images
    debug_folder = Path("debug_preprocessed")
    debug_folder.mkdir(exist_ok=True)
    
    for page_num in range(len(pdf_document)):
        page = pdf_document[page_num]
        page_number = page_num + 1
        
        print(f"\n=== Processing Page {page_number} ===")
        
        # Analyze page regions
        region_info = analyze_page_regions(page)
        text_blocks = region_info['text_blocks']
        image_regions = region_info['image_regions']
        sorted_elements = region_info['sorted_elements']
        
        print(f"Text blocks found: {len(text_blocks)}")
        print(f"Image regions found: {len(image_regions)}")
        
        if not image_regions:
            # Pure text page - just extract text directly
            text = page.get_text()
            print(f"Pure text page, extracted {len(text)} characters")
            result = create_page_result(
                page_number=page_number,
                text=text,
                source='direct'
            )
            page_results.append(result)
        else:
            # Hybrid page - has both text and images
            print(f"Hybrid page: extracting text directly and OCRing images")
            
            engine = get_ocr_engine()
            
            # Process each element in sorted order
            final_elements = []
            
            for idx, element in enumerate(sorted_elements):
                if element['type'] == 'text':
                    # Text block - already extracted
                    print(f"  Element {idx+1}: Text block ({len(element['content'])} chars)")
                    final_elements.append({
                        'type': 'text',
                        'content': element['content'],
                        'bbox': element['bbox']
                    })
                
                elif element['type'] == 'image':
                    # Image region - needs OCR
                    bbox = element['bbox']
                    print(f"  Element {idx+1}: Image region at {bbox}")
                    
                    # Crop the image region
                    cropped = crop_image_regions(page, [bbox])
                    
                    if cropped:
                        image = cropped[0]['image']
                        print(f"    Cropped image: size={image.size}, mode={image.mode}")
                        
                        # Resize to optimal size
                        image = resize_image_to_optimal_size(image, min_size=100, max_size=2000)
                        
                        # Pad small images with white color
                        image = pad_image_to_min_size(image, min_width=32, min_height=32)
                        
                        # Apply preprocessing
                        if apply_preprocessing:
                            image = preprocess_image(image, apply_grayscale=True, apply_thresholding=False,
                                                    apply_padding=False, auto_invert=True, enhance_contrast_flag=True)
                        else:
                            # Always apply auto-invert
                            if detect_inverted_colors(image):
                                print(f"    Auto-inverting image")
                                image = invert_image(image)
                        
                        # Save preprocessed image
                        debug_path = debug_folder / f"page_{page_number}_image_{idx+1}.png"
                        image.save(debug_path)
                        print(f"    Saved: {debug_path}")
                        
                        # Run OCR (pass save_path for DeepSeek)
                        if ocr_engine_type == 'deepseek':
                            # DeepSeek will save the image internally
                            deepseek_path = debug_folder / f"page_{page_number}_image_{idx+1}_deepseek.png"
                            ocr_result = engine.extract_text_from_image(image, save_path=deepseek_path)
                        else:
                            # PaddleOCR doesn't need save_path parameter
                            ocr_result = engine.extract_text_from_image(image)
                        
                        print(f"    OCR: {len(ocr_result['text'])} chars, confidence={ocr_result['confidence']:.2f}")
                        
                        final_elements.append({
                            'type': 'image_ocr',
                            'content': ocr_result['text'],
                            'confidence': ocr_result['confidence'],
                            'bbox': bbox
                        })
            
            # Stitch all elements in order
            stitched_parts = []
            total_confidence = 0
            ocr_count = 0
            
            for element in final_elements:
                if element['content'] and element['content'].strip():
                    stitched_parts.append(element['content'].strip())
                    if element['type'] == 'image_ocr':
                        total_confidence += element.get('confidence', 0)
                        ocr_count += 1
            
            final_text = '\n\n'.join(stitched_parts)
            avg_confidence = total_confidence / ocr_count if ocr_count > 0 else None
            
            print(f"Final text: {len(final_text)} characters")
            print(f"Elements: {len([e for e in final_elements if e['type']=='text'])} text, {ocr_count} OCR")
            
            result = create_page_result(
                page_number=page_number,
                text=final_text,
                source='hybrid',
                confidence=avg_confidence
            )
            page_results.append(result)
    
    pdf_document.close()
    print(f"\n=== Total pages processed: {len(page_results)} ===")
    print(f"Preprocessed images saved in: {debug_folder.absolute()}")
    return page_results


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
