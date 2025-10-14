import io
import re
import json
from typing import Dict, List, Optional, Union
from datetime import datetime
from langchain_ollama import ChatOllama
from langchain_core.messages import SystemMessage, HumanMessage
from pydantic import BaseModel, Field, field_validator
from PyPDF2 import PdfReader

try:
    from pdf2image import convert_from_bytes
    import pytesseract
    HAS_OCR = True
except ImportError:
    HAS_OCR = False



class Project(BaseModel):
    name: str = Field(description="The name of the project.")
    description: str = Field(description="A brief description of the project.")

class ResumeDetails(BaseModel):
    candidate_name: str = Field(description="The full name of the candidate.")
    email: Optional[str] = Field(description="The email address of the candidate.")
    phone: Optional[str] = Field(description="The phone number of the candidate.")
    skills: List[str] = Field(description="A list of technical and soft skills.")
    work_history: List[dict] = Field(description="A list of jobs with start and end dates (e.g., {'start': 'Aug 2022', 'end': 'Present'}).")
    education: str = Field(description="The highest education qualification.")
    projects: List[Project] = Field(description="A list of projects with names and descriptions.")

class ResumeAgent:
    """Agent to extract structured information from resumes"""

    def __init__(self, model: str = "gemma2:2b"):
        
        self.llm_structured = ChatOllama(model=model, format="json").with_structured_output(ResumeDetails)
        self.llm_general = ChatOllama(model=model)

    def extract_resume_data(self, resume_input: Union[str, bytes]) -> Dict:
        """Extracts structured data from resume text or PDF bytes."""
        try:
            resume_text = self._extract_text_from_pdf(resume_input)
            if not resume_text or len(resume_text.strip()) < 50:
                return self._empty_resume_data("Empty or invalid resume text")

            
            structured_data = self._extract_with_llm(resume_text)
            
            
            data_dict = structured_data.model_dump()
            
           
            final_data = self._enrich_and_validate_data(data_dict, resume_text)
            
            return final_data

        except Exception as e:
            print(f"[ResumeAgent] Extraction failed: {e}")
            return self._empty_resume_data(str(e))

    def _extract_text_from_pdf(self, pdf_bytes: bytes) -> str:
        """Extracts text from PDF bytes, with OCR fallback."""
        text = ""
        try:
            reader = PdfReader(io.BytesIO(pdf_bytes))
            text = " ".join(page.extract_text() or "" for page in reader.pages)
        except Exception as e:
            print(f"[ResumeAgent] PyPDF2 read failed: {e}")

        if len(text.strip()) < 100 and HAS_OCR:
            print("[ResumeAgent] Low text quality. Attempting OCR fallback...")
            try:
                images = convert_from_bytes(pdf_bytes)
                ocr_text = " ".join(pytesseract.image_to_string(img) for img in images)
                text = ocr_text
                print("[ResumeAgent] OCR extraction successful.")
            except Exception as ocr_error:
                print(f"[ResumeAgent] OCR extraction failed: {ocr_error}")

        if not text.strip():
            raise ValueError("Unable to extract any text from the PDF.")
        return text

    def _extract_with_llm(self, resume_text: str) -> ResumeDetails:
        """Uses the LLM with structured output to parse the resume."""
        print("[ResumeAgent] Extracting structured data with LLM...")
        prompt = f"""
        Analyze the following resume content and extract the key information.
        Pay close attention to dates in the work history.
        
        Resume Content:
        ---
        {resume_text[:4000]}
        ---
        """
        return self.llm_structured.invoke(prompt)

    def _enrich_and_validate_data(self, data: Dict, resume_text: str) -> Dict:
        """Validates, cleans, and enriches the extracted data."""
        print("[ResumeAgent] Validating and enriching data...")
        
        
        experience_years = self._calculate_experience(data.get("work_history", []))
        
        
        summary = self._get_llm_summary(resume_text)

        validated = {
            "candidate_name": data.get("candidate_name", "Unknown Candidate"),
            "email": data.get("email"), 
            "phone": data.get("phone"),
            "skills": sorted(list({s.lower().strip() for s in data.get("skills", [])})),
            "experience_years": round(experience_years, 1),
            "education": data.get("education", "Not specified"),
            "projects": data.get("projects", []),
            "raw_text": resume_text, 
            
            "summary": summary
        }
        return validated

    def _get_llm_summary(self, resume_text: str) -> str:
        """Generates a brief, qualitative summary of the candidate."""
        prompt = f"""
        Based on the following resume, provide a 2-3 sentence professional summary.
        Mention their primary skills and apparent experience level (e.g., junior, senior).
        
        Resume:
        ---
        {resume_text[:2000]}
        ---
        """
        try:
            response = self.llm_general.invoke(prompt)
            return response.content.strip()
        except Exception:
            return "Could not generate summary."

    def _calculate_experience(self, work_history: List[Dict]) -> float:
        """Calculates total years of experience from work history."""
        total_months = 0
        today = datetime(2025, 10, 13)

        for job in work_history:
            try:
                start_str = job.get("start")
                end_str = job.get("end")

                if not start_str or not end_str:
                    continue

                start_date = self._parse_date(start_str)
                end_date = self._parse_date(end_str, default_to_today=True, today=today)

                if start_date and end_date:
                    duration = (end_date.year - start_date.year) * 12 + (end_date.month - start_date.month)
                    total_months += max(0, duration)
            except Exception:
                continue 

        return total_months / 12.0

    def _parse_date(self, date_str: str, default_to_today: bool = False, today: datetime = datetime.now()) -> Optional[datetime]:
        """Parses various date formats like 'Aug 2022', 'Present', '2021'."""
        if "present" in date_str.lower() or "current" in date_str.lower():
            return today if default_to_today else None
        
       
        match = re.search(r"([a-zA-Z]{3,})\s*(\d{4})", date_str)
        if match:
            try:
                return datetime.strptime(f"{match.group(1)} {match.group(2)}", "%b %Y")
            except ValueError:
                try:
                    return datetime.strptime(f"{match.group(1)} {match.group(2)}", "%B %Y")
                except ValueError:
                    return None
        
       
        match = re.search(r"(\d{4})", date_str)
        if match:
            return datetime(int(match.group(1)), 1, 1) 
        
        return None
    
    def _empty_resume_data(self, error_message: str = "No data") -> Dict:
        """Returns a consistent empty structure for fallback cases."""
        return {
            "candidate_name": "Unknown", "email": None, "phone": None,
            "skills": [], "experience_years": 0.0, "education": "Not specified",
            "projects": [], "summary": error_message, "error": error_message
        }