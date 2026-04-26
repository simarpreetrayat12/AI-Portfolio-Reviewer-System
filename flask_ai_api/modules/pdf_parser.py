"""PDF Parser Module - Extract text from PDF content"""

import re
from PyPDF2 import PdfReader
from io import BytesIO

class PDFParser:
    @staticmethod
    def extract_text(file_content):
        """
        Extract text from PDF content
        
        Args:
            file_content: PDF file bytes
            
        Returns:
            tuple: (text, page_count, word_count)
        """
        try:
            if isinstance(file_content, str):
                # If it's a string path
                pdf_reader = PdfReader(file_content)
            else:
                # If it's bytes
                pdf_file = BytesIO(file_content)
                pdf_reader = PdfReader(pdf_file)
            
            text = ''
            for page in pdf_reader.pages:
                text += page.extract_text() + '\n'
            
            page_count = len(pdf_reader.pages)
            word_count = len(text.split())
            
            return text, page_count, word_count
            
        except Exception as e:
            raise Exception(f"Error parsing PDF: {str(e)}")
    
    @staticmethod
    def clean_text(text):
        """
        Clean extracted text by removing extra whitespace and special characters
        
        Args:
            text: Raw extracted text
            
        Returns:
            str: Cleaned text
        """
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        # Remove special characters but keep alphanumeric and common symbols
        text = re.sub(r'[^\w\s\-\.\,\@\:#\+\(\)\/]', '', text)
        return text.strip()
