"""
DeepSeek OCR Engine Module
Uses Ollama with deepseek-ocr:3b model for text extraction.
"""

import subprocess
import json
import base64
from io import BytesIO
import numpy as np


class DeepSeekOCR:
    """Wrapper class for DeepSeek OCR via Ollama."""
    
    def __init__(self, model_name='deepseek-ocr:3b'):
        """
        Initialize DeepSeek OCR engine.
        
        Args:
            model_name: Ollama model name (default: 'deepseek-ocr:3b')
        """
        self.model_name = model_name
        self._check_ollama()
    
    def _check_ollama(self):
        """Check if Ollama is installed and model is available."""
        try:
            result = subprocess.run(
                ['ollama', 'list'],
                capture_output=True,
                text=True,
                timeout=5
            )
            if self.model_name not in result.stdout:
                print(f"Warning: Model '{self.model_name}' not found in Ollama")
                print(f"Available models:\n{result.stdout}")
        except FileNotFoundError:
            raise RuntimeError("Ollama is not installed. Please install from https://ollama.ai")
        except Exception as e:
            print(f"Warning: Could not check Ollama status: {e}")
    
    def extract_text_from_image(self, image, save_path=None):
        """
        Extract text from image using DeepSeek OCR.
        
        Args:
            image: PIL.Image object or numpy array
            save_path: Optional path to save the preprocessed image before OCR
            
        Returns:
            dict: Contains 'text' (extracted text) and 'confidence' (always 1.0 for LLM)
        """
        try:
            # Convert image to PIL if needed
            if not hasattr(image, 'convert'):
                from PIL import Image
                image = Image.fromarray(image)
            
            # Save preprocessed image if path provided
            if save_path:
                image.save(save_path)
                print(f"  Saved preprocessed image for DeepSeek: {save_path}")
            
            # Convert image to base64
            buffered = BytesIO()
            image.save(buffered, format="PNG")
            img_base64 = base64.b64encode(buffered.getvalue()).decode('utf-8')
            
            # Prepare prompt for OCR
            prompt = "Extract all text from this image. Return only the text content, maintaining the original layout and order and special characters."
            
            # Call Ollama API without timeout
            payload = {
                "model": self.model_name,
                "prompt": prompt,
                "images": [img_base64],
                "stream": False
            }
            
            print(f"  Calling DeepSeek OCR (this may take a while)...")
            result = subprocess.run(
                ['ollama', 'run', self.model_name],
                input=json.dumps(payload),
                capture_output=True,
                text=True
                # No timeout - let it run as long as needed
            )
            
            if result.returncode == 0:
                # Parse response
                try:
                    response = json.loads(result.stdout)
                    text = response.get('response', '').strip()
                except json.JSONDecodeError:
                    # If not JSON, treat as plain text
                    text = result.stdout.strip()
                
                print(f"  DeepSeek OCR complete: {len(text)} characters extracted")
                return {
                    'text': text,
                    'confidence': 1.0  # LLMs don't provide confidence scores
                }
            else:
                print(f"Error from Ollama: {result.stderr}")
                return {
                    'text': "",
                    'confidence': 0.0
                }
        
        except Exception as e:
            print(f"Error during DeepSeek OCR: {e}")
            import traceback
            traceback.print_exc()
            return {
                'text': "",
                'confidence': 0.0
            }


def initialize_deepseek_ocr(model_name='deepseek-ocr:3b'):
    """
    Initialize and return DeepSeek OCR engine instance.
    
    Args:
        model_name: Ollama model name
        
    Returns:
        DeepSeekOCR: Initialized OCR engine
    """
    return DeepSeekOCR(model_name=model_name)
