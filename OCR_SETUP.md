# OCR Support for Scanned PDFs

## What Changed

Added **OCR (Optical Character Recognition)** support for scanned/image-based PDFs.

### New Capabilities

✅ **Automatic Detection**: System tries text extraction first, falls back to OCR if needed
✅ **Multi-Language**: Supports Serbian (Cyrillic & Latin), Croatian, English
✅ **Progress Feedback**: Shows OCR progress in backend logs
✅ **Page Limit**: Processes up to 50 pages to avoid excessive processing time

### How It Works

The PDF extractor now tries **3 methods** in order:

1. **PyPDF2** (fast) - for normal text PDFs
2. **pdfplumber** (robust) - for complex text PDFs  
3. **OCR** (slow) - for scanned/image PDFs

### Installation Required

**System Packages** (run once):
```bash
sudo apt-get install tesseract-ocr tesseract-ocr-srp tesseract-ocr-hrv poppler-utils
```

**Python Packages**:
```bash
cd backend
source venv/bin/activate
pip install pytesseract pdf2image Pillow
```

### Usage

Just upload your scanned PDF as before - OCR happens automatically if text extraction fails.

**Backend will show**:
```
PyPDF2 extraction failed: ...
pdfplumber extraction failed: ...
⏳ Attempting OCR extraction (this may take a while)...
Converting PDF to images...
OCR processing page 1/10...
OCR processing page 2/10...
...
✅ Extracted with OCR: 15234 chars
```

### Performance

- **Text PDF**: < 1 second
- **Scanned PDF** (10 pages): ~20-30 seconds
- **Scanned PDF** (50 pages): ~2-3 minutes

### Limitations

- Max 50 pages per PDF (configurable)
- Requires system package `tesseract-ocr`
- Quality depends on scan quality
- Slower than text extraction

### Troubleshooting

**Error: "OCR libraries not installed"**
```bash
cd backend && source venv/bin/activate
pip install pytesseract pdf2image Pillow
```

**Error: "tesseract is not installed"**
```bash
sudo apt-get install tesseract-ocr tesseract-ocr-srp
```

**Error: "Unable to get page count"**
```bash
sudo apt-get install poppler-utils
```

### Alternative: Quick Workaround

If you don't want to install OCR:

1. Upload PDF to Google Drive
2. Right-click → Open with Google Docs
3. File → Download → Plain Text (.txt)
4. Upload .txt file instead

This is often faster for one-time conversions!
