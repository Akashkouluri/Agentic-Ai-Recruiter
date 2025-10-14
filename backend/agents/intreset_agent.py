import json
import os
from datetime import datetime
from typing import Dict, List


class InterestLoggerAgent:
    """Logs candidate evaluation results to JSON file"""
    
    def __init__(self, log_file: str = "candidate_logs.json"):
        self.log_file = log_file
    
    def log_evaluation(
        self,
        candidate_data: Dict,
        jd_data: Dict,
        match_result: Dict,
        email_result: Dict
    ) -> Dict:
        """
        Log candidate evaluation to file
        
        Args:
            candidate_data: Resume data
            jd_data: Job description data
            match_result: Match results
            email_result: Email sending results
            
        Returns:
            Log entry with status
        """
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "candidate": {
                "name": candidate_data.get("candidate_name", "Unknown"),
                "email": candidate_data.get("email", ""),
                "phone": candidate_data.get("phone"),
                "experience_years": candidate_data.get("experience_years", 0),
                "skills": candidate_data.get("skills", []),
                "projects_count": len(candidate_data.get("projects", []))
            },
            "job": {
                "title": jd_data.get("job_title", "Position"),
                "location": jd_data.get("location", "Not specified")
            },
            "evaluation": {
                "match_score": match_result.get("match_score", 0),
                "recommendation": match_result.get("recommendation", "reject"),
                "matching_skills": match_result.get("matching_skills", []),
                "missing_skills": match_result.get("missing_skills", []),
                "reasoning": match_result.get("reasoning", "")
            },
            "outreach": {
                "email_sent": email_result.get("email_sent", False),
                "email_reason": email_result.get("reason", "")
            },
            "status": self._determine_status(match_result, email_result)
        }
        
        
        try:
            self._save_log(log_entry)
            print(f"✓ Logged evaluation for {log_entry['candidate']['name']}")
            return {
                "logged": True,
                "log_entry": log_entry,
                "message": "Evaluation logged successfully"
            }
        except Exception as e:
            print(f"✗ Logging error: {e}")
            return {
                "logged": False,
                "error": str(e),
                "message": "Failed to log evaluation"
            }
    
    def _save_log(self, log_entry: Dict):
        """Save log entry to JSON file"""
    
        if os.path.exists(self.log_file):
            with open(self.log_file, 'r') as f:
                logs = json.load(f)
        else:
            logs = []
        
        #entry
        logs.append(log_entry)
        
    
        with open(self.log_file, 'w') as f:
            json.dump(logs, f, indent=2)
    
    def _determine_status(self, match_result: Dict, email_result: Dict) -> str:
        """Determine candidate status"""
        recommendation = match_result.get("recommendation", "reject")
        email_sent = email_result.get("email_sent", False)
        
        if recommendation == "shortlist" and email_sent:
            return "contacted"
        elif recommendation == "shortlist":
            return "shortlisted"
        elif recommendation == "maybe":
            return "under_review"
        else:
            return "rejected"
    
    def get_all_logs(self) -> List[Dict]:
        """Retrieve all logged evaluations"""
        try:
            if os.path.exists(self.log_file):
                with open(self.log_file, 'r') as f:
                    return json.load(f)
            return []
        except Exception as e:
            print(f"Error reading logs: {e}")
            return []
    
    def get_stats(self) -> Dict:
        """Get statistics from logs"""
        logs = self.get_all_logs()
        
        if not logs:
            return {
                "total_evaluations": 0,
                "shortlisted": 0,
                "contacted": 0,
                "rejected": 0,
                "average_score": 0.0
            }
        
        total = len(logs)
        shortlisted = sum(1 for log in logs if log["evaluation"]["recommendation"] == "shortlist")
        contacted = sum(1 for log in logs if log["outreach"]["email_sent"])
        rejected = sum(1 for log in logs if log["evaluation"]["recommendation"] == "reject")
        
        scores = [log["evaluation"]["match_score"] for log in logs]
        avg_score = sum(scores) / len(scores) if scores else 0.0
        
        return {
            "total_evaluations": total,
            "shortlisted": shortlisted,
            "contacted": contacted,
            "rejected": rejected,
            "average_score": round(avg_score, 2)
        }