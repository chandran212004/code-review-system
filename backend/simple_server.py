#!/usr/bin/env python3
"""
Simple FastAPI server using SimpleGroqReviewer
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from app.simple_groq_review import SimpleGroqReviewer
from app.config import settings
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(title="AI Code Review System - Simple")

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize reviewer
reviewer = SimpleGroqReviewer()

class CodeReviewRequest(BaseModel):
    code: str
    language: str = "python"

@app.get("/")
async def root():
    return {"message": "Simple AI Code Review System", "status": "working"}

@app.get("/api/health")
async def health():
    print("🚀 SIMPLE SERVER: Health check called!")
    return {"status": "healthy", "groq_configured": bool(settings.GROQ_API_KEY)}

@app.post("/api/review")
async def review_code(request: CodeReviewRequest):
    print(f"🚀 SIMPLE SERVER: Review request for {request.language}")
    print(f"🚀 Code length: {len(request.code)} characters")
    
    try:
        # Call the working SimpleGroqReviewer
        results = reviewer.review_code(request.code, request.language)
        print(f"🚀 Review completed: {len(results.get('issues', []))} issues found")
        
        return {
            "success": True,
            "language": request.language,
            "issues": results.get("issues", []),
            "optimizations": results.get("optimizations", []),
            "summary": results.get("summary", {})
        }
        
    except Exception as e:
        print(f"❌ Review failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Review failed: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    print("🚀 Starting Simple AI Code Review Server...")
    uvicorn.run("simple_server:app", host="127.0.0.1", port=8001, reload=True)
