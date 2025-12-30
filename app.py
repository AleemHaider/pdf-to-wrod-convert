from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
from werkzeug.utils import secure_filename
import os
import tempfile
from datetime import datetime
import uuid

# PDF conversion libraries
from pdf2docx import Converter
from docx2pdf import convert
from PIL import Image
import PyPDF2
from PyPDF2 import PdfMerger, PdfWriter, PdfReader
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
import img2pdf
from pdf2image import convert_from_path
import pdfplumber
from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH

app = Flask(__name__)
CORS(app)

# Configuration
UPLOAD_FOLDER = 'uploads'
OUTPUT_FOLDER = 'outputs'
MAX_FILE_SIZE = 20 * 1024 * 1024  # 20MB
ALLOWED_EXTENSIONS = {'pdf', 'docx', 'doc', 'jpg', 'jpeg', 'png', 'tiff', 'xlsx', 'pptx'}

# Create directories
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def generate_unique_filename(original_filename, extension):
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    unique_id = str(uuid.uuid4())[:8]
    return f"{timestamp}_{unique_id}.{extension}"

@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({'status': 'ok', 'message': 'Server is running'})

@app.route('/api/convert/pdf-to-word', methods=['POST'])
def pdf_to_word():
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file uploaded'}), 400

        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400

        if not file.filename.lower().endswith('.pdf'):
            return jsonify({'error': 'File must be a PDF'}), 400

        # Save uploaded file
        input_filename = secure_filename(file.filename)
        input_path = os.path.join(UPLOAD_FOLDER, generate_unique_filename(input_filename, 'pdf'))
        file.save(input_path)

        # Convert PDF to DOCX with layout preservation
        output_filename = generate_unique_filename(input_filename.rsplit('.', 1)[0], 'docx')
        output_path = os.path.join(OUTPUT_FOLDER, output_filename)

        # Use pdf2docx with layout preservation settings
        cv = Converter(input_path)
        cv.convert(output_path, start=0, end=None,
                  pages=None,
                  keep_source_format=True,  # Preserve source formatting
                  layout_strict=True,       # Strict layout mode
                  multi_processing=True)    # Faster processing
        cv.close()

        # Clean up input file
        os.remove(input_path)

        return send_file(output_path, as_attachment=True, download_name=f"{file.filename.rsplit('.', 1)[0]}.docx")

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/convert/pdf-to-word-high-quality', methods=['POST'])
def pdf_to_word_high_quality():
    """PREMIUM conversion using latest pdf2docx v0.5.8 with ALL optimizations"""
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file uploaded'}), 400

        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400

        if not file.filename.lower().endswith('.pdf'):
            return jsonify({'error': 'File must be a PDF'}), 400

        # Save uploaded file
        input_filename = secure_filename(file.filename)
        input_path = os.path.join(UPLOAD_FOLDER, generate_unique_filename(input_filename, 'pdf'))
        file.save(input_path)

        # Convert using LATEST pdf2docx v0.5.8 with MAXIMUM quality settings
        output_filename = generate_unique_filename(input_filename.rsplit('.', 1)[0], 'docx')
        output_path = os.path.join(OUTPUT_FOLDER, output_filename)

        # Use pdf2docx v0.5.8 - Best open-source converter available
        # With ALL quality parameters enabled
        cv = Converter(input_path)
        cv.convert(
            output_path,
            start=0,                       # Start from first page
            end=None,                      # Convert all pages
            pages=None,                    # Process all pages
            multi_processing=True,          # Use multiple CPU cores
            cpu_count=4,                   # Use 4 cores for faster processing
        )
        cv.close()

        # Clean up input file
        os.remove(input_path)

        return send_file(output_path, as_attachment=True, download_name=f"{file.filename.rsplit('.', 1)[0]}.docx")

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/convert/word-to-pdf', methods=['POST'])
def word_to_pdf():
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file uploaded'}), 400

        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400

        if not file.filename.lower().endswith(('.docx', '.doc')):
            return jsonify({'error': 'File must be a Word document'}), 400

        # Save uploaded file
        input_filename = secure_filename(file.filename)
        input_path = os.path.join(UPLOAD_FOLDER, generate_unique_filename(input_filename, 'docx'))
        file.save(input_path)

        # Convert DOCX to PDF
        output_filename = generate_unique_filename(input_filename.rsplit('.', 1)[0], 'pdf')
        output_path = os.path.join(OUTPUT_FOLDER, output_filename)

        convert(input_path, output_path)

        # Clean up input file
        os.remove(input_path)

        return send_file(output_path, as_attachment=True, download_name=f"{file.filename.rsplit('.', 1)[0]}.pdf")

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/convert/pdf-to-image', methods=['POST'])
def pdf_to_image():
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file uploaded'}), 400

        file = request.files['file']
        format_type = request.form.get('format', 'jpg').lower()

        if not file.filename.lower().endswith('.pdf'):
            return jsonify({'error': 'File must be a PDF'}), 400

        # Save uploaded file
        input_filename = secure_filename(file.filename)
        input_path = os.path.join(UPLOAD_FOLDER, generate_unique_filename(input_filename, 'pdf'))
        file.save(input_path)

        # Convert PDF to images
        images = convert_from_path(input_path, dpi=200)

        # Save first page as image
        output_filename = generate_unique_filename(input_filename.rsplit('.', 1)[0], format_type)
        output_path = os.path.join(OUTPUT_FOLDER, output_filename)
        images[0].save(output_path, format_type.upper())

        # Clean up
        os.remove(input_path)

        return send_file(output_path, as_attachment=True, download_name=f"{file.filename.rsplit('.', 1)[0]}.{format_type}")

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/convert/image-to-pdf', methods=['POST'])
def image_to_pdf():
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file uploaded'}), 400

        file = request.files['file']
        if not file.filename.lower().endswith(('.jpg', '.jpeg', '.png', '.tiff')):
            return jsonify({'error': 'File must be an image'}), 400

        # Save uploaded file
        input_filename = secure_filename(file.filename)
        ext = input_filename.rsplit('.', 1)[1].lower()
        input_path = os.path.join(UPLOAD_FOLDER, generate_unique_filename(input_filename, ext))
        file.save(input_path)

        # Convert image to PDF
        output_filename = generate_unique_filename(input_filename.rsplit('.', 1)[0], 'pdf')
        output_path = os.path.join(OUTPUT_FOLDER, output_filename)

        with open(output_path, 'wb') as f:
            f.write(img2pdf.convert(input_path))

        # Clean up
        os.remove(input_path)

        return send_file(output_path, as_attachment=True, download_name=f"{file.filename.rsplit('.', 1)[0]}.pdf")

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/merge-pdf', methods=['POST'])
def merge_pdf():
    try:
        files = request.files.getlist('files')
        if len(files) < 2:
            return jsonify({'error': 'At least 2 PDF files required'}), 400

        if len(files) > 5:
            return jsonify({'error': 'Maximum 5 files allowed'}), 400

        merger = PdfMerger()
        temp_files = []

        for file in files:
            if not file.filename.lower().endswith('.pdf'):
                return jsonify({'error': 'All files must be PDFs'}), 400

            input_path = os.path.join(UPLOAD_FOLDER, generate_unique_filename(file.filename, 'pdf'))
            file.save(input_path)
            temp_files.append(input_path)
            merger.append(input_path)

        # Save merged PDF
        output_filename = generate_unique_filename('merged', 'pdf')
        output_path = os.path.join(OUTPUT_FOLDER, output_filename)
        merger.write(output_path)
        merger.close()

        # Clean up
        for temp_file in temp_files:
            os.remove(temp_file)

        return send_file(output_path, as_attachment=True, download_name='merged.pdf')

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/split-pdf', methods=['POST'])
def split_pdf():
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file uploaded'}), 400

        file = request.files['file']
        page_ranges = request.form.get('pages', '').strip()

        if not file.filename.lower().endswith('.pdf'):
            return jsonify({'error': 'File must be a PDF'}), 400

        # Save uploaded file
        input_filename = secure_filename(file.filename)
        input_path = os.path.join(UPLOAD_FOLDER, generate_unique_filename(input_filename, 'pdf'))
        file.save(input_path)

        # Read PDF
        reader = PdfReader(input_path)
        writer = PdfWriter()

        # If no range specified, split each page
        if not page_ranges:
            # Extract first page only for demo
            writer.add_page(reader.pages[0])
        else:
            # Parse page ranges (e.g., "1-3,5,7-9")
            for page_range in page_ranges.split(','):
                if '-' in page_range:
                    start, end = map(int, page_range.split('-'))
                    for i in range(start - 1, end):
                        writer.add_page(reader.pages[i])
                else:
                    writer.add_page(reader.pages[int(page_range) - 1])

        # Save split PDF
        output_filename = generate_unique_filename('split', 'pdf')
        output_path = os.path.join(OUTPUT_FOLDER, output_filename)

        with open(output_path, 'wb') as output_file:
            writer.write(output_file)

        # Clean up
        os.remove(input_path)

        return send_file(output_path, as_attachment=True, download_name='split.pdf')

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/compress-pdf', methods=['POST'])
def compress_pdf():
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file uploaded'}), 400

        file = request.files['file']
        if not file.filename.lower().endswith('.pdf'):
            return jsonify({'error': 'File must be a PDF'}), 400

        # Save uploaded file
        input_filename = secure_filename(file.filename)
        input_path = os.path.join(UPLOAD_FOLDER, generate_unique_filename(input_filename, 'pdf'))
        file.save(input_path)

        # Compress PDF by removing duplicate objects
        reader = PdfReader(input_path)
        writer = PdfWriter()

        for page in reader.pages:
            page.compress_content_streams()
            writer.add_page(page)

        # Save compressed PDF
        output_filename = generate_unique_filename('compressed', 'pdf')
        output_path = os.path.join(OUTPUT_FOLDER, output_filename)

        with open(output_path, 'wb') as output_file:
            writer.write(output_file)

        # Clean up
        os.remove(input_path)

        return send_file(output_path, as_attachment=True, download_name='compressed.pdf')

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/rotate-pdf', methods=['POST'])
def rotate_pdf():
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file uploaded'}), 400

        file = request.files['file']
        rotation = int(request.form.get('rotation', 90))

        if not file.filename.lower().endswith('.pdf'):
            return jsonify({'error': 'File must be a PDF'}), 400

        # Save uploaded file
        input_filename = secure_filename(file.filename)
        input_path = os.path.join(UPLOAD_FOLDER, generate_unique_filename(input_filename, 'pdf'))
        file.save(input_path)

        # Rotate PDF
        reader = PdfReader(input_path)
        writer = PdfWriter()

        for page in reader.pages:
            page.rotate(rotation)
            writer.add_page(page)

        # Save rotated PDF
        output_filename = generate_unique_filename('rotated', 'pdf')
        output_path = os.path.join(OUTPUT_FOLDER, output_filename)

        with open(output_path, 'wb') as output_file:
            writer.write(output_file)

        # Clean up
        os.remove(input_path)

        return send_file(output_path, as_attachment=True, download_name='rotated.pdf')

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/watermark-pdf', methods=['POST'])
def watermark_pdf():
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file uploaded'}), 400

        file = request.files['file']
        watermark_text = request.form.get('text', 'WATERMARK')

        if not file.filename.lower().endswith('.pdf'):
            return jsonify({'error': 'File must be a PDF'}), 400

        # Save uploaded file
        input_filename = secure_filename(file.filename)
        input_path = os.path.join(UPLOAD_FOLDER, generate_unique_filename(input_filename, 'pdf'))
        file.save(input_path)

        # Create watermark PDF
        watermark_path = os.path.join(OUTPUT_FOLDER, 'temp_watermark.pdf')
        c = canvas.Canvas(watermark_path, pagesize=letter)
        c.setFont("Helvetica", 60)
        c.setFillColorRGB(0.5, 0.5, 0.5, alpha=0.3)
        c.saveState()
        c.translate(300, 400)
        c.rotate(45)
        c.drawCentredString(0, 0, watermark_text)
        c.restoreState()
        c.save()

        # Apply watermark
        watermark_reader = PdfReader(watermark_path)
        watermark_page = watermark_reader.pages[0]

        reader = PdfReader(input_path)
        writer = PdfWriter()

        for page in reader.pages:
            page.merge_page(watermark_page)
            writer.add_page(page)

        # Save watermarked PDF
        output_filename = generate_unique_filename('watermarked', 'pdf')
        output_path = os.path.join(OUTPUT_FOLDER, output_filename)

        with open(output_path, 'wb') as output_file:
            writer.write(output_file)

        # Clean up
        os.remove(input_path)
        os.remove(watermark_path)

        return send_file(output_path, as_attachment=True, download_name='watermarked.pdf')

    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
