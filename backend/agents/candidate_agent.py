from langchain_ollama import ChatOllama
from langchain_core.messages import SystemMessage, HumanMessage
from typing import Dict, Optional
from .jd_database import JDDatabaseAgent


class CandidateAgent:
    """Answers candidate questions about job postings by fetching context from a database."""
    
    def __init__(self, jd_db_agent: JDDatabaseAgent, model: str = "gemma2:2b"):
        self.llm = ChatOllama(model=model)
        self.jd_db_agent = jd_db_agent

    def answer_query(self, query: str) -> Dict:
        """
        Answers a candidate's question by first fetching the latest job description for context.
        """
        if not query or len(query.strip()) < 2:
            return {
                "answer": "Please provide a specific question about the job.",
                "confidence": 0.0
            }

        faq_answer = self.handle_common_questions(query)
        if faq_answer:
            return {
                "answer": faq_answer,
                "confidence": 0.95,
                "has_context": False
            }

        latest_job = self.jd_db_agent.get_latest_job()
        jd_context = latest_job.get("raw_jd_text") if latest_job else None
        
        system_prompt = self._build_system_prompt(jd_context)
        
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=query)
        ]
        
        try:
            response = self.llm.invoke(messages)
            
            return {
                "answer": response.content,
                "confidence": self._estimate_confidence(response.content, jd_context),
                "has_context": bool(jd_context)
            }
        except Exception as e:
            print(f"Error answering query: {e}")
            return {
                "answer": "I'm sorry, I encountered an error processing your question. Please try again.",
                "confidence": 0.0,
                "error": str(e)
            }
    
    def _build_system_prompt(self, jd_context: Optional[str]) -> str:
        base_prompt = """You are a helpful and professional AI recruitment assistant.
You help job candidates understand job requirements, application processes, and answer their questions.

Guidelines:
- Be clear, accurate, and professional.
- If you don't have specific information, be honest about it.
- Encourage candidates to reach out to HR for details not in the job description.
- Keep answers concise but informative (2-4 sentences)."""

        if jd_context:
            return f"""{base_prompt}\n\n**Use the following job description to answer the user's question accurately.**
Job Description Context:\n---\n{jd_context[:2000]}\n---
If the answer is not in the context, say that you don't have that specific information and suggest contacting HR."""
        else:
            return f"""{base_prompt}\n\n**Note: No specific job description was provided.** Answer general recruitment questions and guide candidates to ask for job-specific details or contact HR."""
    
    def _estimate_confidence(self, answer: str, jd_context: Optional[str]) -> float:
        if not jd_context:
            return 0.5
        
        uncertainty_phrases = [
            "not sure", "unclear", "don't know", "cannot find",
            "not specified", "please contact", "reach out to hr",
            "not mentioned", "doesn't say"
        ]
        
        if any(phrase in answer.lower() for phrase in uncertainty_phrases):
            return 0.6
        else:
            return 0.9

    def handle_common_questions(self, query: str) -> Optional[str]:
        query_lower = query.lower()
        faqs = {
            "how do i apply": "To apply, please look for the application link on our careers page or the platform where you found the job posting. Typically, you'll need to submit your resume and a cover letter.",
            "application status": "To check your application status, it's best to contact our HR team directly through the email provided in the job posting. They will have the most up-to-date information for you.",
            "interview process": "Our typical interview process involves an initial screening call, one or two technical rounds, and a final interview with the hiring manager. The exact steps can vary depending on the role.",
            "timeline": "The hiring timeline can vary, but we strive to get back to all applicants within one to two weeks. For more specific information, please reach out to our HR department."
        }
        
        for key, answer in faqs.items():
            if key in query_lower:
                return answer
        
        return None