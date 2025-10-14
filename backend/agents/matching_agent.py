from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from typing import Dict, List, Literal
import re


class MatchingAgent:
    """Matches resumes against job descriptions"""

    def __init__(self, min_shortlist_score: float = 15.0):
        self.min_shortlist_score = min_shortlist_score
    
    def _calculate_tfidf_similarity(self, resume_text: str, jd_text: str) -> float:
        """
        Calculate TF-IDF cosine similarity between resume and JD texts.
        Returns a score between 0 and 100.
        """
        try:
           
            documents = [resume_text, jd_text]
            
    
            tfidf_vectorizer = TfidfVectorizer(stop_words='english')
            
            
            tfidf_matrix = tfidf_vectorizer.fit_transform(documents)
            
            
            cosine_sim = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])
            
        
            score = cosine_sim[0][0] * 100
            return score
        
        except ValueError:
        
            return 0.0
        except Exception as e:
            print(f"TF-IDF calculation error: {e}")
            return 0.0  


    def calculate_match(
        self, 
        resume_data: Dict, 
        jd_data: Dict,
        resume_text: str = "",
        jd_text: str = ""
    ) -> Dict:
        """
        Calculates the match score and ensures a valid dictionary is always returned.
        """
        
        try:
            
            tfidf_score = self._calculate_tfidf_similarity(resume_text, jd_text)
            
            
            skill_score, matching_skills, missing_skills = self._calculate_skill_match(
                resume_data.get("skills", []),
                jd_data.get("required_skills", [])
            )
            
            candidate_exp = resume_data.get("experience_years") or 0
            experience_score = self._calculate_experience_match(
                candidate_exp,
                jd_data.get("experience_required")
            )
            
            #fianl score
            final_score = (
                tfidf_score * 0.6 +
                skill_score * 0.3 +
                experience_score * 0.1
            )
            
            # reasoning
            recommendation = self._get_recommendation(final_score)
            reasoning = self._generate_reasoning(
                final_score, matching_skills, missing_skills, resume_data, jd_data
            )
            
            return {
                "match_score": round(final_score, 2),
                "tfidf_score": round(tfidf_score, 2),
                "skill_match_score": round(skill_score, 2),
                "experience_match_score": round(experience_score, 2),
                "matching_skills": matching_skills,
                "missing_skills": missing_skills,
                "recommendation": recommendation,
                "reasoning": reasoning
            }

        except Exception as e:
            print(f"FATAL ERROR in MatchingAgent: {e}")
            
            return {
                "match_score": 0.0,
                "tfidf_score": 0.0,
                "skill_match_score": 0.0,
                "experience_match_score": 0.0,
                "matching_skills": [],
                "missing_skills": jd_data.get("required_skills", []),
                "recommendation": "reject",
                "reasoning": f"An internal error occurred during matching: {e}"
            }

    def _calculate_experience_match(
        self, 
        candidate_years: float, 
        required_exp: str
    ) -> float:
        """Calculate experience match score"""
        
        if not required_exp:
            
            return 100.0

        try:
           
            numbers = re.findall(r'\d+', required_exp)
            
            if not numbers:
                return 100.0 
            
            min_years = int(numbers[0])
            max_years = int(numbers[-1]) if len(numbers) > 1 else min_years
            
            if candidate_years >= min_years and candidate_years <= max_years:
                return 100.0 
            elif candidate_years < min_years:
                gap = min_years - candidate_years
                return max(0, 100 - (gap * 15)) 
            else:
                gap = candidate_years - max_years
                return max(70, 100 - (gap * 5)) 
                
        except Exception as e:
            print(f"Experience calculation error: {e}")
            return 50.0 
        final_score = (
            tfidf_score * 0.6 +
            skill_score * 0.3 +
            experience_score * 0.1
        )
        
        
        recommendation = self._get_recommendation(final_score)
        reasoning = self._generate_reasoning(
            final_score, 
            matching_skills, 
            missing_skills,
            resume_data,
            jd_data
        )
        
        return {
            "match_score": round(final_score, 2),
            "tfidf_score": round(tfidf_score, 2),
            "skill_match_score": round(skill_score, 2),
            "experience_match_score": round(experience_score, 2),
            "matching_skills": matching_skills,
            "missing_skills": missing_skills,
            "recommendation": recommendation,
            "reasoning": reasoning
        }
    
    
    def _calculate_skill_match(
        self, 
        candidate_skills: List[str], 
        required_skills: List[str]
    ) -> tuple:
        """Calculate skill match percentage"""
        if not required_skills:
            return 100.0, [], []
        
        #skills
        candidate_set = set(s.lower().strip() for s in candidate_skills)
        required_set = set(s.lower().strip() for s in required_skills)
        
        #matching
        matching = list(candidate_set & required_set)
        missing = list(required_set - candidate_set)
        
        # Calculate score
        match_ratio = len(matching) / len(required_set)
        score = match_ratio * 100
        
        return score, matching, missing
    
    def _calculate_experience_match(
        self, 
        candidate_years: float, 
        required_exp: str
    ) -> float:
        """Calculate experience match score"""
        try:
            
            numbers = re.findall(r'\d+', required_exp)
            
            if not numbers:
                return 100.0 
            
            min_years = int(numbers[0])
            max_years = int(numbers[-1]) if len(numbers) > 1 else min_years
            
            
            if candidate_years >= min_years and candidate_years <= max_years:
                return 100.0 
            elif candidate_years < min_years:
                
                gap = min_years - candidate_years
                return max(0, 100 - (gap * 15))  
            else:
               
                gap = candidate_years - max_years
                return max(70, 100 - (gap * 5))  
                
        except Exception as e:
            print(f"Experience calculation error: {e}")
            return 50.0  
    
    def _get_recommendation(self, score: float) -> Literal["shortlist", "maybe", "reject"]:
        """Get hiring recommendation based on score"""
        if score >= self.min_shortlist_score:
            return "shortlist"
        elif score >= 10:
            return "maybe"
        else:
            return "reject"
    
    def _generate_reasoning(
        self,
        score: float,
        matching_skills: List[str],
        missing_skills: List[str],
        resume_data: Dict,
        jd_data: Dict
    ) -> str:
        """Generate human-readable reasoning for the match"""
        reasoning_parts = []
        
        if score >= 15:
            reasoning_parts.append("Strong overall match with job requirements.")
        elif score >= 10:
            reasoning_parts.append("Moderate fit with some gaps to consider.")
        else:
            reasoning_parts.append("Insufficient alignment with job requirements.")
        
        if matching_skills:
            skill_count = len(matching_skills)
            reasoning_parts.append(
                f"Possesses {skill_count} key required skill{'s' if skill_count > 1 else ''}: {', '.join(sorted(matching_skills)[:3])}."
            )
        
        if missing_skills:
            missing_count = len(missing_skills)
            reasoning_parts.append(
                f"Missing {missing_count} required skill{'s' if missing_count > 1 else ''}: {', '.join(sorted(missing_skills)[:3])}."
            )
        
        candidate_exp = resume_data.get("experience_years", 0)
        if candidate_exp > 0:
            reasoning_parts.append(f"Has {candidate_exp} years of relevant experience.")
        
        return " ".join(reasoning_parts)