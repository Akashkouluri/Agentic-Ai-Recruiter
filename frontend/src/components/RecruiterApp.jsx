import React, { useState } from 'react';
import { Send, Upload, Moon, Sun, User, Briefcase } from 'lucide-react';

export default function RecruiterApp() {
  const [isDark, setIsDark] = useState(false);
  const [role, setRole] = useState('recruiter');
  const [loading, setLoading] = useState(false);
  
  // Recruiter state
  const [resumeFile, setResumeFile] = useState(null);
  const [jobDescription, setJobDescription] = useState('');
  const [recruiterResult, setRecruiterResult] = useState(null);
  
  // Candidate state
  const [candidateQuery, setCandidateQuery] = useState('');
  const [candidateMessages, setCandidateMessages] = useState([]);

  const colors = {
    bg: isDark ? '#111827' : '#ffffff',
    text: isDark ? '#ffffff' : '#111827',
    cardBg: isDark ? '#1f2937' : '#f9fafb',
    inputBg: isDark ? '#374151' : '#ffffff',
    border: isDark ? '#374151' : '#e5e7eb',
    purple: '#9333ea',
    purpleDark: '#7e22ce',
    gray300: isDark ? '#d1d5db' : '#d1d5db',
  };

  const handleRecruiterSubmit = async () => {
    if (!resumeFile || !jobDescription.trim()) {
      alert('Please upload a resume and enter job description');
      return;
    }

    setLoading(true);
    const formData = new FormData();
    formData.append('resume_file', resumeFile);
    formData.append('jd_text', jobDescription);

    try {
      const response = await fetch('http://localhost:8000/chat', {
        method: 'POST',
        body: formData
      });
      const data = await response.json();
      setRecruiterResult(data.response);
    } catch (error) {
      alert('Error processing candidate. Make sure backend is running on port 8000');
      console.error(error);
    } finally {
      setLoading(false);
    }
  };

  const handleCandidateSubmit = async () => {
    if (!candidateQuery.trim()) return;

    const query = candidateQuery;
    setCandidateMessages(prev => [...prev, { type: 'user', text: query }]);
    setCandidateQuery('');
    setLoading(true);

    try {
      const response = await fetch('http://localhost:8000/ask', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ query })
      });
      
      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }
      
      const data = await response.json();
      console.log('Response data:', data);
      
      let responseText = 'No response received';
      if (data.response) {
        responseText = data.response;
      } else if (data.answer) {
        responseText = data.answer;
      } else if (data.message) {
        responseText = data.message;
      } else if (typeof data === 'string') {
        responseText = data;
      } else if (data.content) {
        responseText = data.content;
      }
      
      setCandidateMessages(prev => [...prev, { type: 'assistant', text: responseText }]);
    } catch (error) {
      console.error('Error:', error);
      setCandidateMessages(prev => [...prev, { type: 'assistant', text: `Error: ${error.message}` }]);
    } finally {
      setLoading(false);
    }
  };

  const handleKeyPress = (e, callback) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      callback();
    }
  };

  return (
    <div style={{ 
      minHeight: '100vh', 
      backgroundColor: colors.bg, 
      color: colors.text, 
      transition: 'all 0.3s ease',
      fontFamily: 'system-ui, -apple-system, sans-serif'
    }}>
      {/* Header */}
      <header style={{ 
        borderBottom: `1px solid ${colors.border}`, 
        position: 'sticky', 
        top: 0, 
        zIndex: 50, 
        backdropFilter: 'blur(10px)',
        backgroundColor: isDark ? 'rgba(17, 24, 39, 0.8)' : 'rgba(255, 255, 255, 0.8)'
      }}>
        <div style={{ 
          maxWidth: '1280px', 
          margin: '0 auto', 
          padding: '1rem 1.5rem', 
          display: 'flex', 
          alignItems: 'center', 
          justifyContent: 'space-between' 
        }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
            <div style={{ 
              width: '40px', 
              height: '40px', 
              background: `linear-gradient(135deg, ${colors.purple}, ${colors.purpleDark})`,
              borderRadius: '0.5rem',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center'
            }}>
              <Briefcase style={{ width: '24px', height: '24px', color: 'white' }} />
            </div>
            <h1 style={{ 
              fontSize: '1.875rem', 
              fontWeight: 'bold',
              background: `linear-gradient(90deg, ${colors.purple}, ${colors.purpleDark})`,
              WebkitBackgroundClip: 'text',
              WebkitTextFillColor: 'transparent',
              backgroundClip: 'text'
            }}>
              Recruiter AI
            </h1>
          </div>
          
          <button
            onClick={() => setIsDark(!isDark)}
            style={{
              padding: '0.5rem',
              borderRadius: '0.5rem',
              backgroundColor: isDark ? '#1f2937' : '#e5e7eb',
              border: 'none',
              cursor: 'pointer',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              transition: 'background-color 0.2s'
            }}
            onMouseEnter={(e) => e.target.style.backgroundColor = isDark ? '#111827' : '#d1d5db'}
            onMouseLeave={(e) => e.target.style.backgroundColor = isDark ? '#1f2937' : '#e5e7eb'}
          >
            {isDark ? <Sun style={{ width: '20px', height: '20px', color: '#fbbf24' }} /> : <Moon style={{ width: '20px', height: '20px', color: colors.purple }} />}
          </button>
        </div>
      </header>

      {/* Role Toggle */}
      <div style={{ 
        maxWidth: '1280px', 
        margin: '0 auto', 
        padding: '1.5rem 1.5rem',
      }}>
        <div style={{ 
          display: 'inline-flex', 
          gap: '0.5rem', 
          padding: '0.25rem',
          borderRadius: '0.5rem',
          backgroundColor: colors.cardBg,
          border: `1px solid ${colors.border}`
        }}>
          <button
            onClick={() => setRole('recruiter')}
            style={{
              display: 'flex',
              alignItems: 'center',
              gap: '0.5rem',
              padding: '0.5rem 1rem',
              borderRadius: '0.375rem',
              border: 'none',
              cursor: 'pointer',
              fontWeight: '500',
              transition: 'all 0.2s',
              backgroundColor: role === 'recruiter' ? `linear-gradient(90deg, ${colors.purple}, ${colors.purpleDark})` : 'transparent',
              color: role === 'recruiter' ? 'white' : colors.text,
              boxShadow: role === 'recruiter' ? '0 10px 15px rgba(147, 51, 234, 0.3)' : 'none'
            }}
          >
            <Briefcase style={{ width: '16px', height: '16px' }} />
            Recruiter
          </button>
          <button
            onClick={() => setRole('candidate')}
            style={{
              display: 'flex',
              alignItems: 'center',
              gap: '0.5rem',
              padding: '0.5rem 1rem',
              borderRadius: '0.375rem',
              border: 'none',
              cursor: 'pointer',
              fontWeight: '500',
              transition: 'all 0.2s',
              backgroundColor: role === 'candidate' ? `linear-gradient(90deg, ${colors.purple}, ${colors.purpleDark})` : 'transparent',
              color: role === 'candidate' ? 'white' : colors.text,
              boxShadow: role === 'candidate' ? '0 10px 15px rgba(147, 51, 234, 0.3)' : 'none'
            }}
          >
            <User style={{ width: '16px', height: '16px' }} />
            Candidate
          </button>
        </div>
      </div>

      {/* Main Content */}
      <main style={{ 
        maxWidth: '1280px', 
        margin: '0 auto', 
        padding: '0 1.5rem 3rem' 
      }}>
        {role === 'recruiter' ? (
          // Recruiter Interface
          <div style={{ 
            display: 'grid', 
            gridTemplateColumns: window.innerWidth > 1024 ? '1fr 1fr' : '1fr', 
            gap: '2rem' 
          }}>
            <div style={{ 
              borderRadius: '0.75rem', 
              border: `1px solid ${colors.border}`,
              overflow: 'hidden',
              boxShadow: '0 10px 25px rgba(0, 0, 0, 0.1)',
              transition: 'box-shadow 0.3s'
            }}>
              <div style={{ 
                background: `linear-gradient(90deg, ${colors.purple}, ${colors.purpleDark})`,
                padding: '1.5rem',
              }}>
                <h2 style={{ fontSize: '1.25rem', fontWeight: 'bold', color: 'white' }}>Candidate Evaluation</h2>
              </div>
              
              <div style={{ padding: '1.5rem', display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
                <div>
                  <label style={{ display: 'block', fontSize: '0.875rem', fontWeight: '500', marginBottom: '0.75rem' }}>Upload Resume (PDF)</label>
                  <div style={{ 
                    border: `2px dashed ${colors.border}`, 
                    borderRadius: '0.5rem', 
                    padding: '1.5rem',
                    textAlign: 'center',
                    cursor: 'pointer',
                    transition: 'all 0.2s'
                  }}>
                    <input
                      type="file"
                      accept=".pdf"
                      onChange={(e) => setResumeFile(e.target.files?.[0])}
                      style={{ display: 'none' }}
                      id="resume-input"
                    />
                    <label htmlFor="resume-input" style={{ cursor: 'pointer', display: 'block' }}>
                      <Upload style={{ width: '32px', height: '32px', margin: '0 auto 0.5rem', color: colors.purple }} />
                      <p style={{ fontSize: '0.875rem' }}>{resumeFile ? resumeFile.name : 'Click to upload or drag and drop'}</p>
                      <p style={{ fontSize: '0.75rem', color: '#6b7280', marginTop: '0.25rem' }}>PDF files only</p>
                    </label>
                  </div>
                </div>

                <div>
                  <label style={{ display: 'block', fontSize: '0.875rem', fontWeight: '500', marginBottom: '0.75rem' }}>Job Description</label>
                  <textarea
                    value={jobDescription}
                    onChange={(e) => setJobDescription(e.target.value)}
                    placeholder="Paste the job description here..."
                    style={{
                      width: '100%',
                      height: '160px',
                      padding: '1rem',
                      borderRadius: '0.5rem',
                      border: `1px solid ${colors.border}`,
                      backgroundColor: colors.inputBg,
                      color: colors.text,
                      fontFamily: 'inherit',
                      resize: 'none',
                      outline: 'none',
                      transition: 'all 0.2s'
                    }}
                    onFocus={(e) => e.target.style.boxShadow = `0 0 0 3px rgba(147, 51, 234, 0.1)`}
                    onBlur={(e) => e.target.style.boxShadow = 'none'}
                  />
                </div>

                <button
                  onClick={handleRecruiterSubmit}
                  disabled={loading}
                  style={{
                    width: '100%',
                    background: loading ? 'rgba(147, 51, 234, 0.5)' : `linear-gradient(90deg, ${colors.purple}, ${colors.purpleDark})`,
                    color: 'white',
                    fontWeight: '500',
                    padding: '0.75rem',
                    borderRadius: '0.5rem',
                    border: 'none',
                    cursor: loading ? 'not-allowed' : 'pointer',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    gap: '0.5rem',
                    transition: 'all 0.2s',
                    opacity: loading ? 0.5 : 1
                  }}
                  onMouseEnter={(e) => !loading && (e.target.style.transform = 'translateY(-2px)')}
                  onMouseLeave={(e) => !loading && (e.target.style.transform = 'translateY(0)')}
                >
                  <Send style={{ width: '16px', height: '16px' }} />
                  {loading ? 'Processing...' : 'Evaluate Candidate'}
                </button>
              </div>
            </div>

            {/* Results Panel */}
            <div style={{ 
              borderRadius: '0.75rem', 
              border: `1px solid ${colors.border}`,
              overflow: 'hidden',
              boxShadow: '0 10px 25px rgba(0, 0, 0, 0.1)'
            }}>
              <div style={{ 
                background: `linear-gradient(90deg, ${colors.purple}, ${colors.purpleDark})`,
                padding: '1.5rem',
              }}>
                <h2 style={{ fontSize: '1.25rem', fontWeight: 'bold', color: 'white' }}>Evaluation Results</h2>
              </div>
              
              <div style={{ padding: '1.5rem' }}>
                {recruiterResult ? (
                  <div style={{
                    backgroundColor: colors.cardBg,
                    borderRadius: '0.5rem',
                    padding: '1rem',
                    whiteSpace: 'pre-wrap',
                    fontSize: '0.875rem',
                    lineHeight: '1.5',
                    maxHeight: '400px',
                    overflowY: 'auto'
                  }}>
                    {recruiterResult}
                  </div>
                ) : (
                  <div style={{ textAlign: 'center', paddingY: '3rem', color: '#9ca3af' }}>
                    <Briefcase style={{ width: '48px', height: '48px', margin: '0 auto 1rem', opacity: 0.3 }} />
                    <p>Submit a resume and job description to see evaluation results here</p>
                  </div>
                )}
              </div>
            </div>
          </div>
        ) : (
          // Candidate Interface
          <div style={{ maxWidth: '750px', margin: '0 auto' }}>
            <div style={{ 
              borderRadius: '0.75rem', 
              border: `1px solid ${colors.border}`,
              overflow: 'hidden',
              boxShadow: '0 10px 25px rgba(0, 0, 0, 0.1)'
            }}>
              <div style={{ 
                background: `linear-gradient(90deg, ${colors.purple}, ${colors.purpleDark})`,
                padding: '1.5rem',
              }}>
                <h2 style={{ fontSize: '1.25rem', fontWeight: 'bold', color: 'white' }}>Ask Questions About Opportunities</h2>
              </div>
              
              <div style={{ padding: '1.5rem', display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
                {/* Chat Messages */}
                <div style={{
                  backgroundColor: colors.cardBg,
                  borderRadius: '0.5rem',
                  padding: '1rem',
                  height: '400px',
                  overflowY: 'auto',
                  display: 'flex',
                  flexDirection: 'column',
                  gap: '1rem',
                  border: `1px solid ${colors.border}`
                }}>
                  {candidateMessages.length === 0 ? (
                    <div style={{ textAlign: 'center', color: '#9ca3af', paddingY: '3rem', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center' }}>
                      <User style={{ width: '48px', height: '48px', marginBottom: '1rem', opacity: 0.3 }} />
                      <p>Start a conversation about job opportunities</p>
                    </div>
                  ) : (
                    candidateMessages.map((msg, idx) => (
                      <div key={idx} style={{ display: 'flex', justifyContent: msg.type === 'user' ? 'flex-end' : 'flex-start' }}>
                        <div style={{
                          maxWidth: '280px',
                          borderRadius: '0.5rem',
                          padding: '0.5rem 1rem',
                          backgroundColor: msg.type === 'user' 
                            ? `linear-gradient(90deg, ${colors.purple}, ${colors.purpleDark})` 
                            : colors.border,
                          color: msg.type === 'user' ? 'white' : colors.text,
                          fontSize: '0.875rem',
                          wordWrap: 'break-word'
                        }}>
                          <p>{msg.text}</p>
                        </div>
                      </div>
                    ))
                  )}
                  {loading && (
                    <div style={{ display: 'flex', justifyContent: 'flex-start' }}>
                      <div style={{ backgroundColor: colors.border, borderRadius: '0.5rem', padding: '0.5rem 1rem' }}>
                        <div style={{ display: 'flex', gap: '0.5rem' }}>
                          <div style={{ width: '8px', height: '8px', backgroundColor: colors.purple, borderRadius: '50%', animation: 'bounce 1.4s infinite' }}></div>
                          <div style={{ width: '8px', height: '8px', backgroundColor: colors.purple, borderRadius: '50%', animation: 'bounce 1.4s infinite 0.1s' }}></div>
                          <div style={{ width: '8px', height: '8px', backgroundColor: colors.purple, borderRadius: '50%', animation: 'bounce 1.4s infinite 0.2s' }}></div>
                        </div>
                      </div>
                    </div>
                  )}
                </div>

                {/* Input */}
                <div style={{ display: 'flex', gap: '0.75rem' }}>
                  <input
                    type="text"
                    value={candidateQuery}
                    onChange={(e) => setCandidateQuery(e.target.value)}
                    onKeyPress={(e) => handleKeyPress(e, handleCandidateSubmit)}
                    placeholder="Ask a question..."
                    disabled={loading}
                    style={{
                      flex: 1,
                      padding: '0.75rem 1rem',
                      borderRadius: '0.5rem',
                      border: `1px solid ${colors.border}`,
                      backgroundColor: colors.inputBg,
                      color: colors.text,
                      fontFamily: 'inherit',
                      outline: 'none',
                      opacity: loading ? 0.5 : 1,
                      transition: 'all 0.2s'
                    }}
                    onFocus={(e) => e.target.style.boxShadow = `0 0 0 3px rgba(147, 51, 234, 0.1)`}
                    onBlur={(e) => e.target.style.boxShadow = 'none'}
                  />
                  <button
                    onClick={handleCandidateSubmit}
                    disabled={loading || !candidateQuery.trim()}
                    style={{
                      background: (loading || !candidateQuery.trim()) ? 'rgba(147, 51, 234, 0.5)' : `linear-gradient(90deg, ${colors.purple}, ${colors.purpleDark})`,
                      color: 'white',
                      padding: '0.75rem 1rem',
                      borderRadius: '0.5rem',
                      border: 'none',
                      cursor: (loading || !candidateQuery.trim()) ? 'not-allowed' : 'pointer',
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'center',
                      gap: '0.5rem',
                      transition: 'all 0.2s',
                      opacity: (loading || !candidateQuery.trim()) ? 0.5 : 1
                    }}
                    onMouseEnter={(e) => !loading && candidateQuery.trim() && (e.target.style.transform = 'translateY(-2px)')}
                    onMouseLeave={(e) => !loading && candidateQuery.trim() && (e.target.style.transform = 'translateY(0)')}
                  >
                    <Send style={{ width: '16px', height: '16px' }} />
                  </button>
                </div>
              </div>
            </div>
          </div>
        )}
      </main>

      <style>{`
        @keyframes bounce {
          0%, 80%, 100% { opacity: 0.5; transform: translateY(0); }
          40% { opacity: 1; transform: translateY(-8px); }
        }
      `}</style>
    </div>
  );
}