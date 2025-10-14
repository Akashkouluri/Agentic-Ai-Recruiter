from typing import Literal


class ClassifierAgent:
    """Classifies incoming requests as recruiter or candidate flow"""
    
    def __init__(self):
        self.recruiter_keywords = [
            "analyze", "evaluate", "shortlist", "schedule", "interview", 
            "review", "select", "reject", "hire", "notify", "approve", 
            "connect", "recommend", "filter", "match", "assign", "track", 
            "update", "rate", "compare", "assess", "screen", "verify", 
            "invite", "manage", "optimize", "sort", "rank", "analyze_profile", 
            "approve_candidate", "conduct_interview", "evaluate_test", 
            "send_offer", "finalize_hiring", "generate_report", "archive_resume", 
            "monitor_pipeline", "post_job", "update_status", "contact_candidate", 
            "collect_feedback", "onboard_candidate", "assign_recruiter", 
            "share_profile", "create_shortlist", "generate_summary", "notify_hr", 
            "review_resumes", "update_dashboard", "view_analytics", "set_priority", 
            "add_comment", "forward_resume", "mark_selected", "mark_rejected", 
            "sync_calendar", "manage_pipeline", "export_report", "resume", "cv",
            "candidate", "upload", "job description", "jd", "vacancy", "position"
        ]
        
        self.candidate_keywords = [
            "when", "what", "how", "status", "application", "interview",
            "salary", "benefits", "role", "requirements", "apply", "eligible",
            "process", "timeline", "responsibilities", "culture", "team",
            "remote", "location", "hours", "schedule", "questions", "ask"
        ]
    
    def classify(self, message: str, has_resume: bool = False, has_jd: bool = False) -> Literal["recruiter", "candidate"]:
        """
        Classify the request type
        
        Args:
            message: User message
            has_resume: Whether resume file is uploaded
            has_jd: Whether job description is provided
            
        Returns:
            "recruiter" or "candidate"
        """
        message_lower = message.lower()
        
        # If resume uploaded
        if has_resume or has_jd:
            return "recruiter"
        
        #keyword
        recruiter_score = sum(1 for keyword in self.recruiter_keywords if keyword in message_lower)
        candidate_score = sum(1 for keyword in self.candidate_keywords if keyword in message_lower)
        
        
        if recruiter_score >= candidate_score:
            return "recruiter"
        else:
            return "candidate"
    
    def get_confidence(self, message: str) -> float:
        """
        Get classification confidence score (0-1)
        
        Args:
            message: User message
            
        Returns:
            Confidence score
        """
        message_lower = message.lower()
        
        recruiter_score = sum(1 for keyword in self.recruiter_keywords if keyword in message_lower)
        candidate_score = sum(1 for keyword in self.candidate_keywords if keyword in message_lower)
        
        total_score = recruiter_score + candidate_score
        
        if total_score == 0:
            return 0.5 
        
        max_score = max(recruiter_score, candidate_score)
        return max_score / total_score