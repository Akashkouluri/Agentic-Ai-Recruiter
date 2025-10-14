import React, { useState } from 'react';

// The URL of your FastAPI backend
const API_URL = "https://agentic-ai-backend.onrender.com/upload";

function RecruiterForm() {
  const [resumeFile, setResumeFile] = useState(null);
  const [jdText, setJdText] = useState("");
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState("");
  const [error, setError] = useState("");

  const handleSubmit = async (event) => {
    event.preventDefault();
    if (!resumeFile || !jdText) {
      setError("Please provide both a resume file and a job description.");
      return;
    }

    setLoading(true);
    setResult("");
    setError("");

    const formData = new FormData();
    formData.append("resume_file", resumeFile);
    formData.append("jd_text", jdText);

    try {
      const response = await fetch(`${API_URL}/chat`, {
        method: "POST",
        body: formData,
      });

      if (!response.ok) {
        const errData = await response.json();
        throw new Error(errData.detail || "An unknown error occurred.");
      }

      const data = await response.json();
      setResult(data.response);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="panel">
      <h2>Recruiter Pipeline</h2>
      <form onSubmit={handleSubmit}>
        <div>
          <label htmlFor="resume">Upload Resume</label>
          <input
            id="resume"
            type="file"
            accept=".pdf,.doc,.docx,.txt"
            onChange={(e) => setResumeFile(e.target.files[0])}
            required
          />
        </div>
        <div>
          <label htmlFor="jd">Paste Job Description</label>
          <textarea
            id="jd"
            value={jdText}
            onChange={(e) => setJdText(e.target.value)}
            placeholder="Paste the full job description here..."
            required
          />
        </div>
        <button type="submit" disabled={loading}>
          {loading ? "Processing..." : "Analyze Candidate"}
        </button>
      </form>

      {error && <div className="error">{error}</div>}
      {result && (
        <div className="result">
          <h3>Analysis Complete</h3>
          <pre>{result}</pre>
        </div>
      )}
    </div>
  );
}

export default RecruiterForm;
