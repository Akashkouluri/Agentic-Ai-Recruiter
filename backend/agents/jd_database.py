import sqlite3
import json
import logging
import threading
import time
from typing import Dict, Optional
from contextlib import contextmanager

logger = logging.getLogger(__name__)

class JDDatabaseAgent:
    """Thread-safe and lock-resistant SQLite database manager for job descriptions."""

    _lock = threading.Lock() 

    def __init__(self, db_path: str = "jobs.db"):
        """Initializes the database and ensures schema consistency."""
        self.db_path = db_path
        self._initialize_database()
        logger.info(f"✓ Job Description Database initialized at {db_path}")


    @contextmanager
    def _get_connection(self):
        """Provides a managed SQLite connection with WAL mode and timeout."""
        conn = sqlite3.connect(self.db_path, timeout=15, check_same_thread=False)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA journal_mode=WAL;") 
        try:
            yield conn
            conn.commit()
        except Exception as e:
            conn.rollback()
            logger.error(f"JD Database error: {e}")
            raise
        finally:
            conn.close()


    def _safe_execute(self, query: str, params=(), retries: int = 5, delay: float = 0.5):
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
                        return cursor
            except sqlite3.OperationalError as e:
                if "database is locked" in str(e):
                    wait_time = delay * (attempt + 1)
                    logger.warning(f"⚠️ Database locked, retrying in {wait_time:.1f}s (Attempt {attempt+1}/{retries})")
                    time.sleep(wait_time)
                else:
                    raise
        raise Exception("Database remained locked after multiple retries.")

    def _initialize_database(self):
        """Creates the 'jobs' table if it doesn't already exist."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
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
            logger.info("✓ 'jobs' table verified.")

    def add_or_get_job(self, jd_text: str, jd_data: Dict) -> int:
        """Adds a new job or retrieves an existing one safely."""
        job_title = jd_data.get("job_title", "Unknown Position")
        company_name = jd_data.get("company_name")

        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT id FROM jobs
                WHERE job_title = ? AND (company_name = ? OR (? IS NULL AND company_name IS NULL))
            """, (job_title, company_name, company_name))
            result = cursor.fetchone()

            if result:
                job_id = result["id"]
                logger.info(f"✓ Job '{job_title}' already exists with ID: {job_id}")
                return job_id

        
        self._safe_execute("""
            INSERT INTO jobs (job_title, company_name, raw_jd_text, jd_data)
            VALUES (?, ?, ?, ?)
        """, (job_title, company_name, jd_text, json.dumps(jd_data)))

    
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id FROM jobs ORDER BY id DESC LIMIT 1")
            job_id = cursor.fetchone()["id"]

        logger.info(f"✓ New job '{job_title}' stored with ID: {job_id}")
        return job_id

    def get_latest_job(self) -> Optional[Dict]:
        """Retrieves the most recently added job."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM jobs ORDER BY created_at DESC LIMIT 1")
            row = cursor.fetchone()
            if row:
                job = dict(row)
                logger.info(f"✓ Fetched latest job: '{job['job_title']}'")
                return job
            logger.warning("✗ No jobs found in the database.")
            return None
