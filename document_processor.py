"""Enhanced Document Processing Module"""

import streamlit as st
import logging
from typing import Optional, Dict, Any
from io import BytesIO

class DocumentProcessor:
    """Advanced document processing with multiple format support"""
    
    def __init__(self):
        self.supported_formats = {
            'text/plain': self._process_text,
            'application/pdf': self._process_pdf,
            'application/vnd.openxmlformats-officedocument.wordprocessingml.document': self._process_docx,
            'application/vnd.openxmlformats-officedocument.presentationml.presentation': self._process_pptx
        }
    
    def process_file(self, uploaded_file) -> tuple[str, Dict[str, Any]]:
        """Process uploaded file and return content + metadata"""
        try:
            file_type = uploaded_file.type
            file_size = len(uploaded_file.getvalue())
            
            # Size check (max 50MB)
            if file_size > 50 * 1024 * 1024:
                raise ValueError("File quá lớn (max 50MB)")
            
            # Process based on file type
            if file_type in self.supported_formats:
                content = self.supported_formats[file_type](uploaded_file)
                
                metadata = {
                    'file_name': uploaded_file.name,
                    'file_type': file_type,
                    'file_size': file_size,
                    'content_length': len(content) if content else 0
                }
                
                return content, metadata
            else:
                raise ValueError(f"Định dạng file không được hỗ trợ: {file_type}")
                
        except Exception as e:
            logging.error(f"Document processing error: {e}")
            raise
    
    def _process_text(self, uploaded_file) -> str:
        """Process text file"""
        try:
            content = str(uploaded_file.read(), "utf-8")
            return content
        except UnicodeDecodeError:
            # Try different encodings
            uploaded_file.seek(0)
            for encoding in ['latin-1', 'cp1252', 'iso-8859-1']:
                try:
                    content = str(uploaded_file.read(), encoding)
                    return content
                except:
                    uploaded_file.seek(0)
                    continue
            raise ValueError("Không thể đọc file text")
    
    def _process_pdf(self, uploaded_file) -> str:
        """Process PDF file with multiple libraries"""
        content = ""
        
        # Try PyPDF2 first
        try:
            import PyPDF2
            reader = PyPDF2.PdfReader(BytesIO(uploaded_file.read()))
            for page in reader.pages:
                content += page.extract_text() + "\n\n"
            if content.strip():
                return content
        except ImportError:
            st.warning("⚠️ PyPDF2 chưa được cài đặt")
        except Exception as e:
            logging.warning(f"PyPDF2 failed: {e}")
        
        # Try pdfplumber as fallback
        try:
            import pdfplumber
            uploaded_file.seek(0)
            with pdfplumber.open(BytesIO(uploaded_file.read())) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        content += page_text + "\n\n"
            if content.strip():
                return content
        except ImportError:
            st.warning("⚠️ pdfplumber chưa được cài đặt")
        except Exception as e:
            logging.warning(f"pdfplumber failed: {e}")
        
        if not content.strip():
            raise ValueError("Không thể trích xuất text từ PDF")
        
        return content
    
    def _process_docx(self, uploaded_file) -> str:
        """Process DOCX file"""
        try:
            import docx
            doc = docx.Document(BytesIO(uploaded_file.read()))
            content = "\n".join([para.text for para in doc.paragraphs if para.text.strip()])
            return content
        except ImportError:
            raise ValueError("❌ python-docx chưa được cài đặt. Vui lòng nhập text trực tiếp.")
        except Exception as e:
            raise ValueError(f"Lỗi đọc file DOCX: {e}")
    
    def _process_pptx(self, uploaded_file) -> str:
        """Process PPTX file"""
        try:
            import pptx
            presentation = pptx.Presentation(BytesIO(uploaded_file.read()))
            content = []
            
            for slide_num, slide in enumerate(presentation.slides, 1):
                slide_content = [f"--- Slide {slide_num} ---"]
                for shape in slide.shapes:
                    if hasattr(shape, "text") and shape.text.strip():
                        slide_content.append(shape.text.strip())
                content.append("\n".join(slide_content))
            
            return "\n\n".join(content)
        except ImportError:
            raise ValueError("❌ python-pptx chưa được cài đặt. Vui lòng nhập text trực tiếp.")
        except Exception as e:
            raise ValueError(f"Lỗi đọc file PPTX: {e}")

# Global instance
@st.cache_resource
def get_document_processor():
    return DocumentProcessor()
