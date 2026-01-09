"""
Main Entry Point
Entry point to run the OCR pipeline.
"""

import argparse
import sys
from pathlib import Path
from pipeline import run_ocr_pipeline


def main():
    """Main function to execute OCR pipeline from command line."""
    
    # Set up argument parser
    parser = argparse.ArgumentParser(
        description='Modular OCR Pipeline for PDF Documents',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py input.pdf
  python main.py input.pdf --output result.txt
  python main.py input.pdf --lang en --preprocess
        """
    )
    
    parser.add_argument(
        'pdf_path',
        type=str,
        help='Path to the input PDF file'
    )
    
    parser.add_argument(
        '--output', '-o',
        type=str,
        default=None,
        help='Path to save the output text file (optional, prints to stdout if not specified)'
    )
    
    parser.add_argument(
        '--lang', '-l',
        type=str,
        default='en',
        help='Language code for OCR (default: en)'
    )
    
    parser.add_argument(
        '--preprocess', '-p',
        action='store_true',
        help='Apply basic image preprocessing before OCR'
    )
    
    # Parse arguments
    args = parser.parse_args()
    
    # Validate input file
    pdf_file = Path(args.pdf_path)
    if not pdf_file.exists():
        print(f"Error: PDF file not found: {args.pdf_path}", file=sys.stderr)
        sys.exit(1)
    
    if not pdf_file.suffix.lower() == '.pdf':
        print(f"Error: Input file must be a PDF: {args.pdf_path}", file=sys.stderr)
        sys.exit(1)
    
    try:
        # Run OCR pipeline
        print("=" * 60)
        print("Starting OCR Pipeline")
        print("=" * 60)
        
        result = run_ocr_pipeline(
            pdf_path=str(pdf_file),
            lang=args.lang,
            apply_preprocessing=args.preprocess
        )
        
        # Handle output
        if args.output:
            output_file = Path(args.output)
            output_file.write_text(result, encoding='utf-8')
            print(f"\nOutput saved to: {args.output}")
        else:
            print("\n" + "=" * 60)
            print("EXTRACTED TEXT OUTPUT")
            print("=" * 60)
            print(result)
        
        print("\n" + "=" * 60)
        print("Pipeline execution completed successfully!")
        print("=" * 60)
        
    except Exception as e:
        print(f"\nError during pipeline execution: {str(e)}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()
