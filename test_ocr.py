"""
Test OCR on Single Image
Simple CLI tool to test OCR engines on individual images.
"""

import sys
from pathlib import Path
from PIL import Image

def test_paddle_ocr(image_path, apply_preprocessing=False):
    """Test PaddleOCR on image."""
    from src.ocr_engines.paddle_ocr import initialize_ocr_engine
    from src.utils.preprocessing import preprocess_image, resize_image_to_optimal_size, detect_inverted_colors, invert_image
    
    print("\n" + "=" * 60)
    print("Testing PaddleOCR")
    print("=" * 60)
    
    # Load image
    image = Image.open(image_path)
    print(f"Image loaded: {image.size}, {image.mode}")
    
    # Preprocess
    image = resize_image_to_optimal_size(image, min_size=1000, max_size=2000)
    if apply_preprocessing:
        image = preprocess_image(image, auto_invert=True, enhance_contrast_flag=True)
    elif detect_inverted_colors(image):
        image = invert_image(image)
    
    # Save preprocessed
    debug_folder = Path("debug_preprocessed")
    debug_folder.mkdir(exist_ok=True)
    preprocessed_path = debug_folder / "test_paddle.png"
    image.save(preprocessed_path)
    print(f"Preprocessed saved: {preprocessed_path}")
    
    # OCR
    print("Running PaddleOCR...")
    ocr = initialize_ocr_engine()
    result = ocr.extract_text_from_image(image)
    
    print(f"\nConfidence: {result['confidence']:.2%}")
    print(f"Text length: {len(result['text'])} chars")
    print("\n" + "-" * 60)
    print(result['text'])
    print("-" * 60)
    
    return result


def test_deepseek_ocr(image_path, apply_preprocessing=False):
    """Test DeepSeek OCR on image."""
    from src.ocr_engines.deepseek_ocr import initialize_deepseek_ocr
    from src.utils.preprocessing import preprocess_image, resize_image_to_optimal_size, detect_inverted_colors, invert_image
    
    print("\n" + "=" * 60)
    print("Testing DeepSeek OCR")
    print("=" * 60)
    
    # Load image
    image = Image.open(image_path)
    print(f"Image loaded: {image.size}, {image.mode}")
    
    # Preprocess
    image = resize_image_to_optimal_size(image, min_size=1000, max_size=2000)
    if apply_preprocessing:
        image = preprocess_image(image, auto_invert=True, enhance_contrast_flag=True)
    elif detect_inverted_colors(image):
        image = invert_image(image)
    
    # Save preprocessed (DeepSeek will also save it)
    debug_folder = Path("debug_preprocessed")
    debug_folder.mkdir(exist_ok=True)
    preprocessed_path = debug_folder / "test_deepseek_preprocessed.png"
    
    # OCR
    print("Running DeepSeek OCR (no timeout, may take a while)...")
    ocr = initialize_deepseek_ocr()
    result = ocr.extract_text_from_image(image, save_path=preprocessed_path)
    
    print(f"\nConfidence: {result['confidence']:.2%}")
    print(f"Text length: {len(result['text'])} chars")
    print(f"Preprocessed image saved: {preprocessed_path}")
    print("\n" + "-" * 60)
    print(result['text'])
    print("-" * 60)
    
    return result


def main():
    if len(sys.argv) < 2:
        print("Usage: python test_ocr.py <image_path> [--engine paddle|deepseek] [--preprocess]")
        print("\nExamples:")
        print("  python test_ocr.py image.jpg")
        print("  python test_ocr.py image.png --engine deepseek")
        print("  python test_ocr.py image.jpg --engine paddle --preprocess")
        sys.exit(1)
    
    image_path = sys.argv[1]
    engine = 'paddle'  # default
    apply_preprocessing = '--preprocess' in sys.argv or '-p' in sys.argv
    
    # Parse engine argument
    if '--engine' in sys.argv:
        idx = sys.argv.index('--engine')
        if idx + 1 < len(sys.argv):
            engine = sys.argv[idx + 1]
    
    # Run test
    if engine == 'paddle':
        test_paddle_ocr(image_path, apply_preprocessing)
    elif engine == 'deepseek':
        test_deepseek_ocr(image_path, apply_preprocessing)
    else:
        print(f"Unknown engine: {engine}")
        print("Available engines: paddle, deepseek")
        sys.exit(1)


if __name__ == '__main__':
    main()
