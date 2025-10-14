# 🤖 Agentic Recruiter AI

A sophisticated multi-agent recruitment system that automates candidate screening, job matching, and personalized outreach using LangGraph, FastAPI, and local LLMs.

## ✨ Features

### 👔 Recruiter Interface
- **Resume Upload**: Support for PDF resume processing
- **Job Description Analysis**: Intelligent parsing of job requirements
- **Candidate Matching**: AI-powered matching algorithm with detailed scoring
- **Automated Email Generation**: Creates personalized outreach emails
- **Database Logging**: Tracks all candidate interactions and analyses

### 👤 Candidate Interface
- **Q&A System**: Ask questions about job opportunities
- **Real-time Responses**: Get instant answers powered by local LLMs
- **Job Context**: Candidate agent fetches latest job descriptions for informed responses
- **Conversational**: Natural language interaction with the recruitment system

### 🎨 User Experience
- **Responsive Design**: Works seamlessly on desktop and mobile
- **Dark/Light Mode**: Purple and black themed dark mode with smooth transitions
- **Role Toggle**: Easy switching between Recruiter and Candidate modes
- **Real-time Feedback**: Loading indicators and status updates
- **Professional UI**: Clean, modern interface built with React

---

## 🏗️ Architecture

### Multi-Agent System

The system uses **LangGraph** to orchestrate multiple specialized agents:

1. **Resume Agent** - Extracts and parses resume data (name, skills, experience, education)
2. **JD Agent** - Analyzes job descriptions to identify key requirements
3. **Matching Agent** - Calculates compatibility scores between candidates and positions
4. **Email Agent** - Generates personalized outreach emails
5. **Database Agent** - Manages SQLite database for candidate and job tracking
6. **Candidate Agent** - Handles Q&A interactions with candidates about opportunities

### Workflow

```
Resume Upload & JD Input
        ↓
[Resume Processing] → Extract candidate data
        ↓
[JD Processing] → Analyze job requirements
        ↓
[Matching] → Calculate match score (0-100%)
        ↓
[Email Generation] → Create personalized message
        ↓
[Database Logging] → Store all information
        ↓
Results & Feedback
```

---

## 🛠️ Tech Stack

### Backend
- **FastAPI** - High-performance Python web framework
- **LangGraph** - Agentic workflow orchestration
- **LangChain** - LLM integration and prompt management
- **Ollama** - Local LLM inference (supports Llama 2, Mistral, etc.)
- **SQLite** - Lightweight database for candidate and job storage
- **Pydantic** - Data validation and serialization
- **Python-dotenv** - Environment variable management

### Frontend
- **React** - Modern UI framework
- **Lucide React** - Beautiful icon library
- **Inline Styling** - No external CSS dependencies
- **JavaScript ES6+** - Modern JavaScript features

---

## 📋 Prerequisites

- **Python 3.8+**
- **Node.js 14+** and npm
- **Ollama** - Download from https://ollama.ai
- **A local LLM** - Run `ollama pull llama2` or `ollama pull mistral`

---

## 🚀 Installation

### 1. Clone the Repository

```bash
git clone https://github.com/yourusername/agentic-recruiter-ai.git
cd agentic-recruiter-ai
```

### 2. Backend Setup

#### Create Virtual Environment
```bash
python -m venv venv
source venv/Scripts/activate  # On Windows
# or
source venv/bin/activate  # On macOS/Linux
```

#### Install Dependencies
```bash
cd backend
pip install -r requirements.txt
```

#### Create .env File
```bash
# backend/.env
OLLAMA_BASE_URL=http://localhost:11434
MODEL_NAME=llama2  # or mistral, neural-chat, etc.
DATABASE_PATH=recruitment_pipeline.db
```

#### Start Ollama (in another terminal)
```bash
ollama serve
```

#### Run Backend
```bash
python main.py
```

Backend will be available at `http://localhost:8000`

### 3. Frontend Setup

```bash
cd frontend
npm install
npm start
```

Frontend will open at `http://localhost:3000`

---

## 📖 Usage Guide

### For Recruiters

1. **Navigate to Recruiter Tab** - Click the "Recruiter" button in the role toggle
2. **Upload Resume** - Select a PDF file of the candidate's resume
3. **Paste Job Description** - Copy and paste the job description into the text area
4. **Click Evaluate Candidate** - The system will process and analyze
5. **Review Results** - Check match score, reasoning, and candidate information

**Example Workflow:**
```
1. Upload: software_engineer_resume.pdf
2. Job Description: Senior Python Developer role requiring 5+ years experience
3. System Output: 82% match with detailed analysis
4. Email Status: Automatically generated personalized outreach email
```

### For Candidates

1. **Navigate to Candidate Tab** - Click the "Candidate" button in the role toggle
2. **Ask Questions** - Type questions about job opportunities
3. **Get Responses** - The AI agent provides informed answers based on current job postings
4. **Continue Conversation** - Ask follow-up questions for more details

**Example Questions:**
- "What is the salary for the data analyst position?"
- "What skills are required for the backend developer role?"
- "Tell me about the benefits package"
- "What is the team size?"

---

## 🗄️ Database Schema

### Candidates Table
```sql
- candidate_id (Primary Key)
- candidate_name
- email
- skills
- experience_years
- education
- raw_resume_text
- created_at
```

### Jobs Table
```sql
- job_id (Primary Key)
- job_title
- job_description
- required_skills
- experience_level
- created_at
```

