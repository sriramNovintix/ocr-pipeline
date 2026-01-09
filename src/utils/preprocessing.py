"""
Image Preprocessing Module
Basic optional preprocessing functions for OCR improvement.
"""

import numpy as np
from PIL import Image, ImageOps


def convert_to_grayscale(image):
    """
    Convert image to grayscale.
    
    Args:
        image: PIL.Image object
        
    Returns:
        PIL.Image: Grayscale image
    """
    return image.convert('L')


def apply_threshold(image, threshold=127):
    """
    Apply simple binary thresholding to image.
    
    Args:
        image: PIL.Image object (should be grayscale)
        threshold: Threshold value (0-255)
        
    Returns:
        PIL.Image: Thresholded binary image
    """
    # Convert to numpy array
    img_array = np.array(image)
    
    # Apply threshold
    binary = np.where(img_array > threshold, 255, 0).astype(np.uint8)
    
    # Convert back to PIL Image
    return Image.fromarray(binary)


def detect_inverted_colors(image):
    """
    Detect if image has light text on dark background.
    
    Args:
        image: PIL.Image object
        
    Returns:
        bool: True if image appears to be inverted (light text on dark bg)
    """
    # Convert to grayscale for analysis
    if image.mode != 'L':
        gray = image.convert('L')
    else:
        gray = image
    
    # Calculate average brightness
    img_array = np.array(gray)
    avg_brightness = np.mean(img_array)
    
    # If average brightness is less than 128, it's likely dark background
    return avg_brightness < 128


def invert_image(image):
    """
    Invert image colors (useful for white text on dark background).
    
    Args:
        image: PIL.Image object
        
    Returns:
        PIL.Image: Inverted image
    """
    if image.mode == 'RGBA':
        r, g, b, a = image.split()
        rgb = Image.merge('RGB', (r, g, b))
        inverted_rgb = ImageOps.invert(rgb)
        r, g, b = inverted_rgb.split()
        return Image.merge('RGBA', (r, g, b, a))
    elif image.mode == 'RGB':
        return ImageOps.invert(image)
    elif image.mode == 'L':
        return ImageOps.invert(image)
    else:
        # Convert to RGB first
        rgb = image.convert('RGB')
        return ImageOps.invert(rgb)


def pad_image_to_min_size(image, min_width=32, min_height=32, fill_color=(255, 255, 255)):
    """
    Pad image to minimum dimensions if it's smaller.
    This helps PaddleOCR process small images better.
    
    Args:
        image: PIL.Image object
        min_width: Minimum width (default: 32)
        min_height: Minimum height (default: 32)
        fill_color: Padding color (default: white RGB)
        
    Returns:
        PIL.Image: Padded image
    """
    width, height = image.size
    
    # Calculate padding needed
    pad_width = max(0, min_width - width)
    pad_height = max(0, min_height - height)
    
    if pad_width > 0 or pad_height > 0:
        # Ensure image is in RGB mode for consistent padding
        if image.mode != 'RGB':
            image = image.convert('RGB')
        
        # Calculate padding for each side (center the image)
        left = pad_width // 2
        right = pad_width - left
        top = pad_height // 2
        bottom = pad_height - top
        
        # Add white padding
        padded = ImageOps.expand(image, border=(left, top, right, bottom), fill=fill_color)
        print(f"  Padded image from {(width, height)} to {padded.size} with white color")
        return padded
    
    return image


def resize_image_if_too_large(image, max_width=2000, max_height=2000):
    """
    Resize image if it exceeds maximum dimensions.
    Maintains aspect ratio.
    
    Args:
        image: PIL.Image object
        max_width: Maximum width (default: 2000)
        max_height: Maximum height (default: 2000)
        
    Returns:
        PIL.Image: Resized image if needed
    """
    width, height = image.size
    
    if width > max_width or height > max_height:
        # Calculate scaling factor to fit within max dimensions
        scale = min(max_width / width, max_height / height)
        new_width = int(width * scale)
        new_height = int(height * scale)
        
        resized = image.resize((new_width, new_height), Image.LANCZOS)
        print(f"  Resized image from {image.size} to {resized.size}")
        return resized
    
    return image


def resize_image_to_optimal_size(image, min_size=1000, max_size=2000):
    """
    Resize image to optimal size range for OCR.
    - If smaller than min_size, scale up
    - If larger than max_size, scale down
    - Maintains aspect ratio
    
    Args:
        image: PIL.Image object
        min_size: Minimum dimension (default: 1000)
        max_size: Maximum dimension (default: 2000)
        
    Returns:
        PIL.Image: Resized image
    """
    width, height = image.size
    max_dim = max(width, height)
    min_dim = min(width, height)
    
    # If image is too large, scale down
    if max_dim > max_size:
        scale = max_size / max_dim
        new_width = int(width * scale)
        new_height = int(height * scale)
        resized = image.resize((new_width, new_height), Image.LANCZOS)
        print(f"  Resized (too large) from {image.size} to {resized.size}")
        return resized
    
    # If image is too small, scale up
    elif max_dim < min_size:
        scale = min_size / max_dim
        new_width = int(width * scale)
        new_height = int(height * scale)
        resized = image.resize((new_width, new_height), Image.LANCZOS)
        print(f"  Resized (too small) from {image.size} to {resized.size}")
        return resized
    
    # Image is within optimal range
    return image


def enhance_contrast(image, factor=2.0):
    """
    Enhance image contrast for better OCR.
    
    Args:
        image: PIL.Image object
        factor: Contrast enhancement factor (default: 2.0)
        
    Returns:
        PIL.Image: Contrast-enhanced image
    """
    from PIL import ImageEnhance
    enhancer = ImageEnhance.Contrast(image)
    return enhancer.enhance(factor)


def preprocess_image(image, apply_grayscale=True, apply_thresholding=False, threshold=127, 
                     apply_padding=True, min_width=32, min_height=32, 
                     auto_invert=True, enhance_contrast_flag=False):
    """
    Apply basic preprocessing pipeline to image.
    
    Args:
        image: PIL.Image object
        apply_grayscale: Whether to convert to grayscale
        apply_thresholding: Whether to apply binary thresholding
        threshold: Threshold value if thresholding is enabled
        apply_padding: Whether to pad small images
        min_width: Minimum width for padding
        min_height: Minimum height for padding
        auto_invert: Automatically invert if light text on dark background detected
        enhance_contrast_flag: Whether to enhance contrast
        
    Returns:
        PIL.Image: Preprocessed image (always returns RGB for OCR compatibility)
    """
    processed = image
    
    # Auto-invert if light text on dark background
    if auto_invert and detect_inverted_colors(processed):
        print(f"  Detected inverted colors (light text on dark bg), inverting...")
        processed = invert_image(processed)
    
    # Apply padding first (before other operations)
    if apply_padding:
        processed = pad_image_to_min_size(processed, min_width, min_height)
    
    # Enhance contrast if requested
    if enhance_contrast_flag:
        processed = enhance_contrast(processed)
    
    if apply_grayscale:
        processed = convert_to_grayscale(processed)
    
    if apply_thresholding:
        processed = apply_threshold(processed, threshold)
    
    # Ensure image is in RGB mode for OCR
    if processed.mode != 'RGB':
        processed = processed.convert('RGB')
    
    return processed
