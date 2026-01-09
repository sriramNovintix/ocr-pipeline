"""
Simple test script to upload an image and see OCR results.
"""

import sys
from PIL import Image
from ocr_engine import initialize_ocr_engine
from preprocessing import preprocess_image


def test_ocr_on_image(image_path, apply_preprocessing=False):
    """
    Test OCR on a single image file.
    
    Args:
        image_path: Path to image file (jpg, png, etc.)
        apply_preprocessing: Whether to apply preprocessing
    """
    from pathlib import Path
    
    print("=" * 60)
    print("OCR Test Script")
    print("=" * 60)
    
    # Load image
    print(f"\n1. Loading image: {image_path}")
    try:
        image = Image.open(image_path)
        print(f"   Image loaded: size={image.size}, mode={image.mode}")
    except Exception as e:
        print(f"   Error loading image: {e}")
        return
    
    # Apply preprocessing if requested
    if apply_preprocessing:
        print("\n2. Applying preprocessing with auto-invert and contrast enhancement...")
        from preprocessing import resize_image_to_optimal_size
        image = resize_image_to_optimal_size(image, min_size=1000, max_size=2000)
        image = preprocess_image(image, apply_grayscale=True, apply_thresholding=False, 
                                apply_padding=False, auto_invert=True, enhance_contrast_flag=True)
        print(f"   Preprocessed: size={image.size}, mode={image.mode}")
    else:
        print("\n2. Applying resize and auto-invert...")
        from preprocessing import resize_image_to_optimal_size, detect_inverted_colors, invert_image
        image = resize_image_to_optimal_size(image, min_size=1000, max_size=2000)
        if detect_inverted_colors(image):
            print("   Detected inverted colors, inverting...")
            image = invert_image(image)
        print(f"   Processed: size={image.size}, mode={image.mode}")
    
    # Save preprocessed image
    debug_folder = Path("debug_preprocessed")
    debug_folder.mkdir(exist_ok=True)
    preprocessed_path = debug_folder / f"test_preprocessed.png"
    image.save(preprocessed_path)
    print(f"   Saved preprocessed image: {preprocessed_path}")
    
    # Initialize OCR engine
    print("\n3. Initializing OCR engine...")
    try:
        ocr_engine = initialize_ocr_engine(lang='en')
        print("   OCR engine initialized")
    except Exception as e:
        print(f"   Error initializing OCR: {e}")
        return
    
    # Run OCR
    print("\n4. Running OCR...")
    try:
        result = ocr_engine.extract_text_from_image(image)
        print(f"   OCR complete!")
        print(f"   Confidence: {result['confidence']:.2%}")
        print(f"   Text length: {len(result['text'])} characters")
    except Exception as e:
        print(f"   Error during OCR: {e}")
        import traceback
        traceback.print_exc()
        return
    
    # Display results
    print("\n" + "=" * 60)
    print("EXTRACTED TEXT:")
    print("=" * 60)
    if result['text']:
        print(result['text'])
    else:
        print("[No text extracted]")
    
    print("\n" + "=" * 60)
    print(f"Confidence Score: {result['confidence']:.2%}")
    print(f"Preprocessed image saved: {preprocessed_path.absolute()}")
    print("=" * 60)


def main():
    """Main function."""
    if len(sys.argv) < 2:
        print("Usage: python test.py <image_path> [--preprocess]")
        print("\nExample:")
        print("  python test.py sample.jpg")
        print("  python test.py sample.png --preprocess")
        sys.exit(1)
    
    image_path = sys.argv[1]
    apply_preprocessing = '--preprocess' in sys.argv or '-p' in sys.argv
    
    test_ocr_on_image(image_path, apply_preprocessing)


if __name__ == '__main__':
    main()
