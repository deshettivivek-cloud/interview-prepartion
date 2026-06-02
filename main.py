from dotenv import load_dotenv
# Load environment variables from .env first
load_dotenv()

from fastapi import FastAPI, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import PyPDF2
import io

from bedrock import (
    generate_question,
    evaluate_answer,
    parse_resume,
    parse_job_description,
    generate_question_with_context,
    generate_interview_summary,
)

app = FastAPI(title="Interview Agent API")

# Add CORS middleware allowing all origins
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------------------------------------------------------------------
# Global session storage  –  keyed by session_id
# ---------------------------------------------------------------------------
sessions: Dict[str, Dict[str, Any]] = {}


# ---------------------------------------------------------------------------
# Request / response models
# ---------------------------------------------------------------------------

class GenerateQuestionRequest(BaseModel):
    domain: str
    question_number: int


class EvaluateAnswerRequest(BaseModel):
    domain: str
    question: str
    student_answer: str


class FinalReportRequest(BaseModel):
    scores: List[int]
    domain: str


class TextPayload(BaseModel):
    text: str


class MatchResumeJDRequest(BaseModel):
    resume_data: dict
    jd_data: dict


class GenerateQuestionSmartRequest(BaseModel):
    domain: str
    question_number: int
    difficulty: str
    resume_data: Optional[dict] = None
    jd_data: Optional[dict] = None
    asked_questions: Optional[List[str]] = None


class EvaluateAnswerDetailedRequest(BaseModel):
    domain: str
    question: str
    student_answer: str
    difficulty: Optional[str] = "Medium"
    session_id: Optional[str] = None


class GenerateSummaryRequest(BaseModel):
    domain: str
    questions: List[str]
    answers: List[str]
    scores: List[int]
    feedbacks: List[str]
    session_id: Optional[str] = None


class GoogleAuthRequest(BaseModel):
    code: str


# ---------------------------------------------------------------------------
# Original routes (kept for backward compatibility)
# ---------------------------------------------------------------------------

@app.get("/")
def root():
    return {"status": "Interview Agent API running"}


@app.post("/generate-question")
def generate_question_route(request: GenerateQuestionRequest):
    result = generate_question(request.domain, request.question_number)
    return {"question": result["question"]}


@app.post("/evaluate-answer")
def evaluate_answer_route(request: EvaluateAnswerRequest):
    result = evaluate_answer(request.domain, request.question, request.student_answer)
    return {
        "score": result["score"],
        "feedback": result["feedback"],
        "ideal_answer": result["ideal_answer"],
    }


@app.post("/final-report")
def final_report_route(request: FinalReportRequest):
    if not request.scores:
        return {"average_score": 0.0, "performance": "Needs Practice", "total_questions": 0}

    average_score = sum(request.scores) / len(request.scores)

    if average_score >= 7:
        performance = "Strong"
    elif average_score >= 4:
        performance = "Average"
    else:
        performance = "Needs Practice"

    return {
        "average_score": round(average_score, 2),
        "performance": performance,
        "total_questions": len(request.scores),
    }


# ---------------------------------------------------------------------------
# New routes
# ---------------------------------------------------------------------------

@app.post("/parse-resume")
async def parse_resume_route(
    file: Optional[UploadFile] = File(None),
    text: Optional[str] = Form(None),
):
    """Accept multipart form with file upload OR form field text."""
    try:
        resume_text = ""

        if file is not None:
            raw = await file.read()
            if file.filename and file.filename.lower().endswith(".pdf"):
                reader = PyPDF2.PdfReader(io.BytesIO(raw))
                for page in reader.pages:
                    page_text = page.extract_text()
                    if page_text:
                        resume_text += page_text + "\n"
            else:
                resume_text = raw.decode("utf-8", errors="replace")
        elif text:
            resume_text = text
        else:
            return {"error": "No resume text or file provided."}

        result = parse_resume(resume_text)
        return result

    except Exception as e:
        return {"error": f"Failed to parse resume: {str(e)}"}


