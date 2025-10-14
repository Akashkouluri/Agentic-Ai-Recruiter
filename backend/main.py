import uvicorn
from dotenv import load_dotenv
from typing import Annotated, Optional, Dict, Any
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing_extensions import TypedDict
from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages
from langchain_core.messages import AIMessage
from agents.resume_agent import ResumeAgent
from agents.jd_agent import JDAgent
from agents.matching_agent import MatchingAgent
from agents.mail_agent import EmailAgent
from agents.database_agent import DatabaseAgent
from agents.jd_database import JDDatabaseAgent 
from agents.candidate_agent import CandidateAgent

load_dotenv()

app = FastAPI(
    title="Agentic Recruiter AI",
    description="Multi-Agent System for Resume Screening and Candidate Interaction",
    version="4.0.0"
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://agentic-ai-recruiter-1.onrender.com"], 
    allow_credentials=True, 
    allow_methods=["*"], 
    allow_headers=["*"],
)

#agents
resume_agent = ResumeAgent()
jd_agent = JDAgent()
matching_agent = MatchingAgent()
email_agent = EmailAgent()
candidate_db_agent = DatabaseAgent(db_path="recruitment_pipeline.db")
jd_db_agent = JDDatabaseAgent(db_path="jobs.db")
candidate_agent = CandidateAgent(jd_db_agent=jd_db_agent)

print("All agents initialized successfully")

class RecruiterState(TypedDict):
    messages: Annotated[list, add_messages]
    resume_bytes: bytes
    jd_text: str
    resume_data: Dict
    resume_text: str
    jd_data: Dict
    match_result: Dict
    email_result: Dict
    candidate_id: int
    job_id: int

def resume_processing_node(state: RecruiterState) -> Dict:
    print("\n[RECRUITER FLOW] 1/5: Processing Resume...")
    resume_data = resume_agent.extract_resume_data(state["resume_bytes"])
    if "error" in resume_data:
        raise ValueError(f"Failed to process resume: {resume_data['error']}")
    candidate_id = candidate_db_agent.add_candidate(resume_data)
    return {"resume_data": resume_data, "candidate_id": candidate_id, "resume_text": resume_data.get("raw_text", "")}

def jd_processing_node(state: RecruiterState) -> Dict:
    print("\n[RECRUITER FLOW] 2/5: Analyzing and Storing Job Description...")
    jd_data = jd_agent.analyze_jd(state["jd_text"])
    job_id = candidate_db_agent.add_or_get_job(state["jd_text"], jd_data)
    return {"jd_data": jd_data, "job_id": job_id}

def matching_node(state: RecruiterState) -> Dict:
    print("\n[RECRUITER FLOW] 3/5: Matching Candidate...")
    match_result = matching_agent.calculate_match(
        resume_data=state["resume_data"], 
        jd_data=state["jd_data"], 
        resume_text=state["resume_text"], 
        jd_text=state["jd_text"]
    )
    return {"match_result": match_result}

def email_outreach_node(state: RecruiterState) -> Dict:
    print("\n[RECRUITER FLOW] 4/5: Generating Email...")
    email_result = email_agent.send_outreach(
        candidate_data=state["resume_data"], 
        jd_data=state["jd_data"], 
        match_result=state["match_result"]
    )
    return {"email_result": email_result}

def database_logging_node(state: RecruiterState) -> Dict:
    print("\n[RECRUITER FLOW] 5/5: Logging to Candidate Database...")
    try:
        
        analysis_data = {**state["match_result"]}
        candidate_db_agent.add_resume_analysis(
            state["candidate_id"], 
            state["job_id"], 
            analysis_data
        )
        
        
        email_data = {
            "recipient_email": state["resume_data"].get("email", ""),
            "subject": f"Opportunity: {state['jd_data'].get('job_title')}",
            "email_body": state["email_result"].get("email_body", ""),
            "email_status": "sent" if state["email_result"].get("email_sent") else "draft",
            "notes": state["email_result"].get("notes", "")
        }
        candidate_db_agent.log_email_communication(state["candidate_id"], email_data)
        
        summary = generate_recruiter_summary(state)
        return {"messages": [AIMessage(content=summary)]}
    except Exception as e:
        logger_msg = f"Error logging to database: {str(e)}"
        print(f"{logger_msg}")
        
        summary = generate_recruiter_summary(state) + f"\n\nNote: {logger_msg}"
        return {"messages": [AIMessage(content=summary)]}

workflow = StateGraph(RecruiterState)
workflow.add_node("resume_processing", resume_processing_node)
workflow.add_node("jd_processing", jd_processing_node)
workflow.add_node("matching", matching_node)
workflow.add_node("email_outreach", email_outreach_node)
workflow.add_node("database_logging", database_logging_node)
workflow.set_entry_point("resume_processing")
workflow.add_edge("resume_processing", "jd_processing")
workflow.add_edge("jd_processing", "matching")
workflow.add_edge("matching", "email_outreach")
workflow.add_edge("email_outreach", "database_logging")
workflow.add_edge("database_logging", END)
recruiter_graph = workflow.compile()
print("✓ Recruiter workflow compiled")

class AskRequest(BaseModel):
    query: str = Field(..., min_length=2, description="The user's question for the AI assistant.")

@app.post("/ask", summary="Ask the AI Assistant a Question")
async def ask_assistant(request: AskRequest):
    """
    Handles questions from candidates. The CandidateAgent will automatically
    fetch the latest job description from the database to provide context.
    """
    print(f"\n[CANDIDATE Q&A] Received query: '{request.query}'")
    response = candidate_agent.answer_query(request.query)
    return response

@app.post("/chat", summary="Process a Candidate via the Recruiter Pipeline")
async def recruiter_pipeline(resume_file: UploadFile = File(...), jd_text: str = Form(...)):
    """Processes a candidate's resume against a job description."""
    try:
        print(f"\n{'='*50}\n New Recruiter Request Received\n{'='*50}")
        resume_bytes = await resume_file.read()
        initial_state = {"messages": [], "resume_bytes": resume_bytes, "jd_text": jd_text}
        result = recruiter_graph.invoke(initial_state)
        final_message = result["messages"][-1].content
        print(f"\n{'='*50}\nRecruiter Request Completed\n{'='*50}\n")
        return {"success": True, "response": final_message, "candidate_id": result.get("candidate_id")}
    except Exception as e:
        print(f"Error in recruiter pipeline: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/")
def root(): 
    return {"service": "Agentic Recruiter AI", "version": "4.0.0"}

def generate_recruiter_summary(state: Dict) -> str:
    """Generates the final summary for the recruiter flow."""
    return f"""CANDIDATE EVALUATION COMPLETE
 Candidate: {state['resume_data'].get('candidate_name', 'N/A')}
 Position: {state['jd_data'].get('job_title', 'N/A')}
 Match Score: {state['match_result'].get('match_score', 0)}%
 Reasoning: {state['match_result'].get('reasoning', 'N/A')}
 Email Status: {'Sent' if state['email_result'].get('email_sent') else 'Not Sent'}
 Evaluation logged for Candidate ID: {state['candidate_id']}"""

if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
