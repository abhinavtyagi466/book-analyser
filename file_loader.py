"""
file_loader.py
Handles loading and text extraction from PDF and TXT files.
Uses PyPDF2 and pdfplumber for robust PDF processing.
"""

import io
import PyPDF2
import pdfplumber

def load_txt_file(file):
    """
    Reads text from a TXT file.
    
    Args:
        file: The uploaded file object.
        
    Returns:
        str: The content of the file or an error message.
    """
    try:
        text = file.read().decode('utf-8')
        return text
    except Exception as e:
        return f"Error reading TXT file: {str(e)}"

def load_pdf_file_pypdf2(file):
    """
    Extracts text from a PDF file using PyPDF2.
    
    Args:
        file: The uploaded file object.
        
    Returns:
        str: The extracted text or an error message.
    """
    try:
        pdf_reader = PyPDF2.PdfReader(file)
        
        text = ""
        for page_num in range(len(pdf_reader.pages)):
            page = pdf_reader.pages[page_num]
            text += page.extract_text()
        
        return text
    except Exception as e:
        return f"Error reading PDF file with PyPDF2: {str(e)}"

def load_pdf_file_pdfplumber(file):
    """
    Extracts text from a PDF file using pdfplumber.
    This is often more reliable for complex layouts.
    
    Args:
        file: The uploaded file object.
        
    Returns:
        str: The extracted text or an error message.
    """
    try:
        text = ""
        with pdfplumber.open(file) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
        
        return text
    except Exception as e:
        return f"Error reading PDF file with pdfplumber: {str(e)}"

def load_file(file):
    """
    Main function to load a file based on its extension.
    Tries multiple methods for PDF extraction to ensure success.
    
    Args:
        file: The uploaded file object.
        
    Returns:
        str: The extracted text content.
    """
    if file is None:
        return ""
    
    file_name = file.name.lower()
    
    if file_name.endswith('.txt'):
        return load_txt_file(file)
    elif file_name.endswith('.pdf'):
        # Try pdfplumber first as it's generally better
        text = load_pdf_file_pdfplumber(file)
        # Fallback to PyPDF2 if pdfplumber fails or returns empty text
        if text.startswith("Error") or not text.strip():
            text = load_pdf_file_pypdf2(file)
        return text
    else:
        return "Unsupported file format. Please upload a PDF or TXT file."
