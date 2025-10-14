import React, { useState } from 'react';

const API_URL = "https://agentic-ai-backend.onrender.com/upload";

function CandidateChat() {
  const [query, setQuery] = useState("");
  const [chatHistory, setChatHistory] = useState([]);
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (event) => {
    event.preventDefault();
    if (!query.trim()) return;

    const newHistory = [...chatHistory, { sender: 'user', text: query }];
    setChatHistory(newHistory);
    setQuery("");
    setLoading(true);

    try {
      const response = await fetch(`${API_URL}/ask`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ query }),
      });
      
      if (!response.ok) {
         const errData = await response.json();
         throw new Error(errData.detail || "Failed to get a response.");
      }

      const data = await response.json();
      setChatHistory([...newHistory, { sender: 'ai', text: data.response }]);
    } catch (err) {
      setChatHistory([...newHistory, { sender: 'ai', text: `Error: ${err.message}` }]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="panel">
      <h2>Candidate Q&A</h2>
      <div className="chat-window">
        {chatHistory.map((msg, index) => (
          <div key={index} className={`chat-message ${msg.sender}-message`}>
            {msg.text}
          </div>
        ))}
        {loading && <div className="chat-message ai-message">Thinking...</div>}
      </div>
      <form onSubmit={handleSubmit}>
        <input
          type="text"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          placeholder="Ask a question about the job..."
          disabled={loading}
        />
        <button type="submit" disabled={loading}>Send</button>
      </form>
    </div>
  );
}

export default CandidateChat;
