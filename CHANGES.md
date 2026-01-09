# Recent Changes

## DeepSeek OCR Updates

### 1. Removed Timeout ✅
- **Before**: 60 second timeout on Ollama calls
- **After**: No timeout - runs as long as needed
- **Reason**: Vision-LLM models can take longer for complex images

### 2. Save Preprocessed Images ✅
- **Feature**: DeepSeek OCR now saves the preprocessed image before sending to LLM
- **Location**: `debug_preprocessed/page_X_image_Y_deepseek.png`
- **Benefit**: You can see exactly what was sent to the LLM

### 3. White Padding ✅
- **Changed**: Padding color from black to white (RGB 255,255,255)
- **Location**: `src/utils/preprocessing.py` - `pad_image_to_min_size()`
- **Benefit**: Clean white borders improve OCR accuracy

## Usage Examples

### Test DeepSeek OCR on Single Image

```bash
python test_ocr.py image.jpg --engine deepseek
```

**What happens:**
1. Image loaded and resized (1000-2000px)
2. Auto-invert if dark background detected
3. White padding added if needed
4. Image saved to `debug_preprocessed/test_deepseek_preprocessed.png`
5. DeepSeek OCR called (no timeout)
6. Results displayed

### Web App with DeepSeek

Edit `src/web/app.py` line 23:
```python
ocr_engine_type = 'deepseek'  # Switch to DeepSeek
```

Then run:
```bash
python app.py
```

**What happens:**
1. Upload PDF
2. For each image region:
   - Crop image
   - Resize to optimal size
   - Add white padding
   - Auto-invert if needed
   - Save to `debug_preprocessed/page_X_image_Y.png`
   - Save again for DeepSeek: `page_X_image_Y_deepseek.png`
   - Call DeepSeek OCR (no timeout)
3. Stitch results in reading order

## Debug Images

After processing, check `debug_preprocessed/` folder:

```
debug_preprocessed/
├── page_1_image_1.png              # After all preprocessing
├── page_1_image_1_deepseek.png     # What was sent to DeepSeek
├── page_1_image_2.png
├── page_1_image_2_deepseek.png
└── ...
```

## Key Differences: PaddleOCR vs DeepSeek

| Feature | PaddleOCR | DeepSeek OCR |
|---------|-----------|--------------|
| Speed | Fast (seconds) | Slower (minutes) |
| Accuracy | Good | Excellent |
| Timeout | None needed | None (removed) |
| Confidence | 0-1 score | Always 1.0 |
| Debug Images | 1 per region | 2 per region |
| Special Chars | Good | Excellent |
| Layout | Good | Excellent |

## Configuration

### Switch OCR Engine

**File**: `src/web/app.py`
```python
# Line 23
ocr_engine_type = 'paddle'  # or 'deepseek'
```

### Adjust Image Size

**File**: `src/utils/preprocessing.py`
```python
def resize_image_to_optimal_size(image, min_size=1000, max_size=2000):
    # Adjust these values as needed
```

### Change Padding Color

**File**: `src/utils/preprocessing.py`
```python
def pad_image_to_min_size(image, min_width=32, min_height=32, fill_color=(255, 255, 255)):
    # fill_color = (R, G, B)
    # (255, 255, 255) = white
    # (0, 0, 0) = black
```

## Troubleshooting

### DeepSeek Taking Too Long?
- Check image size in `debug_preprocessed/`
- Reduce `max_size` in `resize_image_to_optimal_size()`
- Consider using PaddleOCR for faster results

### Ollama Not Found?
```bash
# Install Ollama
# Visit: https://ollama.ai

# Pull DeepSeek model
ollama pull deepseek-ocr:3b

# Verify
ollama list
```

### Images Not Saving?
- Check `debug_preprocessed/` folder exists
- Check write permissions
- Look for error messages in console

## Performance Tips

1. **Use PaddleOCR for speed** - Good for most documents
2. **Use DeepSeek for accuracy** - Best for complex layouts, special characters
3. **Resize large images** - Keep in 1000-2000px range
4. **Check debug images** - Verify preprocessing is working correctly
5. **White padding** - Ensures clean borders for better OCR

## Next Steps

- Compare PaddleOCR vs DeepSeek results on your documents
- Adjust preprocessing parameters based on debug images
- Choose the right engine for your use case
