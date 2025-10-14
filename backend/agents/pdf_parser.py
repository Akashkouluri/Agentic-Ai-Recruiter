import io
import logging
import re
from typing import Optional, Dict, List
from PyPDF2 import PdfReader

try:
    from pdf2image import convert_from_bytes
    import pytesseract
    OCR_AVAILABLE = True
except ImportError:
    OCR_AVAILABLE = False

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)
logger = logging.getLogger(__name__)


class PDFProcessor:
    """Enhanced PDF Processor with structured resume extraction"""
    
    def __init__(self, ocr_enabled: bool = True, ocr_threshold: int = 100):
        """
        PDF Processor for text extraction with optional OCR support.
        
        Args:
            ocr_enabled: Enable OCR fallback for scanned PDFs
            ocr_threshold: Minimum text length before triggering OCR
        """
        self.ocr_enabled = ocr_enabled and OCR_AVAILABLE
        self.ocr_threshold = ocr_threshold

    def validate_pdf(self, pdf_content: bytes) -> bool:
        """Check if the bytes represent a valid PDF"""
        if not pdf_content.startswith(b'%PDF'):
            logger.error("Invalid PDF header")
            return False
        try:
            reader = PdfReader(io.BytesIO(pdf_content))
            if len(reader.pages) == 0:
                logger.error("PDF has no pages")
                return False
            logger.info(f"Valid PDF with {len(reader.pages)} pages")
            return True
        except Exception as e:
            logger.exception(f"PDF validation failed: {e}")
            return False

    def extract_text(self, pdf_content: bytes) -> str:
        """
        Extract text from PDF, using OCR if standard extraction fails.
        Returns the extracted text.
        """
        try:
            reader = PdfReader(io.BytesIO(pdf_content))
            text = self._extract_standard_text(reader)

            if len(text.strip()) < self.ocr_threshold and self.ocr_enabled:
                logger.info("Text length below threshold, performing OCR...")
                text = self._extract_text_with_ocr(pdf_content) or text

            if not text.strip():
                logger.warning("No text extracted from PDF")
                return "ERROR: PDF appears to be empty or unreadable"

            logger.info(f"Text extraction complete ({len(text)} characters)")
            return text.strip()

        except Exception as e:
            logger.exception(f"Critical error during PDF extraction: {e}")
            return ""

    def _extract_standard_text(self, reader: PdfReader) -> str:
        """Extract text from normal PDFs"""
        text = ""
        for i, page in enumerate(reader.pages, start=1):
            try:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
                    logger.debug(f"Page {i}: Extracted {len(page_text)} characters")
            except Exception as e:
                logger.warning(f"Page {i} extraction failed: {e}")
        return text

    def _extract_text_with_ocr(self, pdf_content: bytes) -> Optional[str]:
        """Use OCR on PDF pages if normal extraction fails"""
        if not OCR_AVAILABLE:
            logger.warning("OCR libraries not installed, skipping OCR")
            return None
        try:
            images = convert_from_bytes(pdf_content)
            text = ""
            for i, image in enumerate(images, start=1):
                page_text = pytesseract.image_to_string(image)
                if page_text:
                    text += page_text + "\n"
                    logger.debug(f"OCR Page {i}: Extracted {len(page_text)} characters")
            return text if text else None
        except Exception as e:
            logger.exception(f"OCR extraction failed: {e}")
            return None

    def extract_text_simple(self, pdf_content: bytes) -> str:
        """Simple extraction without OCR (useful for testing)"""
        try:
            reader = PdfReader(io.BytesIO(pdf_content))
            text = self._extract_standard_text(reader)
            if not text.strip():
                logger.warning("No text found, returning sample resume")
                return self._sample_resume()
            return text.strip()
        except Exception as e:
            logger.exception(f"Simple extraction failed: {e}")
            return self._sample_resume()

    def get_pdf_info(self, pdf_content: bytes) -> Dict[str, str]:
        """Return PDF metadata information"""
        try:
            reader = PdfReader(io.BytesIO(pdf_content))
            meta = reader.metadata or {}
            return {
                "num_pages": str(len(reader.pages)),
                "title": meta.get("/Title", "N/A"),
                "author": meta.get("/Author", "N/A"),
                "subject": meta.get("/Subject", "N/A"),
                "creator": meta.get("/Creator", "N/A")
            }
        except Exception as e:
            logger.exception(f"Failed to retrieve PDF info: {e}")
            return {}


