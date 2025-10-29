"""
Pydantic schemas for the Code Review System API
"""
from pydantic import BaseModel
from typing import List, Dict, Any, Optional


class CodeReviewRequest(BaseModel):
    """Request schema for code review"""
    code: str
    language: str = "python"


class Issue(BaseModel):
    """Schema for code issues"""
    type: str
    severity: str
    line: Optional[int] = None
    message: str
    suggestion: Optional[str] = None


class Optimization(BaseModel):
    """Schema for code optimizations"""
    type: str
    description: str
    before: Optional[str] = None
    after: Optional[str] = None


class Summary(BaseModel):
    """Schema for review summary"""
    overall_quality: str
    maintainability: str
    performance: str
    security: str
    recommendations: List[str]


class CodeReviewResponse(BaseModel):
    """Response schema for code review"""
    success: bool
    language: str
    issues: List[Issue]
    optimizations: List[Optimization]
    summary: Summary
    metadata: Optional[Dict[str, Any]] = None


class HealthResponse(BaseModel):
    """Health check response schema"""
    status: str
    version: str


# Legacy schema for backward compatibility
class CodeRequest(BaseModel):
    code: str
