# PDF Tools Pro

**Author:** Syed Aleem

A modern, full-featured PDF toolkit with a beautiful UI. Convert, edit, merge, split, and compress PDFs online with ease.

## Features

### Conversion Tools
- **PDF to Word** - Convert PDF documents to editable Word files
- **Word to PDF** - Convert Word documents to PDF format
- **PDF to Image** - Convert PDF pages to JPG, PNG, or TIFF images
- **Image to PDF** - Convert JPG, PNG, or TIFF images to PDF

### PDF Management Tools
- **Merge PDF** - Combine multiple PDFs into one (up to 5 files)
- **Split PDF** - Extract specific pages from your PDF
- **Compress PDF** - Reduce PDF file size
- **Rotate PDF** - Rotate PDF pages by 90, 180, or 270 degrees
- **Watermark PDF** - Add custom text watermark to your PDF

## Technology Stack

- **Frontend**: HTML5, CSS3, JavaScript (Vanilla)
- **Backend**: Python Flask
- **PDF Libraries**: PyPDF2, pdf2docx, pdf2image, img2pdf
- **UI Design**: Modern gradient-based design with smooth animations

## Installation

### Prerequisites

1. **Python 3.8 or higher**
2. **System Dependencies**:

   **Ubuntu/Debian:**
   ```bash
   sudo apt-get update
   sudo apt-get install poppler-utils libreoffice
   ```

   **macOS:**
   ```bash
   brew install poppler libreoffice
   ```

   **Windows:**
   - Download and install [Poppler for Windows](http://blog.alivate.com.au/poppler-windows/)
   - Add poppler's `bin/` directory to your PATH
   - Install Microsoft Word or LibreOffice

### Setup

1. **Clone or download this project**

2. **Create a virtual environment** (recommended):
   ```bash
   python -m venv venv

   # On Windows:
   venv\Scripts\activate

   # On macOS/Linux:
   source venv/bin/activate
   ```

3. **Install Python dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the Flask backend**:
   ```bash
   python app.py
   ```

   The server will start on `http://localhost:5000`

5. **Open the frontend**:
   - Simply open `index.html` in your web browser
   - Or use a local server (recommended):
     ```bash
     # Python 3
     python -m http.server 8000

     # Then visit http://localhost:8000
     ```

## Usage

1. Open the application in your browser
2. Select the tool you want to use from the homepage
3. Upload your file(s)
4. For some tools, configure options (format, page ranges, etc.)
5. Click convert/process
6. Download your processed file

## File Size Limits

- Maximum file size: **20MB** per file
- Merge PDF: Up to **5 files** at once

## Security

- All file processing happens on your local server
- Files are automatically deleted after processing
- No data is sent to external servers

## Project Structure

```
pdf-to-word-converter/
├── app.py              # Flask backend server
├── index.html          # Main frontend page
├── styles.css          # Modern CSS styling
├── script.js           # Frontend JavaScript
├── requirements.txt    # Python dependencies
├── README.md           # This file
├── uploads/            # Temporary upload folder (created automatically)
└── outputs/            # Temporary output folder (created automatically)
```

## Troubleshooting

### "Module not found" errors
Make sure you've installed all requirements:
```bash
pip install -r requirements.txt
```

### "Poppler not found" error
Install poppler-utils as described in the Prerequisites section.

### Word to PDF not working
Install LibreOffice (Linux/Mac) or ensure Microsoft Word is installed (Windows).

### CORS errors
Make sure the Flask server is running and the API_BASE URL in `script.js` matches your server address.

## Future Enhancements

- Digital signatures
- OCR text extraction
- Batch processing
- Cloud storage integration
- User accounts and history
- PDF form filling

## Author

**Syed Aleem**

## License

MIT License - feel free to use this project for personal or commercial purposes.

## Contributing

Contributions, issues, and feature requests are welcome!

---

**Developed by Syed Aleem** | Built with Flask and modern web technologies