class ResumeParser:
    """
    Enhanced parser to extract structured data from resume text.
    Focuses on extracting name, email, phone, and other key fields.
    """
    
    @staticmethod
    def extract_contact_info(resume_text: str) -> Dict[str, Optional[str]]:
        """
        Extract contact information from resume text.
        
        Returns:
            Dictionary with extracted contact fields
        """
        contact_info = {
            "candidate_name": None,
            "email": None,
            "phone": None,
            "location": None,
            "linkedin": None,
            "github": None
        }
        
        lines = resume_text.split('\n')
        
        
        for line in lines:
            cleaned = line.strip()
            if cleaned and len(cleaned.split()) >= 2 and not any(x in cleaned.lower() for x in ['email', 'phone', 'mobile']):
                contact_info["candidate_name"] = cleaned
                break
        
        # extract email
        email_match = re.search(r'[\w\.-]+@[\w\.-]+\.\w+', resume_text)
        if email_match:
            contact_info["email"] = email_match.group(0)
            logger.info(f"✓ Email extracted: {contact_info['email']}")
        
        # extract phone
        phone_patterns = [
            r'\+?\d{1,3}[\s\-]?\d{4,}[\s\-]?\d{4,}',
            r'\d{5}[\s\-]?\d{5}',
            r'\+\d{10,}',
            r'Mobile:\s*(\d{10})',
            r'Phone:\s*(\d{10})'
        ]
        for pattern in phone_patterns:
            phone_match = re.search(pattern, resume_text)
            if phone_match:
                contact_info["phone"] = phone_match.group(0).strip()
                logger.info(f"✓ Phone extracted: {contact_info['phone']}")
                break
        
        # 
        location_patterns = [
            r'(?:Location|Address|Based in):\s*([A-Za-z\s,]+?)(?:\n|$)',
            r'([A-Za-z\s]+),\s*([A-Z]{2}|[A-Za-z\s]+)(?:\n|Email)'
        ]
        for pattern in location_patterns:
            location_match = re.search(pattern, resume_text, re.IGNORECASE)
            if location_match:
                contact_info["location"] = location_match.group(1).strip() if location_match.lastindex and location_match.lastindex >= 1 else location_match.group(0).strip()
                logger.info(f"✓ Location extracted: {contact_info['location']}")
                break
        
        #LinkedIn
        linkedin_match = re.search(r'linkedin\.com/in/([a-zA-Z0-9\-]+)', resume_text, re.IGNORECASE)
        if linkedin_match:
            contact_info["linkedin"] = f"linkedin.com/in/{linkedin_match.group(1)}"
            logger.info(f"✓ LinkedIn extracted: {contact_info['linkedin']}")
        
        # GitHub
        github_match = re.search(r'github\.com/([a-zA-Z0-9\-_]+)', resume_text, re.IGNORECASE)
        if github_match:
            contact_info["github"] = f"github.com/{github_match.group(1)}"
            logger.info(f"✓ GitHub extracted: {contact_info['github']}")
        
        return contact_info
    
    @staticmethod
    def extract_skills(resume_text: str) -> List[str]:
        """Extract skills from resume text"""
        skills = []
        skill_keywords = [
            'python', 'java', 'javascript', 'c\\+\\+', 'c#', 'typescript', 'golang', 'rust',
            'html', 'css', 'react', 'vue', 'angular', 'nodejs', 'express', 'django', 'flask',
            'mysql', 'postgresql', 'mongodb', 'firebase', 'redis',
            'git', 'docker', 'kubernetes', 'aws', 'azure', 'gcp',
            'excel', 'power bi', 'tableau', 'sql',
            'machine learning', 'deep learning', 'nlp', 'data analysis'
        ]
        
        resume_lower = resume_text.lower()
        for skill in skill_keywords:
            if re.search(r'\b' + skill + r'\b', resume_lower):
                skills.append(skill.replace('\\+\\+', '++').title())
        
        return list(set(skills))
    
    @staticmethod
    def extract_experience_years(resume_text: str) -> Optional[int]:
        """Estimate years of experience from resume"""
        experience_patterns = [
            r'(\d+)\+?\s*years?\s+of\s+experience',
            r'experience:\s*(\d+)\+?\s*years?',
        ]
        
        for pattern in experience_patterns:
            match = re.search(pattern, resume_text, re.IGNORECASE)
            if match:
                return int(match.group(1))
        return None


_default_processor = PDFProcessor()

def extract_text_from_pdf(pdf_content: bytes) -> str:
    """Backward-compatible wrapper"""
    return _default_processor.extract_text(pdf_content)

def validate_pdf(pdf_content: bytes) -> bool:
    """Backward-compatible wrapper"""
    return _default_processor.validate_pdf(pdf_content)

def parse_resume(resume_text: str) -> Dict:
    """
    Parse resume text and extract structured data.
    
    Args:
        resume_text: Raw resume text
        
    Returns:
        Dictionary with extracted resume data
    """
    contact_info = ResumeParser.extract_contact_info(resume_text)
    skills = ResumeParser.extract_skills(resume_text)
    experience_years = ResumeParser.extract_experience_years(resume_text)
    
    return {
        **contact_info,
        "skills": skills,
        "experience_years": experience_years,
        "raw_text": resume_text
    }