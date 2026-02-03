"""
PDF text extraction with OCR support for scanned documents.
"""
import PyPDF2
import pdfplumber
from typing import Optional
import os

# Try to import OCR libraries
try:
    from pdf2image import convert_from_path
    import pytesseract
    from PIL import Image
    OCR_AVAILABLE = True
except ImportError:
    OCR_AVAILABLE = False


class PDFExtractor:
    """Extracts text from PDF files with fallback strategies including OCR."""
    
    @staticmethod
    def extract_text(pdf_path: str) -> str:
        """
        Extract text from PDF file.
        Tries multiple methods in order:
        1. PyPDF2 (fast, text-based PDFs)
        2. pdfplumber (robust, text-based PDFs)
        3. OCR (slow, for scanned/image PDFs)
        
        Args:
            pdf_path: Path to PDF file
            
        Returns:
            Extracted text as string
            
        Raises:
            Exception: If extraction fails with all methods
        """
        # Try PyPDF2 first (faster)
        try:
            text = PDFExtractor._extract_with_pypdf2(pdf_path)
            if text.strip() and len(text.strip()) > 100:  # At least 100 chars
                print(f"✅ Extracted with PyPDF2: {len(text)} chars")
                return text
        except Exception as e:
            print(f"PyPDF2 extraction failed: {e}")
        
        # Fallback to pdfplumber (more robust)
        try:
            text = PDFExtractor._extract_with_pdfplumber(pdf_path)
            if text.strip() and len(text.strip()) > 100:
                print(f"✅ Extracted with pdfplumber: {len(text)} chars")
                return text
        except Exception as e:
            print(f"pdfplumber extraction failed: {e}")
        
        # Last resort: OCR for scanned PDFs
        if OCR_AVAILABLE:
            try:
                print("⏳ Attempting OCR extraction (this may take a while)...")
                text = PDFExtractor._extract_with_ocr(pdf_path)
                if text.strip() and len(text.strip()) > 100:
                    print(f"✅ Extracted with OCR: {len(text)} chars")
                    return text
            except Exception as e:
                print(f"OCR extraction failed: {e}")
                raise Exception(
                    "PDF appears to be scanned/image-based and OCR failed. "
                    "Try converting to text using Google Docs or another OCR tool."
                )
        else:
            raise Exception(
                "PDF appears to be scanned/image-based but OCR libraries not installed. "
                "Install with: pip install pytesseract pdf2image pillow\n"
                "Also install tesseract-ocr system package.\n"
                "Or convert PDF to text using Google Docs OCR."
            )
        
        raise Exception("PDF appears to be empty or all extraction methods failed")
    
    @staticmethod
    def _extract_with_pypdf2(pdf_path: str) -> str:
        """Extract text using PyPDF2."""
        text_parts = []
        with open(pdf_path, 'rb') as file:
            reader = PyPDF2.PdfReader(file)
            for page in reader.pages:
                text_parts.append(page.extract_text())
        return '\n\n'.join(text_parts)
    
    @staticmethod
    def _extract_with_pdfplumber(pdf_path: str) -> str:
        """Extract text using pdfplumber."""
        text_parts = []
        with pdfplumber.open(pdf_path) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text_parts.append(page_text)
        return '\n\n'.join(text_parts)
    
    @staticmethod
    def _extract_with_ocr(pdf_path: str, max_pages: int = 50) -> str:
        """
        Extract text using OCR (for scanned PDFs).
        
        Args:
            pdf_path: Path to PDF file
            max_pages: Maximum pages to OCR (to avoid long processing)
            
        Returns:
            Extracted text
        """
        if not OCR_AVAILABLE:
            raise Exception("OCR libraries not installed")
        
        # Convert PDF to images
        print(f"Converting PDF to images...")
        images = convert_from_path(pdf_path, dpi=300)
        
        # Limit pages to avoid very long processing
        if len(images) > max_pages:
            print(f"⚠️ PDF has {len(images)} pages, processing first {max_pages} only")
            images = images[:max_pages]
        
        # OCR each page
        text_parts = []
        for i, image in enumerate(images, 1):
            print(f"OCR processing page {i}/{len(images)}...")
            
            # Support multiple languages (add more as needed)
            # For Serbian: use 'srp' (Serbian), 'hrv' (Croatian)
            try:
                text = pytesseract.image_to_string(image, lang='srp+eng')
            except:
                # Fallback to English only if Serbian not installed
                text = pytesseract.image_to_string(image, lang='eng')
            
            if text.strip():
                text_parts.append(text)
        
        return '\n\n'.join(text_parts)
