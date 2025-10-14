import sqlite3
import json
import logging
import threading
import time
from datetime import datetime
from typing import Dict, List, Optional, Tuple
from enum import Enum
from contextlib import contextmanager

logger = logging.getLogger(__name__)


class CandidateStatus(Enum):
    """Status of candidate in recruitment pipeline"""
    RECEIVED = "received"
    SHORTLISTED = "shortlisted"
    EMAIL_SENT = "email_sent"
    INTERESTED = "interested"
    REJECTED = "rejected"
    HIRED = "hired"


class DatabaseAgent:
    """
    SQLite database for managing the entire recruitment pipeline with thread-safety.
    """
    
    _lock = threading.Lock() 

    def __init__(self, db_path: str = "recruitment_pipeline.db"):
        """
        Initialize the database connection.
        """
        self.db_path = db_path
        self._initialize_database()
        logger.info(f"✓ Database initialized at {db_path}")
    #wal
    @contextmanager
    def _get_connection(self):
        """Context manager for database connections with WAL mode and timeout."""
        conn = sqlite3.connect(self.db_path, timeout=20, check_same_thread=False)
        conn.row_factory = sqlite3.Row  
        conn.execute("PRAGMA journal_mode=WAL;")  
        conn.execute("PRAGMA synchronous=NORMAL;")  
        try:
            yield conn
            conn.commit()
        except Exception as e:
            conn.rollback()
            logger.error(f"Database error: {e}")
            raise
        finally:
            conn.close()

    def _safe_execute(self, query: str, params=(), retries: int = 5, delay: float = 0.3):
        """
        Executes SQL safely with retry logic for 'database is locked' errors.
        Automatically handles concurrent writes from multiple threads.
        """
        for attempt in range(retries):
            try:
                with self._lock: 
                    with self._get_connection() as conn:
                        cursor = conn.cursor()
                        cursor.execute(query, params)
                        conn.commit()
                        return cursor
            except sqlite3.OperationalError as e:
                if "database is locked" in str(e):
                    wait_time = delay * (2 ** attempt)
                    logger.warning(f"⚠️ Database locked, retrying in {wait_time:.1f}s (Attempt {attempt+1}/{retries})")
                    time.sleep(wait_time)
                else:
                    raise
        raise Exception("Database remained locked after multiple retries.")

    def _safe_fetchone(self, query: str, params=(), retries: int = 5, delay: float = 0.3):
        """Safely fetch one row with retry logic."""
        for attempt in range(retries):
            try:
                with self._get_connection() as conn:
                    cursor = conn.cursor()
                    cursor.execute(query, params)
                    return cursor.fetchone()
            except sqlite3.OperationalError as e:
                if "database is locked" in str(e):
                    wait_time = delay * (2 ** attempt)
                    logger.warning(f"⚠️ Database locked on read, retrying in {wait_time:.1f}s (Attempt {attempt+1}/{retries})")
                    time.sleep(wait_time)
                else:
                    raise
        raise Exception("Database remained locked after multiple retries.")

    def _safe_fetchall(self, query: str, params=(), retries: int = 5, delay: float = 0.3):
        """Safely fetch all rows with retry logic."""
        for attempt in range(retries):
            try:
                with self._get_connection() as conn:
                    cursor = conn.cursor()
                    cursor.execute(query, params)
                    return cursor.fetchall()
            except sqlite3.OperationalError as e:
                if "database is locked" in str(e):
                    wait_time = delay * (2 ** attempt)
                    logger.warning(f"⚠️ Database locked on read, retrying in {wait_time:.1f}s (Attempt {attempt+1}/{retries})")
                    time.sleep(wait_time)
                else:
                    raise
        raise Exception("Database remained locked after multiple retries.")
    
    def _initialize_database(self):
        """Create tables if they don't exist"""
        with self._get_connection() as conn:
            cursor = conn.cursor()

            # Job table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS jobs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    job_title TEXT NOT NULL,
                    company_name TEXT,
                    raw_jd_text TEXT NOT NULL,
                    jd_data TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    UNIQUE(job_title, company_name)
                )
            """)
            
            # Candidates table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS candidates (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    candidate_name TEXT NOT NULL,
                    email TEXT UNIQUE NOT NULL,
                    phone TEXT,
                    location TEXT,
                    linkedin_url TEXT,
                    github_url TEXT,
                    skills TEXT,
                    experience_years INTEGER,
                    resume_text TEXT,
                    status TEXT DEFAULT 'received',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Resume table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS resume_analysis (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    candidate_id INTEGER NOT NULL,
                    job_id INTEGER,
                    match_score REAL,
                    matching_skills TEXT,
                    recommendation TEXT,
                    analysis_notes TEXT,
                    analyzed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (candidate_id) REFERENCES candidates(id),
                    FOREIGN KEY (job_id) REFERENCES jobs(id)
                )
            """)

            
            cursor.execute("PRAGMA table_info(resume_analysis)")
            columns = [row["name"] for row in cursor.fetchall()]
            if "job_id" not in columns:
                cursor.execute("ALTER TABLE resume_analysis ADD COLUMN job_id INTEGER")
                logger.info("✓ Added missing column 'job_id' to resume_analysis table")
            
            
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS email_communications (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    candidate_id INTEGER NOT NULL,
                    recipient_email TEXT NOT NULL,
                    subject TEXT,
                    email_body TEXT,
                    email_status TEXT,
                    sent_at TIMESTAMP,
                    response_status TEXT DEFAULT 'pending',
                    response_received_at TIMESTAMP,
                    notes TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (candidate_id) REFERENCES candidates(id)
                )
            """)
            
            #Candidate Evaluations table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS candidate_evaluations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    candidate_id INTEGER NOT NULL,
                    evaluator_name TEXT,
                    rating REAL CHECK(rating >= 0 AND rating <= 5),
                    technical_skills_score REAL,
                    soft_skills_score REAL,
                    cultural_fit_score REAL,
                    interview_feedback TEXT,
                    decision TEXT,
                    evaluated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (candidate_id) REFERENCES candidates(id)
                )
            """)
            
            # Log
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS audit_log (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    candidate_id INTEGER,
                    action TEXT,
                    details TEXT,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (candidate_id) REFERENCES candidates(id)
                )
            """)
            
            logger.info("✓ Database tables created/verified")

    # job operations

    def add_or_get_job(self, jd_text: str, jd_data: Dict) -> int:
        """Adds a new job to the database or retrieves the ID if it already exists."""
        job_title = jd_data.get("job_title", "Unknown Position")
        company_name = jd_data.get("company_name")
        
        
        result = self._safe_fetchone(
            "SELECT id FROM jobs WHERE job_title = ? AND (company_name = ? OR (? IS NULL AND company_name IS NULL))",
            (job_title, company_name, company_name)
        )
        if result:
            job_id = result[0] if isinstance(result, tuple) else result['id']
            logger.info(f"✓ Job '{job_title}' already exists with ID: {job_id}")
            return job_id
        
        
        self._safe_execute(
            "INSERT INTO jobs (job_title, company_name, raw_jd_text, jd_data) VALUES (?, ?, ?, ?)",
            (job_title, company_name, jd_text, json.dumps(jd_data))
        )
        
        
        result = self._safe_fetchone("SELECT id FROM jobs ORDER BY id DESC LIMIT 1")
        job_id = result[0] if isinstance(result, tuple) else result['id']
        logger.info(f"✓ New job '{job_title}' added with ID: {job_id}")
        return job_id

    def get_latest_job(self) -> Optional[Dict]:
        """Retrieves the most recently added job from the database."""
        row = self._safe_fetchone("SELECT * FROM jobs ORDER BY created_at DESC LIMIT 1")
        if row:
            job = dict(row) if not isinstance(row, tuple) else row
            if isinstance(job, dict) and "jd_data" in job:
                job["jd_data"] = json.loads(job["jd_data"]) if job["jd_data"] else {}
            return job
        return None

    #candidate operations
    
    def add_candidate(self, candidate_data: Dict) -> int:
        """Adds a new candidate to the database."""
        skills_json = json.dumps(candidate_data.get("skills", []))
        try:
            cursor = self._safe_execute("""
                INSERT INTO candidates (
                    candidate_name, email, phone, location,
                    linkedin_url, github_url, skills, experience_years,
                    resume_text, status
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                candidate_data.get("candidate_name"),
                candidate_data.get("email"),
                candidate_data.get("phone"),
                candidate_data.get("location"),
                candidate_data.get("linkedin_url"),
                candidate_data.get("github_url"),
                skills_json,
                candidate_data.get("experience_years"),
                candidate_data.get("raw_text", ""),
                CandidateStatus.RECEIVED.value
            ))
            candidate_id = cursor.lastrowid
            self._log_action_safe(candidate_id, "CANDIDATE_ADDED", f"Candidate {candidate_data.get('candidate_name')} added")
            logger.info(f"✓ Candidate added with ID: {candidate_id}")
            return candidate_id
        except sqlite3.IntegrityError:
            logger.warning(f"✗ Candidate with email {candidate_data.get('email')} already exists")
            result = self._safe_fetchone("SELECT id FROM candidates WHERE email = ?", (candidate_data.get("email"),))
            return result[0] if result else None

    def update_candidate_status(self, candidate_id: int, status: str) -> bool:
        """Updates a candidate's status in the pipeline."""
        self._safe_execute(
            "UPDATE candidates SET status = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
            (status, candidate_id)
        )
        self._log_action_safe(candidate_id, "STATUS_UPDATED", f"Status changed to {status}")
        logger.info(f"✓ Candidate {candidate_id} status updated to {status}")
        return True

    #analysis operations
    
    def add_resume_analysis(self, candidate_id: int, job_id: int, analysis_data: Dict) -> int:
        """Stores resume analysis, linking a candidate to a specific job."""
        matching_skills_json = json.dumps(analysis_data.get("matching_skills", []))
        cursor = self._safe_execute("""
            INSERT INTO resume_analysis (
                candidate_id, job_id, match_score, matching_skills, recommendation, analysis_notes
            ) VALUES (?, ?, ?, ?, ?, ?)
        """, (
            candidate_id,
            job_id,
            analysis_data.get("match_score"),
            matching_skills_json,
            analysis_data.get("recommendation"),
            analysis_data.get("notes", "")
        ))
        analysis_id = cursor.lastrowid
        if analysis_data.get("recommendation", "").lower() == "shortlist":
            self.update_candidate_status(candidate_id, CandidateStatus.SHORTLISTED.value)
        logger.info(f"✓ Analysis added for candidate {candidate_id} for job {job_id}")
        return analysis_id

    def log_email_communication(self, candidate_id: int, email_data: Dict) -> int:
        """Logs email communication with a candidate."""
        cursor = self._safe_execute("""
            INSERT INTO email_communications (
                candidate_id, recipient_email, subject, email_body, 
                email_status, sent_at, notes
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            candidate_id,
            email_data.get("recipient_email", ""),
            email_data.get("subject", ""),
            email_data.get("email_body", ""),
            email_data.get("email_status", "sent"),
            datetime.now(),
            email_data.get("notes", "")
        ))
        email_id = cursor.lastrowid
        self._log_action_safe(candidate_id, "EMAIL_SENT", f"Email: {email_data.get('subject')}")
        logger.info(f"✓ Email communication logged for candidate {candidate_id}")
        return email_id

    #internal helpers
    
    def _log_action_safe(self, candidate_id: Optional[int], action: str, details: str):
        """Logs an action in the audit trail using safe execution."""
        self._safe_execute(
            "INSERT INTO audit_log (candidate_id, action, details) VALUES (?, ?, ?)",
            (candidate_id, action, details)
        )