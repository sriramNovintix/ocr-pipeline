# Project Structure Overview

## 📂 Directory Layout

```
ocr-engine/
│
├── 🚀 Main Entry Points (Root Level)
│   ├── app.py              # Web application entry point
│   ├── test_ocr.py         # Test OCR on single images
│   ├── main.py             # CLI for PDF processing
│   └── requirements.txt    # Dependencies
│
├── 📄 Documentation
│   ├── README.md           # Main documentation
│   └── STRUCTURE.md        # This file
│
├── 🎨 Frontend
│   └── templates/
│       └── index.html      # Web UI
│
└── 📦 Source Code (src/)
    │
    ├── 🤖 OCR Engines (ocr_engines/)
    │   ├── paddle_ocr.py       # PaddleOCR implementation
    │   └── deepseek_ocr.py     # DeepSeek OCR via Ollama
    │
    ├── 📑 PDF Processing (pdf_processing/)
    │   ├── analyzer.py         # Detect text/images in PDF pages
    │   ├── converter.py        # Convert PDF pages to images
    │   └── region_detector.py  # Detect and crop image regions
    │
    ├── 🛠️ Utilities (utils/)
    │   ├── preprocessing.py    # Image preprocessing functions
    │   └── stitcher.py         # Text stitching logic
    │
    ├── 🌐 Web Application (web/)
    │   └── app.py             # Flask routes and PDF processing
    │
    └── pipeline.py            # Main pipeline orchestrator
```

## 🔄 Data Flow

### Web Application Flow

```
User uploads PDF
    ↓
Flask receives file (web/app.py)
    ↓
For each page:
    ↓
PDF Analyzer (pdf_processing/analyzer.py)
    ├─→ Detects text blocks
    └─→ Detects image regions
    ↓
Region Detector (pdf_processing/region_detector.py)
    ├─→ Sorts elements by position
    └─→ Crops image regions
    ↓
For each element:
    ├─→ Text block? → Extract directly
    └─→ Image region? → Preprocess → OCR
    ↓
Preprocessing (utils/preprocessing.py)
    ├─→ Resize to optimal size
    ├─→ Pad if too small (white padding)
    ├─→ Auto-invert if dark background
    └─→ Optional: enhance contrast
    ↓
OCR Engine (ocr_engines/)
    ├─→ PaddleOCR (paddle_ocr.py)
    └─→ DeepSeek OCR (deepseek_ocr.py)
    ↓
Stitcher (utils/stitcher.py)
    └─→ Combine in reading order
    ↓
Return JSON to frontend
    ↓
Display page by page
```

## 🎯 Module Responsibilities

### OCR Engines (`src/ocr_engines/`)

**paddle_ocr.py**
- Initialize PaddleOCR
- Extract text from images
- Parse OCR results (rec_texts, rec_scores)
- Return text + confidence

**deepseek_ocr.py**
- Initialize Ollama connection
- Convert image to base64
- Call DeepSeek OCR model
- Parse LLM response

### PDF Processing (`src/pdf_processing/`)

**analyzer.py**
- Open PDF with PyMuPDF
- Check for selectable text
- Detect embedded images
- Determine if OCR is needed

**converter.py**
- Convert PDF pages to PIL Images
- Handle DPI settings
- Batch conversion support

**region_detector.py**
- Get text block positions
- Get image region positions
- Sort elements top-to-bottom
- Crop specific regions

### Utilities (`src/utils/`)

**preprocessing.py**
- Grayscale conversion
- Binary thresholding
- Color inversion detection
- Auto-invert for dark backgrounds
- Padding (white color)
- Resizing (1000-2000px optimal)
- Contrast enhancement

**stitcher.py**
- Create page result objects
- Stitch texts in order
- Format output with page markers

### Web Application (`src/web/`)

**app.py**
- Flask routes (/, /upload)
- File upload handling
- PDF processing orchestration
- OCR engine selection
- JSON response formatting

## 🔌 Key Integration Points

### 1. OCR Engine Selection

```python
# In src/web/app.py
ocr_engine_type = 'paddle'  # or 'deepseek'

def get_ocr_engine():
    if ocr_engine_type == 'paddle':
        from src.ocr_engines.paddle_ocr import initialize_ocr_engine
        return initialize_ocr_engine()
    elif ocr_engine_type == 'deepseek':
        from src.ocr_engines.deepseek_ocr import initialize_deepseek_ocr
        return initialize_deepseek_ocr()
```

### 2. Preprocessing Pipeline

```python
# In src/web/app.py
image = resize_image_to_optimal_size(image, min_size=100, max_size=2000)
image = pad_image_to_min_size(image, min_width=32, min_height=32)
if detect_inverted_colors(image):
    image = invert_image(image)
if apply_preprocessing:
    image = preprocess_image(image, enhance_contrast_flag=True)
```

### 3. Hybrid Processing

```python
# In src/web/app.py
for element in sorted_elements:
    if element['type'] == 'text':
        # Direct extraction
        final_elements.append(element['content'])
    elif element['type'] == 'image':
        # Crop → Preprocess → OCR
        cropped = crop_image_regions(page, [bbox])
        result = ocr_engine.extract_text_from_image(cropped)
        final_elements.append(result['text'])
```

## 🎨 Design Principles

1. **Modularity** - Each module has single responsibility
2. **Clean Imports** - All source code in `src/` folder
3. **Easy Entry Points** - Main files at root level
4. **Extensibility** - Easy to add new OCR engines
5. **Debugging** - Preprocessed images saved for inspection
6. **No Globals** - State passed through function parameters

## 🚀 Adding New OCR Engine

1. Create `src/ocr_engines/new_engine.py`
2. Implement `initialize_new_engine()` function
3. Implement class with `extract_text_from_image(image)` method
4. Return dict with `{'text': str, 'confidence': float}`
5. Update `src/web/app.py` to add engine option

## 📝 Notes

- All preprocessing images saved to `debug_preprocessed/`
- White padding ensures clean borders for OCR
- Size range 1000-2000px optimal for PaddleOCR
- Auto-invert handles white-on-dark text automatically
- Hybrid pages combine direct text + OCR seamlessly
