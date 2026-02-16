import os
import PyPDF2
from docx import Document
from werkzeug.utils import secure_filename
import tempfile


class FileProcessor:
    """Service for processing uploaded files"""
    
    def __init__(self, config):
        self.max_file_size = config.get('MAX_FILE_SIZE', 10485760)
        self.allowed_extensions = config.get('ALLOWED_EXTENSIONS', {'pdf', 'docx'})
        self.upload_folder = config.get('UPLOAD_FOLDER', './uploads')
        
        # Create upload folder if it doesn't exist
        os.makedirs(self.upload_folder, exist_ok=True)
    
    def validate_file(self, file):
        """Validate uploaded file"""
        errors = []
        
        # Check if file exists
        if not file or not file.filename:
            errors.append("No file provided")
            return False, errors
        
        # Check filename
        filename = secure_filename(file.filename)
        if not filename:
            errors.append("Invalid filename")
            return False, errors
        
        # Check extension
        if '.' not in filename:
            errors.append("File has no extension")
            return False, errors
        
        extension = filename.rsplit('.', 1)[1].lower()
        if extension not in self.allowed_extensions:
            errors.append(f"File type not allowed. Allowed types: {', '.join(self.allowed_extensions)}")
            return False, errors
        
        # Check file size
        file.seek(0, os.SEEK_END)
        file_size = file.tell()
        file.seek(0)
        
        if file_size > self.max_file_size:
            max_mb = self.max_file_size / (1024 * 1024)
            errors.append(f"File too large. Maximum size: {max_mb}MB")
            return False, errors
        
        if file_size == 0:
            errors.append("File is empty")
            return False, errors
        
        return True, None
    
    def extract_text_from_pdf(self, file_path):
        """Extract text from PDF file"""
        try:
            text = ""
            
            with open(file_path, 'rb') as file:
                # Try to read PDF
                try:
                    pdf_reader = PyPDF2.PdfReader(file)
                    
                    # Check if PDF is encrypted
                    if pdf_reader.is_encrypted:
                        return None, "PDF is encrypted. Please provide an unencrypted file."
                    
                    # Extract text from all pages
                    for page_num in range(len(pdf_reader.pages)):
                        page = pdf_reader.pages[page_num]
                        page_text = page.extract_text()
                        
                        if page_text:
                            text += page_text + "\n"
                    
                    # Check if any text was extracted
                    if not text.strip():
                        return None, "PDF appears to be image-only. Please provide a text-based PDF."
                    
                    return text, None
                    
                except PyPDF2.errors.PdfReadError:
                    return None, "PDF file is corrupted or invalid"
                except Exception as e:
                    return None, f"Error reading PDF: {str(e)}"
                    
        except Exception as e:
            return None, f"Failed to process PDF: {str(e)}"
    
    def extract_text_from_docx(self, file_path):
        """Extract text from DOCX file"""
        try:
            doc = Document(file_path)
            text = ""
            
            # Extract text from paragraphs
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
            
            # Extract text from tables
            for table in doc.tables:
                for row in table.rows:
                    for cell in row.cells:
                        text += cell.text + "\n"
            
            if not text.strip():
                return None, "Document is empty"
            
            return text, None
            
        except Exception as e:
            return None, f"Failed to process DOCX: {str(e)}"
    
    def process_file(self, file):
        """Process uploaded file and extract text"""
        # Validate file
        valid, errors = self.validate_file(file)
        if not valid:
            return None, None, errors[0]
        
        # Get secure filename
        filename = secure_filename(file.filename)
        extension = filename.rsplit('.', 1)[1].lower()
        
        # Save file temporarily
        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=f'.{extension}')
        temp_path = temp_file.name
        
        try:
            file.save(temp_path)
            
            # Extract text based on file type
            if extension == 'pdf':
                text, error = self.extract_text_from_pdf(temp_path)
            elif extension == 'docx':
                text, error = self.extract_text_from_docx(temp_path)
            else:
                text, error = None, "Unsupported file type"
            
            if error:
                return None, None, error
            
            # Get file size
            file_size = os.path.getsize(temp_path)
            
            return text, file_size, None
            
        except Exception as e:
            return None, None, f"File processing failed: {str(e)}"
        
        finally:
            # Clean up temporary file
            try:
                if os.path.exists(temp_path):
                    os.unlink(temp_path)
            except Exception:
                pass
    
    @staticmethod
    def cleanup_file(file_path):
        """Delete file from filesystem"""
        try:
            if file_path and os.path.exists(file_path):
                os.unlink(file_path)
                return True
        except Exception:
            pass
        return False
