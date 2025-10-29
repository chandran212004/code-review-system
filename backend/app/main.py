"""
FastAPI application - Main entry point
"""
from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from app.config import settings
from app.schemas import (
    CodeReviewRequest,
    CodeReviewResponse,
    HealthResponse,
)
from app.fixed_crewai_integration import CodeReviewer  # Updated import
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="AI-Powered Code Review System",
    description="Multi-agent code review system using CrewAI and LangChain",
    version="1.0.0",
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.get_allowed_origins(),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize the Groq-based reviewer
logger.info("🚀 Initializing Groq-based Code Review System...")
reviewer = CodeReviewer()  # Update instance creation


@app.get("/favicon.ico", include_in_schema=False)
async def favicon():
    """Return empty response for favicon to avoid 404 errors"""
    return Response(status_code=204)


@app.get("/", tags=["Root"])
async def root():
    """Root endpoint"""
    return {
        "message": "AI-Powered Code Review System",
        "version": "1.0.0",
        "endpoints": {
            "health": "/api/health",
            "review": "/api/review",
            "upload": "/api/upload"
        }
    }


@app.get("/api/health", response_model=HealthResponse, tags=["Health"])
async def health_check():
    """Health check endpoint"""
    print("🚀 DEBUG: Health check called - NEW SERVER RUNNING!")
    return HealthResponse(status="healthy", version="1.0.0")

@app.get("/api/test", tags=["Test"])
async def test_endpoint():
    """Test endpoint to verify new server"""
    print("🚀 DEBUG: Test endpoint called - GROQ CREWAI SERVER CONFIRMED!")
    return {
        "message": "GROQ CREWAI SERVER WORKING", 
        "groq_configured": bool(settings.GROQ_API_KEY),
        "crewai_enabled": reviewer.initialized if hasattr(reviewer, 'initialized') else False,
        "system_type": "FixedCrewAIReviewer with Groq",
        "use_crewai": reviewer.use_crewai if hasattr(reviewer, 'use_crewai') else False
    }


@app.post("/api/review", response_model=CodeReviewResponse, tags=["Review"])
async def review_code(request: CodeReviewRequest):
    """
    Review submitted code and return analysis
    
    Args:
        request: CodeReviewRequest with code content
        
    Returns:
        CodeReviewResponse with issues, optimizations, and summary
    """
    try:
        logger.info(f"🚀 NEW API: Received code review request for {request.language}")
        print(f"🚀 DEBUG: Using Groq-based Reviewer for {request.language}")
        
        # Validate code is not empty
        if not request.code.strip():
            raise HTTPException(status_code=400, detail="Code cannot be empty")
        
        # Execute code review
        print(f"🚀 DEBUG: Calling reviewer.review_code...")
        results = reviewer.review_code(
            code=request.code,
            language=request.language
        )
        print(f"🚀 DEBUG: Review completed, got {len(results.get('issues', []))} issues")
        
        logger.info(f"Review completed successfully")
        
        # Return response
        return CodeReviewResponse(
            success=True,
            language=request.language,
            issues=results.get("issues", []),
            optimizations=results.get("optimizations", []),
            summary=results.get("summary", {}),
            metadata=results.get("metadata", {})
        )
        
    except Exception as e:
        logger.error(f"Error during code review: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Review failed: {str(e)}")


@app.post("/api/upload", response_model=CodeReviewResponse, tags=["Review"])
async def upload_code_file(
    file: UploadFile = File(...),
    language: str = "python"
):
    """
    Upload a code file for review
    
    Args:
        file: Uploaded code file
        language: Programming language (optional)
        
    Returns:
        CodeReviewResponse with review results
    """
    try:
        # Read file content
        content = await file.read()
        code = content.decode("utf-8")
        
        # Detect language from filename if not provided
        if file.filename:
            extension = file.filename.split(".")[-1]
            language_map = {
                "py": "python",
                "js": "javascript",
                "ts": "typescript",
                "java": "java",
                "cpp": "cpp",
                "c": "c",
                "go": "go",
                "rs": "rust",
                "rb": "ruby",
                "php": "php",
            }
            language = language_map.get(extension, language)

        logger.info(f"File uploaded: {file.filename} ({language})")
        
        # Execute code review
        results = reviewer.review_code(code=code, language=language)
        
        logger.info(f"Review completed for {file.filename}")
        
        # Return response
        return CodeReviewResponse(
            success=True,
            language=language,
            issues=results.get("issues", []),
            optimizations=results.get("optimizations", []),
            summary=results.get("summary", {}),
            metadata=results.get("metadata", {})
        )
        
    except UnicodeDecodeError:
        raise HTTPException(status_code=400, detail="File must be a valid text file")
    except Exception as e:
        logger.error(f"Error processing uploaded file: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")


@app.get("/api/supported-languages", tags=["Info"])
async def get_supported_languages():
    """Get list of supported programming languages"""
    return {
        "languages": [
            {"code": "python", "name": "Python"},
            {"code": "javascript", "name": "JavaScript"},
            {"code": "typescript", "name": "TypeScript"},
            {"code": "java", "name": "Java"},
            {"code": "cpp", "name": "C++"},
            {"code": "c", "name": "C"},
            {"code": "go", "name": "Go"},
            {"code": "rust", "name": "Rust"},
            {"code": "ruby", "name": "Ruby"},
            {"code": "php", "name": "PHP"},
            {"code": "csharp", "name": "C#"},
            {"code": "swift", "name": "Swift"},
            {"code": "kotlin", "name": "Kotlin"},
        ]
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.API_HOST,
        port=settings.API_PORT,
        reload=True
    )
