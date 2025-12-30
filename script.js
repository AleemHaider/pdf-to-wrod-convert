const API_BASE = 'http://localhost:5000/api';
let currentTool = '';
let uploadedFiles = [];

// Tool configurations
const toolConfigs = {
    'pdf-to-word': {
        title: 'PDF to Word Converter',
        accept: '.pdf',
        endpoint: '/convert/pdf-to-word',
        multiple: false,
        showOptions: false,
        showQualityOptions: true
    },
    'word-to-pdf': {
        title: 'Word to PDF Converter',
        accept: '.docx,.doc',
        endpoint: '/convert/word-to-pdf',
        multiple: false,
        showOptions: false
    },
    'pdf-to-image': {
        title: 'PDF to Image Converter',
        accept: '.pdf',
        endpoint: '/convert/pdf-to-image',
        multiple: false,
        showOptions: true
    },
    'image-to-pdf': {
        title: 'Image to PDF Converter',
        accept: '.jpg,.jpeg,.png,.tiff',
        endpoint: '/convert/image-to-pdf',
        multiple: false,
        showOptions: false
    },
    'merge-pdf': {
        title: 'Merge PDF Files',
        accept: '.pdf',
        endpoint: '/merge-pdf',
        multiple: true,
        showOptions: false
    },
    'split-pdf': {
        title: 'Split PDF',
        accept: '.pdf',
        endpoint: '/split-pdf',
        multiple: false,
        showOptions: false,
        showSplitOptions: true
    },
    'compress-pdf': {
        title: 'Compress PDF',
        accept: '.pdf',
        endpoint: '/compress-pdf',
        multiple: false,
        showOptions: false
    },
    'rotate-pdf': {
        title: 'Rotate PDF',
        accept: '.pdf',
        endpoint: '/rotate-pdf',
        multiple: false,
        showOptions: false,
        showRotateOptions: true
    },
    'watermark-pdf': {
        title: 'Add Watermark to PDF',
        accept: '.pdf',
        endpoint: '/watermark-pdf',
        multiple: false,
        showOptions: false,
        showWatermarkOptions: true
    }
};

// Open tool modal
function openTool(toolName) {
    currentTool = toolName;
    const config = toolConfigs[toolName];

    document.getElementById('modalTitle').textContent = config.title;
    document.getElementById('fileInput').accept = config.accept;
    document.getElementById('multipleFileInput').accept = config.accept;

    // Show/hide multiple upload area
    if (config.multiple) {
        document.getElementById('uploadArea').style.display = 'none';
        document.getElementById('multipleUploadArea').style.display = 'block';
    } else {
        document.getElementById('uploadArea').style.display = 'block';
        document.getElementById('multipleUploadArea').style.display = 'none';
    }

    // Show/hide format options
    document.getElementById('optionsArea').style.display = config.showOptions ? 'block' : 'none';

    // Show/hide split options
    document.getElementById('splitOptions').style.display = config.showSplitOptions ? 'block' : 'none';

    // Show/hide rotate options
    document.getElementById('rotateOptions').style.display = config.showRotateOptions ? 'block' : 'none';

    // Show/hide watermark options
    document.getElementById('watermarkOptions').style.display = config.showWatermarkOptions ? 'block' : 'none';

    // Show/hide quality options
    document.getElementById('qualityOptions').style.display = config.showQualityOptions ? 'block' : 'none';

    document.getElementById('converterModal').classList.add('active');
}

// Close modal
function closeModal() {
    document.getElementById('converterModal').classList.remove('active');
    resetModal();
}

// Reset modal to initial state
function resetModal() {
    document.getElementById('uploadArea').style.display = 'block';
    document.getElementById('multipleUploadArea').style.display = 'none';
    document.getElementById('processingArea').style.display = 'none';
    document.getElementById('resultArea').style.display = 'none';
    document.getElementById('errorArea').style.display = 'none';
    document.getElementById('fileInput').value = '';
    document.getElementById('multipleFileInput').value = '';
    document.getElementById('fileList').innerHTML = '';
    uploadedFiles = [];
}

// File input change handler
document.getElementById('fileInput').addEventListener('change', function(e) {
    if (e.target.files.length > 0) {
        handleFileUpload(e.target.files[0]);
    }
});

// Multiple files input handler
document.getElementById('multipleFileInput').addEventListener('change', function(e) {
    if (e.target.files.length > 0) {
        handleMultipleFiles(Array.from(e.target.files));
    }
});

// Handle single file upload
async function handleFileUpload(file) {
    const config = toolConfigs[currentTool];

    // Validate file size
    if (file.size > 20 * 1024 * 1024) {
        showError('File size must be less than 20MB');
        return;
    }

    // Show processing
    document.getElementById('uploadArea').style.display = 'none';
    document.getElementById('processingArea').style.display = 'block';

    try {
        const formData = new FormData();
        formData.append('file', file);

        // Determine endpoint based on quality setting for PDF to Word
        let endpoint = config.endpoint;
        if (currentTool === 'pdf-to-word') {
            const quality = document.getElementById('qualitySelect').value;
            if (quality === 'high') {
                endpoint = '/convert/pdf-to-word-high-quality';
            }
        }

        // Add format for pdf-to-image
        if (currentTool === 'pdf-to-image') {
            const format = document.getElementById('formatSelect').value;
            formData.append('format', format);
        }

        // Add page ranges for split-pdf
        if (currentTool === 'split-pdf') {
            const pages = document.getElementById('pageRanges').value;
            if (pages) {
                formData.append('pages', pages);
            }
        }

        // Add rotation for rotate-pdf
        if (currentTool === 'rotate-pdf') {
            const rotation = document.getElementById('rotationSelect').value;
            formData.append('rotation', rotation);
        }

        // Add watermark text for watermark-pdf
        if (currentTool === 'watermark-pdf') {
            const text = document.getElementById('watermarkText').value;
            formData.append('text', text);
        }

        const response = await fetch(API_BASE + endpoint, {
            method: 'POST',
            body: formData
        });

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.error || 'Conversion failed');
        }

        // Get the file blob
        const blob = await response.blob();
        const downloadUrl = URL.createObjectURL(blob);

        // Show success
        document.getElementById('processingArea').style.display = 'none';
        document.getElementById('resultArea').style.display = 'block';

        // Setup download button
        const downloadBtn = document.getElementById('downloadBtn');
        downloadBtn.onclick = function() {
            const a = document.createElement('a');
            a.href = downloadUrl;
            a.download = getOutputFilename(file.name);
            a.click();
        };

    } catch (error) {
        showError(error.message);
    }
}

