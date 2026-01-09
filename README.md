# Modular OCR Pipeline for PDF Documents

A clean, modular Python-based OCR pipeline with support for multiple OCR engines (PaddleOCR and DeepSeek OCR).

## 📁 Project Structure

```
ocr-engine/
├── app.py                      # Main entry point for web app
├── test_ocr.py                 # CLI tool to test OCR on images
├── main.py                     # CLI tool for PDF processing
├── requirements.txt            # Python dependencies
├── templates/                  # HTML templates for web UI
│   └── index.html
└── src/                        # Source code (modular)
    ├── ocr_engines/           # OCR engine implementations
    │   ├── paddle_ocr.py      # PaddleOCR engine
    │   └── deepseek_ocr.py    # DeepSeek OCR via Ollama
    ├── pdf_processing/        # PDF analysis and conversion
    │   ├── analyzer.py        # Detect text/images in PDF
    │   ├── converter.py       # PDF to image conversion
    │   └── region_detector.py # Region detection and cropping
    ├── utils/                 # Utility functions
    │   ├── preprocessing.py   # Image preprocessing
    │   └── stitcher.py        # Text stitching logic
    ├── web/                   # Web application
    │   └── app.py            # Flask routes and logic
    └── pipeline.py            # Main OCR pipeline orchestrator
```

## 🚀 Quick Start

### Installation

```bash
# Create virtual environment
python -m venv ocr_env

# Activate environment
ocr_env\Scripts\activate  # Windows
source ocr_env/bin/activate  # Linux/Mac

# Install dependencies
pip install -r requirements.txt
```

### For DeepSeek OCR (Optional)

```bash
# Install Ollama from https://ollama.ai
# Then pull the model:
ollama pull deepseek-ocr:3b
```

## 💻 Usage

### 1. Web Interface (Recommended)

```bash
python app.py
```

Then open http://localhost:5000 in your browser.

**Features:**
- Upload PDF files
- View extracted text page by page
- See confidence scores
- Toggle preprocessing options
- Automatic text/image detection

### 2. Test OCR on Single Image

```bash
# Test with PaddleOCR (default)
python test_ocr.py image.jpg

# Test with DeepSeek OCR
python test_ocr.py image.png --engine deepseek

# With preprocessing
python test_ocr.py image.jpg --engine paddle --preprocess
```

### 3. CLI PDF Processing

```bash
# Process PDF and print to console
python main.py document.pdf

# Save to file
python main.py document.pdf --output result.txt

# With preprocessing
python main.py document.pdf --preprocess
```

## 🎯 Features

### Intelligent Processing
- ✅ **Hybrid Detection** - Automatically detects editable text vs scanned images
- ✅ **Direct Text Extraction** - Extracts editable text without OCR (perfect quality)
- ✅ **Selective OCR** - Only OCRs embedded images/scanned content
- ✅ **Correct Reading Order** - Stitches text top-to-bottom, left-to-right

### Image Preprocessing
- ✅ **Auto Color Inversion** - Detects and inverts white text on dark backgrounds
- ✅ **Smart Resizing** - Optimizes image size (1000-2000px range)
- ✅ **White Padding** - Pads small images for better OCR
- ✅ **Contrast Enhancement** - Optional contrast boost
- ✅ **Debug Output** - Saves preprocessed images for inspection

### Multiple OCR Engines
- ✅ **PaddleOCR** - Fast, accurate, local processing
- ✅ **DeepSeek OCR** - Vision-LLM based OCR via Ollama

## 🔧 Configuration

### Switch OCR Engine in Web App

Edit `src/web/app.py`:

```python
ocr_engine_type = 'paddle'  # Options: 'paddle' or 'deepseek'
```

### Adjust Image Size Limits

Edit `src/utils/preprocessing.py`:

```python
def resize_image_to_optimal_size(image, min_size=1000, max_size=2000):
    # Adjust min_size and max_size as needed
```

## 📊 Output Format

```
--- Page 1 ---
<extracted text from page 1>

--- Page 2 ---
<extracted text from page 2>
```

## 🐛 Debugging

Preprocessed images are saved to `debug_preprocessed/` folder:
- `page_X_image_Y.png` - Each cropped image region
- Check these to verify preprocessing (inversion, padding, etc.)

## 📝 Requirements

- Python 3.8+
- PyMuPDF (PDF handling)
- PaddleOCR (OCR engine)
- Flask (web interface)
- Pillow (image processing)
- Ollama + deepseek-ocr:3b (optional, for DeepSeek OCR)

## 🎨 Architecture

The pipeline follows a modular design:

1. **PDF Analysis** - Detect text blocks and image regions
2. **Region Processing** - Extract text directly or crop images
3. **Preprocessing** - Resize, pad, invert, enhance
4. **OCR** - Run selected OCR engine on images only
5. **Stitching** - Combine results in correct reading order

## 📄 License

This project is provided as-is for educational and commercial use.