@app.post("/parse-jd")
def parse_jd_route(payload: TextPayload):
    """Accept JSON with text field for job description."""
    try:
        result = parse_job_description(payload.text)
        return result
    except Exception as e:
        return {"error": f"Failed to parse JD: {str(e)}"}


@app.post("/match-resume-jd")
def match_resume_jd_route(request: MatchResumeJDRequest):
    """Compare resume skills against JD requirements and return match info."""
    try:
        resume_skills = set(s.lower().strip() for s in request.resume_data.get("skills", []))
        jd_skills = set(s.lower().strip() for s in request.jd_data.get("required_skills", []))

        if jd_skills:
            matched = resume_skills & jd_skills
            missing = jd_skills - resume_skills
            match_score = round(len(matched) / len(jd_skills) * 100, 1)
        else:
            matched = set()
            missing = set()
            match_score = 0.0

        return {
            "match_score": match_score,
            "matched_skills": sorted(matched),
            "missing_skills": sorted(missing),
            "focus_areas": sorted(missing)[:5],
        }

    except Exception as e:
        return {"error": f"Failed to match: {str(e)}"}


@app.post("/generate-question-smart")
def generate_question_smart_route(request: GenerateQuestionSmartRequest):
    """Context-aware question generation using resume & JD data."""
    try:
        result = generate_question_with_context(
            domain=request.domain,
            question_number=request.question_number,
            difficulty=request.difficulty,
            resume_data=request.resume_data,
            jd_data=request.jd_data,
            asked_questions=request.asked_questions,
        )
        return {
            "question": result["question"],
            "difficulty": result["difficulty"],
            "topic": result["topic"],
        }
    except Exception as e:
        return {"question": f"Error: {str(e)}", "difficulty": request.difficulty, "topic": request.domain}


@app.post("/evaluate-answer-detailed")
def evaluate_answer_detailed_route(request: EvaluateAnswerDetailedRequest):
    """Evaluate answer with full context (resume + JD from session)."""
    try:
        # Fetch context from session if available
        resume_data = None
        jd_data = None
        if request.session_id and request.session_id in sessions:
            sess = sessions[request.session_id]
            resume_data = sess.get("resume_data")
            jd_data = sess.get("jd_data")

        # Use the core evaluate_answer function
        result = evaluate_answer(request.domain, request.question, request.student_answer)
        return {
            "score": result["score"],
            "feedback": result["feedback"],
            "ideal_answer": result["ideal_answer"],
        }

    except Exception as e:
        return {
            "score": 0,
            "feedback": f"Error: {str(e)}",
            "ideal_answer": "Could not generate ideal answer.",
        }


@app.post("/generate-summary")
def generate_summary_route(request: GenerateSummaryRequest):
    """Generate comprehensive interview summary."""
    try:
        resume_data = None
        jd_data = None
        if request.session_id and request.session_id in sessions:
            sess = sessions[request.session_id]
            resume_data = sess.get("resume_data")
            jd_data = sess.get("jd_data")

        result = generate_interview_summary(
            domain=request.domain,
            questions=request.questions,
            answers=request.answers,
            scores=request.scores,
            feedbacks=request.feedbacks,
            resume_data=resume_data,
            jd_data=jd_data,
        )
        return result

    except Exception as e:
        return {
            "strengths": [],
            "improvements": [],
            "study_plan": "Error",
            "hiring_recommendation": "Unable to determine",
            "summary": f"Error: {str(e)}",
        }