// Handle multiple files
function handleMultipleFiles(files) {
    if (files.length < 2) {
        showError('Please select at least 2 files');
        return;
    }

    if (files.length > 5) {
        showError('Maximum 5 files allowed');
        return;
    }

    uploadedFiles = files;
    displayFileList(files);
}

// Display file list
function displayFileList(files) {
    const fileList = document.getElementById('fileList');
    fileList.innerHTML = '';

    files.forEach((file, index) => {
        const fileItem = document.createElement('div');
        fileItem.className = 'file-item';
        fileItem.innerHTML = `
            <span>${file.name}</span>
            <button onclick="removeFile(${index})">Remove</button>
        `;
        fileList.appendChild(fileItem);
    });

    // Add merge button
    if (files.length >= 2) {
        const mergeBtn = document.createElement('button');
        mergeBtn.className = 'btn-primary';
        mergeBtn.textContent = 'Merge PDFs';
        mergeBtn.style.marginTop = '1rem';
        mergeBtn.onclick = mergePDFs;
        fileList.appendChild(mergeBtn);
    }
}

// Remove file from list
function removeFile(index) {
    uploadedFiles.splice(index, 1);
    if (uploadedFiles.length > 0) {
        displayFileList(uploadedFiles);
    } else {
        document.getElementById('fileList').innerHTML = '';
    }
}

// Merge PDFs
async function mergePDFs() {
    document.getElementById('multipleUploadArea').style.display = 'none';
    document.getElementById('processingArea').style.display = 'block';

    try {
        const formData = new FormData();
        uploadedFiles.forEach(file => {
            formData.append('files', file);
        });

        const response = await fetch(API_BASE + '/merge-pdf', {
            method: 'POST',
            body: formData
        });

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.error || 'Merge failed');
        }

        const blob = await response.blob();
        const downloadUrl = URL.createObjectURL(blob);

        document.getElementById('processingArea').style.display = 'none';
        document.getElementById('resultArea').style.display = 'block';

        const downloadBtn = document.getElementById('downloadBtn');
        downloadBtn.onclick = function() {
            const a = document.createElement('a');
            a.href = downloadUrl;
            a.download = 'merged.pdf';
            a.click();
        };

    } catch (error) {
        showError(error.message);
    }
}

// Show error
function showError(message) {
    document.getElementById('uploadArea').style.display = 'none';
    document.getElementById('multipleUploadArea').style.display = 'none';
    document.getElementById('processingArea').style.display = 'none';
    document.getElementById('errorArea').style.display = 'block';
    document.getElementById('errorMessage').textContent = message;
}

// Get output filename
function getOutputFilename(inputFilename) {
    const baseName = inputFilename.replace(/\.[^/.]+$/, '');

    const extensions = {
        'pdf-to-word': 'docx',
        'word-to-pdf': 'pdf',
        'pdf-to-image': document.getElementById('formatSelect').value,
        'image-to-pdf': 'pdf',
        'merge-pdf': 'merged.pdf',
        'split-pdf': 'split.pdf',
        'compress-pdf': 'compressed.pdf',
        'rotate-pdf': 'rotated.pdf',
        'watermark-pdf': 'watermarked.pdf'
    };

    const ext = extensions[currentTool];
    return ext.includes('.') ? ext : `${baseName}.${ext}`;
}

// Drag and drop
const uploadArea = document.getElementById('uploadArea');

uploadArea.addEventListener('dragover', function(e) {
    e.preventDefault();
    uploadArea.classList.add('drag-over');
});

uploadArea.addEventListener('dragleave', function() {
    uploadArea.classList.remove('drag-over');
});

uploadArea.addEventListener('drop', function(e) {
    e.preventDefault();
    uploadArea.classList.remove('drag-over');

    if (e.dataTransfer.files.length > 0) {
        handleFileUpload(e.dataTransfer.files[0]);
    }
});

// Click to upload
uploadArea.addEventListener('click', function() {
    document.getElementById('fileInput').click();
});

// Close modal on outside click
document.getElementById('converterModal').addEventListener('click', function(e) {
    if (e.target === this) {
        closeModal();
    }
});

// Smooth scroll
document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    anchor.addEventListener('click', function (e) {
        e.preventDefault();
        const target = document.querySelector(this.getAttribute('href'));
        if (target) {
            target.scrollIntoView({
                behavior: 'smooth',
                block: 'start'
            });
        }
    });
});

// Check server health on load
window.addEventListener('load', async function() {
    try {
        const response = await fetch(API_BASE + '/health');
        if (!response.ok) {
            console.warn('Server is not responding');
        }
    } catch (error) {
        console.warn('Could not connect to server:', error.message);
    }
});
