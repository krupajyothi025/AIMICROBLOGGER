import os
from typing import List
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from dotenv import load_dotenv
from google import genai
from google.genai import types
from fastapi.middleware.cors import CORSMiddleware

# Load environment variables
load_dotenv()

# Check for API key
api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    # Fallback to GOOGLE_API_KEY
    api_key = os.getenv("GOOGLE_API_KEY")
    if api_key:
        os.environ["GEMINI_API_KEY"] = api_key

# Initialize genai client
client = None
try:
    if os.getenv("GEMINI_API_KEY"):
        client = genai.Client()
    else:
        print("Warning: GEMINI_API_KEY not found in environment. Gemini client initialization deferred.")
except Exception as e:
    print(f"Warning: Failed to initialize Gemini Client: {e}")

app = FastAPI(title="Smart AI Micro-Blogger")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic models for request and response
class GenerateRequest(BaseModel):
    text: str
    tone: str = "Professional"  # Professional, Casual, Tech-Savvy, Humorous

class GenerateResponse(BaseModel):
    linkedin_post: str = Field(description="Formatted LinkedIn post with spacing and hashtags.")
    twitter_thread: List[str] = Field(description="A list of strings, each representing a tweet (<= 280 characters).")

@app.post("/api/generate", response_model=GenerateResponse)
async def generate_posts(request: GenerateRequest):
    global client
    if not client:
        # Retry initialization in case env var was set dynamically or loaded
        try:
            client = genai.Client()
        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Gemini API client is not configured. Please check GEMINI_API_KEY in .env. Error: {e}"
            )
            
    if not request.text.strip():
        raise HTTPException(status_code=400, detail="Input text cannot be empty.")
        
    prompt = f"""
You are an expert social media manager. Refine and transform the following rough thoughts and notes into:
1. A formatted LinkedIn post with engaging hooks, spacing, and appropriate hashtags.
2. A structured X/Twitter thread. Each tweet in the thread must be engaging, flow logically, and be strictly under 280 characters.

Tone of the output: {request.tone}

Rough thoughts/notes:
\"\"\"
{request.text}
\"\"\"
"""

    try:
        # Call Gemini API with structured JSON output
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=GenerateResponse,
                temperature=0.7,
            ),
        )
        
        # Verify and return parsed response
        if response.parsed:
            return response.parsed
        else:
            # Fallback parsing in case response.parsed is None
            import json
            data = json.loads(response.text)
            return GenerateResponse(**data)
            
    except Exception as e:
        print(f"Error calling Gemini API: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to generate posts from Gemini: {str(e)}"
        )

# Make sure static directory exists
os.makedirs("static", exist_ok=True)

# Mount static files (served under /static)
app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/")
async def read_index():
    # If the file does not exist yet, we handle gracefully or let FastAPI raise 404
    if not os.path.exists("static/index.html"):
        return {"status": "Backend running. Frontend is being built."}
    return FileResponse("static/index.html")
