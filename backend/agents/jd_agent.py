from langchain_ollama import ChatOllama
from langchain_core.messages import SystemMessage, HumanMessage
from typing import Dict, List
import json
import re

class JDAgent:
    """Analyzes job descriptions and extracts structured requirements"""
    
    def __init__(self, model: str = "gemma2:2b"):
        self.llm = ChatOllama(model=model)
    
    def analyze_jd(self, jd_text: str) -> Dict:
        """Analyzes a job description and extracts key information."""
        if not jd_text or len(jd_text) < 50:
            return self._empty_jd_data("Job description too short or empty")
        
        
        system_prompt = """You are an expert HR analyst. Extract the following information from the job description:

1.  Job title
2.  Company name (the name of the company hiring)
3.  Recruiter name (if a specific person is mentioned, e.g., "Contact Priya")
4.  Required technical and soft skills (as a list)
5.  Years of experience required
6.  Work location (city, remote, hybrid, etc.)

Return ONLY valid JSON with this exact structure:
{
  "job_title": "string",
  "company_name": "string or null",
  "recruiter_name": "string or null",
  "required_skills": ["skill1", "skill2"],
  "experience_required": "X-Y years",
  "location": "string"
}

If information is not available, use null or an empty array.
"""

        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=f"Job Description:\n\n{jd_text[:4000]}")
        ]
        
        try:
            response = self.llm.invoke(messages)
            jd_data = self._parse_json_response(response.content)
            return self._validate_jd_data(jd_data)
        except Exception as e:
            print(f"Error in JD analysis: {e}")
            return self._empty_jd_data(f"Error: {str(e)}")
    
    def _parse_json_response(self, response: str) -> Dict:
        """Parses JSON from the LLM response, handling common formatting issues."""
        try:
        
            json_match = re.search(r'```(?:json)?\s*(\{.*?\})\s*```', response, re.DOTALL)
            if json_match:
                return json.loads(json_match.group(1))
            return json.loads(response)
        except json.JSONDecodeError:
            raise ValueError("No valid JSON found in LLM response")

    def _validate_jd_data(self, data: Dict) -> Dict:
        """Validates and cleans the extracted JD data."""
        #change field
        validated = {
            "job_title": data.get("job_title", "Position"),
            "company_name": data.get("company_name"),
            "recruiter_name": data.get("recruiter_name"),
            "required_skills": [s.lower().strip() for s in data.get("required_skills", [])],
            "experience_required": data.get("experience_required", "Not specified"),
            "location": data.get("location", "Not specified"),
        }
        return validated
    
    def _empty_jd_data(self, error_message: str = "No data") -> Dict:
        """Returns a consistent empty structure for fallback cases."""
        
        return {
            "job_title": "Position",
            "company_name": None,
            "recruiter_name": None,
            "required_skills": [],
            "experience_required": "Not specified",
            "location": "Not specified",
            "error": error_message
        }