@app.post("/auth/google")
def auth_google_route(request: GoogleAuthRequest):
    """Exchange authorization code for Google user details."""
    import os
    import requests
    
    client_id = os.environ.get("GOOGLE_CLIENT_ID")
    client_secret = os.environ.get("GOOGLE_CLIENT_SECRET")
    
    if not client_id or not client_secret:
        return {"error": "Google OAuth credentials not configured"}
        
    try:
        # Step 1: Exchange code for access token
        token_url = "https://oauth2.googleapis.com/token"
        payload = {
            "client_id": client_id,
            "client_secret": client_secret,
            "code": request.code,
            "redirect_uri": "http://localhost:8501",
            "grant_type": "authorization_code"
        }
        res = requests.post(token_url, data=payload, timeout=10)
        res.raise_for_status()
        tokens = res.json()
        access_token = tokens.get("access_token")
        
        # Step 2: Retrieve user info using access token
        userinfo_url = "https://www.googleapis.com/oauth2/v3/userinfo"
        headers = {"Authorization": f"Bearer {access_token}"}
        res2 = requests.get(userinfo_url, headers=headers, timeout=10)
        res2.raise_for_status()
        user_info = res2.json()
        
        return user_info
        
    except Exception as e:
        return {"error": f"Failed to authenticate: {str(e)}"}


@app.get("/auth/config")
def auth_config_route():
    """Retrieve Google OAuth enablement status and client ID."""
    import os
    client_id = os.environ.get("GOOGLE_CLIENT_ID", "")
    client_secret = os.environ.get("GOOGLE_SECRET_ACCESS_KEY", "")  # Or GOOGLE_CLIENT_SECRET
    # We will check GOOGLE_CLIENT_ID and AWS secret access key as a generic config check
    # Let's check GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET
    google_client_secret = os.environ.get("GOOGLE_CLIENT_SECRET", "")
    enabled = bool(client_id and google_client_secret)
    return {"google_enabled": enabled, "client_id": client_id}


# ---------------------------------------------------------------------------
# Session helpers (store / retrieve resume & JD per session)
# ---------------------------------------------------------------------------

@app.post("/session/store")
def store_session_data(session_id: str, data: dict):
    """Store resume_data and jd_data in a global session dict."""
    if session_id not in sessions:
        sessions[session_id] = {}
    sessions[session_id].update(data)
    return {"status": "stored", "session_id": session_id}


@app.get("/session/{session_id}")
def get_session_data(session_id: str):
    """Retrieve session data."""
    return sessions.get(session_id, {})


# ---------------------------------------------------------------------------
# Speech-to-Text Endpoints
# ---------------------------------------------------------------------------

@app.post("/transcribe-audio")
async def transcribe_audio_route(file: UploadFile = File(...)):
    """Transcribe uploaded audio file using Deepgram API."""
    import os
    import requests
    try:
        api_key = os.environ.get("DEEPGRAM_API_KEY") or os.environ.get("ASSEMBLYAI_API_KEY")
        if not api_key:
            return {"error": "Deepgram API key not configured"}
            
        url = "https://api.deepgram.com/v1/listen?model=nova-2&smart_format=true"
        headers = {
            "Authorization": f"Token {api_key}",
            "Content-Type": file.content_type or "audio/wav"
        }
        
        audio_data = await file.read()
        res = requests.post(url, headers=headers, data=audio_data, timeout=30)
        
        if res.status_code == 200:
            res_json = res.json()
            try:
                transcript = res_json['results']['channels'][0]['alternatives'][0]['transcript']
                return {"transcript": transcript}
            except KeyError:
                return {"error": "Unexpected Deepgram response format", "details": res_json}
        else:
            return {"error": f"Deepgram failed with code {res.status_code}: {res.text}"}
            
    except Exception as e:
        return {"error": f"Failed to transcribe: {str(e)}"}


@app.post("/session/{session_id}/transcript/{q_num}")
def store_question_transcript(session_id: str, q_num: int, payload: TextPayload):
    """Store transcript for a session and question number."""
    if session_id not in sessions:
        sessions[session_id] = {}
    if "transcripts" not in sessions[session_id]:
        sessions[session_id]["transcripts"] = {}
    sessions[session_id]["transcripts"][str(q_num)] = payload.text
    return {"status": "success"}


@app.get("/session/{session_id}/transcript/{q_num}")
def get_question_transcript(session_id: str, q_num: int):
    """Retrieve transcript for a session and question number."""
    sess = sessions.get(session_id, {})
    transcripts = sess.get("transcripts", {})
    return {"transcript": transcripts.get(str(q_num), "")}


# ---------------------------------------------------------------------------
# Entry-point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
