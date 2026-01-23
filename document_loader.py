"""
Document Loader Module

This module handles loading documents from various file formats (PDF, DOCX, TXT)
and converting them into a standardized Document format for further processing.

Supported formats:
- PDF (.pdf)
- Microsoft Word (.docx)
- Plain Text (.txt)
- Markdown (.md)
"""
from dataclasses import dataclass, field
from decimal import ExtendedContext
from pathlib import Path
from sys import meta_path
from threading import ExceptHookArgs
from typing import Optional
import logging

#Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class Document:
    """
    Standardized document representation.
    
    Attributes:
            content: The extracted text content of the document
            metadata: Dictionary containing document metadata
                - source: Original file path
                - file_type: File extension (pdf, docx, txt, md)
                - page_count: Number of pages (for PDF/DOCX)
                - title: Document title if available
                - author: Document author if available
            pages: List of page contents (for page-aware documents)
    
    """
    content:str
    metadata:dict = field(default_factory=dict)
    pages:list[str]=field(default_factory=list)
    
    def __post_init__(self):
        """Ensure metadata has required fields"""
        if 'source' not in self.metadata:
            self.metadata['source']='unknown'
        if 'file_type' not in self.metadata:
            self.metadata['file_type']='unknown'

class DocumentLoaderError(Exception):
    """Base exception for document loading errors."""
    pass


class UnsupportedFormatError(DocumentLoaderError):
    """Raised when attempting to load an unsupported file format."""
    pass


class FileNotFoundError(DocumentLoaderError):
    """Raised when the specified file does not exist."""
    pass


class CorruptedFileError(DocumentLoaderError):
    """Raised when a file cannot be parsed due to corruption."""
    pass

class DocumentLoader:
    """
    Loads documents from various file formats.
        
        Supported formats: PDF, DOCX, TXT, MD
        
        Usage:
            loader = DocumentLoader()
            doc = loader.load("path/to/file.pdf")
            docs = loader.load_directory("path/to/documents")
    """
    SUPPORTED_EXTENSIONS = {'.pdf', '.docx', '.txt', '.md'}
    def __init__(self):
        """Initialize the doucument loader."""
        self._pdf_loader = None
        self._docx_loader = None
        
        def load(self,file_path:str | Path)->Document:
            """
            Load a single document from file.
                    
                    Args:
                        file_path: Path to the document file
                        
                    Returns:
                        Document object with extracted content and metadata
                        
                    Raises:
                        FileNotFoundError: If file does not exist
                        UnsupportedFormatError: If file format is not supported
                        CorruptedFileError: If file cannot be parsed
            """
            path = Path(file_path)
            
            #Check if file exists
            if not path.exists():
                raise FileNotFoundError(f"File not found: {path}")
            
            #Check if format is supported
            extension = path.suffix.lower()
            if extension not in self.SUPPORTED_EXTENSIONS:
                raise UnsupportedFormatError(
                    f"Unsupported file format: {extension}"
                    f"Supported formats: {', '.join(self.SUPPORTED_EXTENSIONS)}"
                )
            
            #Load based on file type
            logger.info(f"Loading document: {path}")
            try:
                if extension == '.pdf':
                    return self._load_pdf(path)
                elif extension == '.docx':
                    return self._load_docx(path)
                elif extension in {'.txt', '.md'}:
                    return self._load_text(path)
            except DocumentLoaderError:
                raise
            except Exception as e:
                raise CorruptedFileError(f"Failed to parse {path}: {str(e)}")
    
        def load_directory(
            self,
            directory_path: str | Path,
            recursive: bool = True
        ) -> list[Document]:
            """
            Load all supported documents from a directory.
                    
                    Args:
                        directory_path: Path to the directory
                        recursive: If True, search subdirectories as well
                        
                    Returns:
                        List of Document objects
                        
                    Raises:
                        FileNotFoundError: If directory does not exist
            """
            path = Path(directory_path)
            
            if not path.exists():
                raise FileNotFoundError(f"Directory not found: {path}")
            if not path.is_dir():
                raise FileNotFoundError(f"Not a directory: {path}")
            
            documents = []
            pattern = "**/*" if recursive else "*"
            
            for file_path in path.glob(pattern):
                if file_path.is_file() and file_path.suffix.lower() in self.SUPPORTED_EXTENSIONS:
                    try:
                        doc = self.load(file_path)
                        documents.append(doc)
                    except DocumentLoaderError as e:
                        logger.warning(f"Skipping {file_path}: {str(e)}")
                        continue
            logger.info(f"Loaded {len(documents)} documents from {path}")
            return documents
            
        def _load_pdf(self, path:Path)->Document:
            """
            Load a PDF document.                
                Uses pdfplumber for better text extraction with layout preservation.
                Falls back to pypdf if pdfplumber fails.
            """
            try:
                import pdfplumber
            except ImportError:
                raise DocumentLoaderError(
                    "pdfplumber is required for PDF loading"
                    "Install with pip install pdfplumber"
                )
            pages = []
            metadata= {
                'source':str(path),
                'file_type':'pdf'
            }
            try:
                with pdfplumber.open(path) as pdf:
                    metadata['page_count'] = str(len(pdf.pages))
                    #Extract PDF metadata if available
                    if pdf.metadata:
                        if pdf.metadata.get('Title'):
                            metadata['title'] = pdf.metadata['Title']
                        if pdf.metadata.get('Author'):
                            metadata['author'] = pdf.metadata['Author']
                    #Extract text from each page
                    for i, page in enumerate(pdf.pages):
                        try:
                            text = page.extract_text() or ""
                            pages.append(text)
                        except Exception as e:
                            logger.warning(f"Failed to extract page {i+1}: {str(e)}")
                            pages.append("")
            except Exception as e:
                raise CorruptedFileError(f"Failed to read PDF {path}: {str(e)}")
            
            content = "\n\n".join(pages)
            
            if not content.strip():
                logger.warning(f"No text extracted from {path}. File may be scanned/image based.")
            return Document(content = content, metadata = metadata, pages = pages)
        
        def  
        
            
                    