### Resume Analysis Table
```sql
- analysis_id (Primary Key)
- candidate_id (Foreign Key)
- job_id (Foreign Key)
- match_score
- reasoning
- strengths
- weaknesses
- created_at
```

### Email Communications Table
```sql
- email_id (Primary Key)
- candidate_id (Foreign Key)
- recipient_email
- subject
- email_body
- email_status
- sent_date
```

---

## 🔧 API Endpoints

### Recruiter Pipeline
```
POST /chat
```
Processes a candidate through the complete evaluation pipeline.

**Request:**
```json
{
  "resume_file": "file.pdf",
  "jd_text": "Job description text..."
}
```

**Response:**
```json
{
  "success": true,
  "response": "Evaluation results...",
  "candidate_id": 123
}
```

### Candidate Q&A
```
POST /ask
```
Answers candidate questions about job opportunities.

**Request:**
```json
{
  "query": "What is the salary for the data analyst position?"
}
```

**Response:**
```json
{
  "response": "Answer about the position...",
  "job_context": "Latest job description fetched from database"
}
```

### Health Check
```
GET /
```

**Response:**
```json
{
  "service": "Agentic Recruiter AI",
  "version": "4.0.0"
}
```

---

## 🎨 Theme Customization

The app uses a purple and black color scheme. To customize:

1. Open `frontend/src/RecruiterApp.jsx` (or `App.js`)
2. Locate the `colors` object:
```javascript
const colors = {
  purple: '#9333ea',      // Change purple
  purpleDark: '#7e22ce',  // Change dark purple
  // ... other colors
}
```
3. Modify hex values to your preferred colors
4. Save and refresh the app

---

## 🔒 Environment Variables

Create `.env` files in both backend and frontend directories:

### Backend (.env)
```
OLLAMA_BASE_URL=http://localhost:11434
MODEL_NAME=llama2
DATABASE_PATH=recruitment_pipeline.db
LOG_LEVEL=INFO
```

### Frontend (.env) - Optional
```
REACT_APP_API_URL=http://localhost:8000
REACT_APP_ENVIRONMENT=development
```

---

## 📊 Performance Tips

1. **Use Mistral or Neural-Chat** for faster responses:
   ```bash
   ollama pull mistral
   ```

2. **Increase Ollama context window** for better understanding:
   ```bash
   ollama run mistral --ctx 4096
   ```

3. **Run backend and Ollama on GPU** if available for 10x+ speedup

4. **Cache job descriptions** to reduce processing time

---

## 🐛 Troubleshooting

### Backend Issues

**"Connection refused on 11434"**
- Make sure Ollama is running: `ollama serve`
- Check Ollama is accessible: `curl http://localhost:11434/api/tags`

**"Module not found"**
- Activate virtual environment: `source venv/bin/activate`
- Install requirements: `pip install -r requirements.txt`

**Database locked error**
- Close other instances accessing the database
- Delete `.db-wal` and `.db-shm` files

### Frontend Issues

**Styling not appearing**
- Clear browser cache (Ctrl+Shift+Delete)
- Restart dev server: `npm start`

**API calls fail**
- Verify backend is running on port 8000
- Check CORS is enabled (it is by default)
- Open browser console (F12) for detailed errors

**React hooks warnings**
- These are normal in development
- Build for production: `npm run build`

---

## 🚀 Deployment

### Deploy Backend (Heroku/Railway)

```bash
# Create Procfile
echo "web: uvicorn main:app --host 0.0.0.0 --port \$PORT" > Procfile

# Deploy
git push heroku main
```

### Deploy Frontend (Vercel/Netlify)

```bash
# Build frontend
cd frontend
npm run build

# Deploy with Vercel
vercel --prod
```

---

## 📝 Example Resume Analysis Output

```
CANDIDATE EVALUATION COMPLETE
 Candidate: John Smith
 Position: Senior Data Analyst
 Match Score: 87%
 Reasoning: Strong Python and SQL skills with 6 years experience. 
 Good match for the role but lacks some specific tools mentioned.
 Email Status: Sent

Key Matches:
✓ Python expertise (required)
✓ SQL database experience (required)
✓ 5+ years experience (required)
✗ Tableau (preferred)
⚠ Statistical modeling (preferred but intermediate level)

Recommendation: STRONG CANDIDATE - Highly recommended for interview
```

---

## 🤝 Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

---

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

---

## 👨‍💻 Author

**Agentic Recruiter AI** - Developed as a demonstration of LangGraph multi-agent systems.

---

## 🙏 Acknowledgments

- **LangGraph** - For the powerful agentic framework
- **FastAPI** - For the excellent web framework
- **Ollama** - For making local LLMs accessible
- **React Community** - For the amazing JavaScript framework

---

## 📞 Support

For issues, questions, or suggestions:

1. Check existing GitHub Issues
2. Create a new Issue with detailed description
3. Include error messages and steps to reproduce
4. Attach relevant logs or screenshots

---

## 🎯 Roadmap

- [ ] Support for resume files beyond PDF (DOCX, TXT)
- [ ] Advanced candidate filtering and sorting
- [ ] Batch candidate processing
- [ ] Calendar integration for interview scheduling
- [ ] Email integration for direct outreach
- [ ] Analytics dashboard for recruitment metrics
- [ ] Multi-language support
- [ ] Resume quality scoring
- [ ] Skill gap analysis
- [ ] Salary prediction based on market data

---

**Happy Recruiting! 🚀**