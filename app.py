"""
Main Entry Point - Flask Web Application
Run this file to start the OCR web interface.
"""

from src.web.app import app

if __name__ == '__main__':
    print("=" * 60)
    print("OCR Pipeline Web Application")
    print("=" * 60)
    print("\nStarting server...")
    print("Open your browser to: http://localhost:5000")
    print("\nPress CTRL+C to quit")
    print("=" * 60)
    app.run(debug=True, host='0.0.0.0', port=5000)
