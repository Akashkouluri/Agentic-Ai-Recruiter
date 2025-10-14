from langchain_ollama import ChatOllama
from langchain_core.messages import SystemMessage, HumanMessage
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Dict, Optional
import os
from dotenv import load_dotenv
import logging
import re

load_dotenv()
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class EmailAgent:
    """Sends personalized outreach emails to shortlisted candidates"""
    
    def __init__(self, model: str = "gemma2:2b", **kwargs):
        """Initializes the EmailAgent with default values."""
        self.llm = ChatOllama(model=model, temperature=0.5)
        
        self.default_company_name = kwargs.get("company_name", "Our Company")
        self.default_recruiter_name = kwargs.get("recruiter_name", "The Hiring Team")
        
        self.smtp_server = kwargs.get("smtp_server", "smtp.gmail.com")
        self.smtp_port = kwargs.get("smtp_port", 465)
        self.sender_email = os.getenv("SENDER_EMAIL")
        self.sender_password = os.getenv("SENDER_PASSWORD")
        
        if not self.sender_email or not self.sender_password:
            logger.warning("Email credentials not found. Agent will run in DRY RUN mode.")

    def send_outreach(self, candidate_data: Dict, jd_data: Dict, match_result: Dict) -> Dict:
        """Generates and sends a personalized outreach email to a candidate."""
        company_name = jd_data.get("company_name") or self.default_company_name
        recruiter_name = jd_data.get("recruiter_name") or self.default_recruiter_name
        
        candidate_email = candidate_data.get("email")
        candidate_name = candidate_data.get("candidate_name", "Candidate")
        
        base_response = {"email_sent": False, "recipient": candidate_email, "email_body": None, "reason": ""}

        if not self._is_valid_email(candidate_email):
            base_response["reason"] = f"Invalid email for {candidate_name}: {candidate_email}"
            return base_response

        if match_result.get("recommendation", "").lower() != "shortlist":
            base_response["reason"] = "Candidate not shortlisted."
            return base_response
        
        logger.info(f"Generating email for {candidate_name} from {company_name}...")
        
        email_body = self._generate_email(candidate_data, jd_data, match_result, company_name, recruiter_name)
        base_response["email_body"] = email_body
        
        job_title = jd_data.get("job_title", "Position")
        subject = f"An Opportunity at {company_name}: {job_title}"
        
        if not (self.sender_email and self.sender_password):
            self._perform_dry_run(candidate_name, candidate_email, subject, email_body)
            base_response["reason"] = "Dry run mode (no credentials)."
            return base_response
            
        try:
            success = self._send_email(candidate_email, subject, email_body)
            if success:
                base_response["email_sent"] = True
                base_response["reason"] = "Email sent successfully."
        except Exception as e:
            base_response["reason"] = f"SMTP Error: {e}"
            
        return base_response

    def _generate_email(self, candidate_data: Dict, jd_data: Dict, match_result: Dict, company_name: str, recruiter_name: str) -> str:
        """Generates email content using the LLM and appends the Q&A link."""
        candidate_name = candidate_data.get("candidate_name", "there")
        job_title = jd_data.get("job_title", "this position")

        system_prompt = f"""You are a friendly recruiter named {recruiter_name} from {company_name}.
Write a warm, personalized outreach email to a promising candidate.
Keep it concise and professional (around 150 words). Mention you were impressed by their background.
Sign off with '{recruiter_name}' and your title 'Recruiter' at {company_name}."""
        
        user_prompt = f"Generate the email for Candidate: {candidate_name} for the Job Title: {job_title}."
        
        try:
            response = self.llm.invoke([SystemMessage(content=system_prompt), HumanMessage(content=user_prompt)])
            base_email_body = response.content.strip()
        except Exception as e:
            logger.warning(f"LLM generation failed: {e}. Using fallback template.")
           
            return self._fallback_email_template(candidate_name, job_title, company_name, recruiter_name)

        # q & a section
        qa_section = self._get_qa_section()
        
        full_email = f"{base_email_body}\n\n{qa_section}"
        return full_email

    def _send_email(self, to_email: str, subject: str, body: str) -> bool:
        """Sends an email via the configured SMTP server."""
        msg = MIMEMultipart()
        msg['From'] = self.sender_email
        msg['To'] = to_email
        msg['Subject'] = subject
        msg.attach(MIMEText(body, 'plain'))
        
        with smtplib.SMTP_SSL(self.smtp_server, self.smtp_port) as server:
            server.login(self.sender_email, self.sender_password)
            server.send_message(msg)
            logger.info(f"Successfully sent email to {to_email}")
        return True
    
    def _perform_dry_run(self, name: str, email: str, subject: str, body: str):
        """Logs the email content to the console instead of sending."""
        logger.info("--- DRY RUN: SIMULATING EMAIL ---")
        logger.info(f"To: {name} <{email}>")
        logger.info(f"Subject: {subject}")
        logger.info("Body:\n" + body)
        logger.info("--- END DRY RUN ---")

    #reuse 
    def _get_qa_section(self) -> str:
        """Returns the formatted string for the Q&A service link."""
        return """---
**Have Questions?**

We have an AI assistant available to answer your questions about the role. You can interact with it via our API.

**API Endpoint URL:** `http://127.0.0.1:8000/ask`

To use it, send a POST request with your question in a JSON body. For example, using cURL:
`curl -X POST -H "Content-Type: application/json" -d '{"query": "What are the key responsibilities?"}' http://127.0.0.1:8000/ask`
---"""

    #fallback
    def _fallback_email_template(self, name: str, job: str, company_name: str, recruiter_name: str) -> str:
        """Provides a fallback email template that also includes the Q&A link."""
        base_template = f"""Dear {name},

My name is {recruiter_name} from {company_name}. I came across your profile and was impressed by your experience. We have an opening for a {job} that seems like a strong fit based on your background.

Would you be open to a brief chat next week to discuss this opportunity further?

Best regards,
{recruiter_name}
Recruiter
{company_name}
"""
        qa_section = self._get_qa_section()
        return f"{base_template}\n\n{qa_section}"

    @staticmethod
    def _is_valid_email(email: Optional[str]) -> bool:
        if not email: return False
        return bool(re.match(r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$", email))