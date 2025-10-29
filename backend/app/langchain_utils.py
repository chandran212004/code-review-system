"""
Enhanced LangChain utilities for professional code review
Includes prompt templates, text splitting, and structured output parsing
"""
from langchain.prompts import PromptTemplate, ChatPromptTemplate
from langchain.text_splitter import RecursiveCharacterTextSplitter, Language
from langchain.output_parsers import PydanticOutputParser, OutputFixingParser
from langchain_core.output_parsers import JsonOutputParser
from pydantic import BaseModel, Field, validator
from typing import List, Dict, Any, Optional
import json
import logging
import re

logger = logging.getLogger(__name__)

# ============================================================================
# PYDANTIC MODELS FOR STRUCTURED OUTPUT
# ============================================================================

class CodeIssue(BaseModel):
    """Structured model for code issues"""
    type: str = Field(description="Type: bug|logic|syntax|security|style|performance")
    severity: str = Field(description="Severity: critical|high|medium|low")
    line: Optional[int] = Field(description="Line number where issue occurs", default=None)
    message: str = Field(description="Clear description of the issue")
    suggestion: str = Field(description="Specific actionable fix")
    impact: str = Field(description="Potential consequences if not fixed")
    category: str = Field(description="Category: security|performance|maintainability|reliability")
    
    @validator('severity')
    def validate_severity(cls, v):
        allowed = ['critical', 'high', 'medium', 'low']
        if v.lower() not in allowed:
            return 'medium'
        return v.lower()
    
    @validator('type')
    def validate_type(cls, v):
        allowed = ['bug', 'logic', 'syntax', 'security', 'style', 'performance']
        if v.lower() not in allowed:
            return 'bug'
        return v.lower()

class CodeOptimization(BaseModel):
    """Structured model for optimization suggestions"""
    type: str = Field(description="Type: performance|readability|maintainability|best_practice|design_pattern")
    title: str = Field(description="Concise optimization title")
    description: str = Field(description="Detailed explanation")
    current_code: Optional[str] = Field(description="Current implementation snippet", default="")
    improved_code: Optional[str] = Field(description="Improved implementation snippet", default="")
    benefits: str = Field(description="Specific benefits and improvements")
    effort: str = Field(description="Implementation effort: low|medium|high", default="medium")
    priority: str = Field(description="Priority: high|medium|low", default="medium")
    metrics: Optional[str] = Field(description="Expected improvement metrics", default="")
    
    @validator('priority', 'effort')
    def validate_level(cls, v):
        allowed = ['high', 'medium', 'low']
        if v.lower() not in allowed:
            return 'medium'
        return v.lower()

class ReviewSummary(BaseModel):
    """Comprehensive review summary model"""
    overall_quality: str = Field(description="Overall quality: excellent|good|fair|poor|critical")
    quality_score: int = Field(description="Quality score 1-10", ge=1, le=10)
    maintainability: str = Field(description="Maintainability: excellent|good|fair|poor")
    maintainability_score: int = Field(description="Maintainability score 1-10", ge=1, le=10)
    performance: str = Field(description="Performance: excellent|good|fair|poor")
    performance_score: int = Field(description="Performance score 1-10", ge=1, le=10)
    security: str = Field(description="Security: excellent|good|fair|poor")
    security_score: int = Field(description="Security score 1-10", ge=1, le=10)
    reliability: str = Field(description="Reliability: excellent|good|fair|poor")
    reliability_score: int = Field(description="Reliability score 1-10", ge=1, le=10)
    best_practices_score: int = Field(description="Best practices score 1-10", ge=1, le=10)
    code_complexity: str = Field(description="Complexity: low|medium|high|very_high")
    technical_debt: str = Field(description="Technical debt: low|medium|high|critical")
    test_coverage_needed: str = Field(description="Test coverage needed: yes|no")
    refactoring_needed: str = Field(description="Refactoring needed: yes|no|partial")
    strengths: List[str] = Field(description="List of code strengths")
    weaknesses: List[str] = Field(description="List of code weaknesses")
    recommendations: List[str] = Field(description="Prioritized recommendations")
    priority_actions: List[str] = Field(description="Immediate critical actions")
    code_smells: List[str] = Field(description="Code smells detected", default_factory=list)
    positive_patterns: List[str] = Field(description="Good patterns found", default_factory=list)
    estimated_fix_time: str = Field(description="Time estimate to fix issues")

class CompleteReview(BaseModel):
    """Complete code review structure"""
    issues: List[CodeIssue] = Field(description="List of code issues")
    optimizations: List[CodeOptimization] = Field(description="List of optimizations")
    summary: ReviewSummary = Field(description="Review summary")

class CodeFixSummary(BaseModel):
    """Model for code fix summary"""
    title: str = Field(description="Title of the fix")
    buggy_code: str = Field(description="Original problematic code")
    fixed_code: str = Field(description="Corrected implementation")
    explanation: str = Field(description="Detailed explanation")
    impact: str = Field(description="Impact of the fix")
    effort: str = Field(description="Estimated effort to implement")

class DetailedReviewSummary(BaseModel):
    """Enhanced review summary with code fixes"""
    overview: Dict[str, Any] = Field(description="Overview of findings")
    code_fixes: List[CodeFixSummary] = Field(description="List of code fixes")
    quality_metrics: Dict[str, int] = Field(description="Quality scores")
    action_items: List[Dict[str, str]] = Field(description="Prioritized actions")
    optimization_suggestions: List[Dict[str, str]] = Field(description="Optimization details")

# ============================================================================
# PROFESSIONAL PROMPT TEMPLATES
# ============================================================================

class CodeReviewPrompts:
    """Professional prompt templates for code review"""
    
    @staticmethod
    def get_comprehensive_review_prompt() -> ChatPromptTemplate:
        """Comprehensive single-pass review prompt"""
        system_message = """You are a Senior Software Engineer with 15+ years of experience conducting professional code reviews. 
You provide detailed, actionable feedback with specific code examples and metrics.

Your reviews are:
- Thorough and comprehensive
- Specific with code examples
- Actionable and practical
- Professional and constructive
- Metric-driven with scores

Always provide valid JSON output."""

        human_message = """Conduct a comprehensive professional code review of this {language} code:

```{language}
{code}
```

Analyze for:
1. **Issues**: Bugs, security vulnerabilities, logic errors, style problems
2. **Optimizations**: Performance improvements, readability, best practices, design patterns
3. **Quality Metrics**: Score all aspects 1-10 (quality, maintainability, performance, security, reliability, best practices)
4. **Actionable Feedback**: Specific improvements with code examples

Provide complete analysis in this JSON structure:
{format_instructions}

Requirements:
- Include LINE NUMBERS for issues when possible
- Provide BEFORE/AFTER CODE for optimizations
- Be SPECIFIC and ACTIONABLE in all feedback
- Rate ALL metrics on 1-10 scale
- Identify at least 3-5 optimizations if improvements possible
- List concrete strengths and weaknesses
- Give priority actions for critical issues"""

        return ChatPromptTemplate.from_messages([
            ("system", system_message),
            ("human", human_message)
        ])
    
    @staticmethod
    def get_issue_detection_prompt() -> ChatPromptTemplate:
        """Specialized prompt for bug and issue detection"""
        system_message = """You are a Bug Detection Specialist expert in finding code issues, security vulnerabilities, and potential errors."""
        
        human_message = """Analyze this {language} code for ALL types of issues:

```{language}
{code}
```

Detect:
1. **Bugs**: Logic errors, runtime exceptions, edge cases
2. **Security**: Vulnerabilities, injection risks, validation gaps
3. **Syntax**: Errors, typos, language-specific issues
4. **Performance**: Inefficient algorithms, resource leaks
5. **Style**: PEP8 violations, naming conventions, formatting
6. **Logic**: Incorrect implementations, missing conditions

For EACH issue provide:
- Type and severity (critical/high/medium/low)
- Exact line number if possible
- Clear description
- Specific fix with code example
- Impact if not fixed
- Category (security/performance/maintainability/reliability)

{format_instructions}"""

        return ChatPromptTemplate.from_messages([
            ("system", system_message),
            ("human", human_message)
        ])
    
    @staticmethod
    def get_optimization_prompt() -> ChatPromptTemplate:
        """Specialized prompt for optimization suggestions"""
        system_message = """You are a Code Optimization Expert specializing in performance tuning, refactoring, and best practices across multiple languages."""
        
        human_message = """Identify optimization opportunities in this {language} code:

```{language}
{code}
```

Find improvements for:
1. **Performance**: Algorithm efficiency, caching, database queries, resource usage
2. **Readability**: Variable naming, function decomposition, comments
3. **Maintainability**: DRY principle, SOLID principles, modular design
4. **Best Practices**: Language idioms, modern features, design patterns
5. **Design Patterns**: Applicable patterns that improve code structure

For EACH optimization provide:
- Type and priority (high/medium/low)
- Concise title
- Detailed description
- Current code approach (snippet)
- Improved code implementation (snippet)
- Specific benefits (performance %, readability, etc.)
- Implementation effort (low/medium/high)
- Expected metrics/improvements

Provide at least 3-5 meaningful optimizations with concrete code examples.

{format_instructions}"""

        return ChatPromptTemplate.from_messages([
            ("system", system_message),
            ("human", human_message)
        ])
    
    @staticmethod
    def get_security_audit_prompt() -> ChatPromptTemplate:
        """Specialized prompt for security auditing"""
        system_message = """You are a Security Auditor specializing in secure coding practices, vulnerability detection, and risk assessment."""
        
        human_message = """Conduct a security audit of this {language} code:

```{language}
{code}
```

Check for:
1. **Injection Attacks**: SQL injection, command injection, XSS
2. **Authentication**: Weak passwords, insecure tokens, session management
3. **Authorization**: Access control, privilege escalation
4. **Input Validation**: Sanitization, type checking, boundary validation
5. **Cryptography**: Weak algorithms, hardcoded secrets, insecure storage
6. **Error Handling**: Information disclosure, exception handling
7. **Resource Management**: File handles, database connections, memory leaks

Rate security level (critical/poor/fair/good/excellent) and provide specific fixes.

{format_instructions}"""

        return ChatPromptTemplate.from_messages([
            ("system", system_message),
            ("human", human_message)
        ])
    
    @staticmethod
    def get_synthesis_prompt() -> ChatPromptTemplate:
        """Prompt for synthesizing multiple analyses"""
        system_message = """You are a Senior Code Reviewer synthesizing comprehensive analysis from multiple expert sources."""
        
        human_message = """Create a unified professional code review from these expert analyses:

ORIGINAL CODE:
```{language}
{code}
```

EXPERT ANALYSES:
{analyses}

Synthesize into a complete review:
1. Combine all issues (remove duplicates, merge similar)
2. Consolidate optimizations (prioritize, remove overlaps)
3. Create unified summary with all metrics
4. Provide clear recommendations

{format_instructions}"""

        return ChatPromptTemplate.from_messages([
            ("system", system_message),
            ("human", human_message)
        ])

# ============================================================================
# CODE TEXT SPLITTER
# ============================================================================

class CodeTextSplitter:
    """Enhanced code splitter with language awareness"""
    
    def __init__(self, chunk_size: int = 2000, chunk_overlap: int = 200):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.language_splitters = {
            'python': RecursiveCharacterTextSplitter.from_language(
                language=Language.PYTHON,
                chunk_size=chunk_size,
                chunk_overlap=chunk_overlap
            ),
            'javascript': RecursiveCharacterTextSplitter.from_language(
                language=Language.JS,
                chunk_size=chunk_size,
                chunk_overlap=chunk_overlap
            ),
            'java': RecursiveCharacterTextSplitter.from_language(
                language=Language.JAVA,
                chunk_size=chunk_size,
                chunk_overlap=chunk_overlap
            ),
            'cpp': RecursiveCharacterTextSplitter.from_language(
                language=Language.CPP,
                chunk_size=chunk_size,
                chunk_overlap=chunk_overlap
            ),
            'go': RecursiveCharacterTextSplitter.from_language(
                language=Language.GO,
                chunk_size=chunk_size,
                chunk_overlap=chunk_overlap
            ),
        }
        
        # Default splitter for unknown languages
        self.default_splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            separators=["\n\n", "\n", " ", ""]
        )
    
    def split_code(self, code: str, language: str = "python") -> List[str]:
        """Split code into manageable chunks with language awareness"""
        if len(code) <= self.chunk_size:
            return [code]
        
        # Get language-specific splitter or use default
        splitter = self.language_splitters.get(
            language.lower(), 
            self.default_splitter
        )
        
        chunks = splitter.split_text(code)
        logger.info(f"Split {language} code into {len(chunks)} chunks")
        return chunks
    
    def split_with_context(self, code: str, language: str = "python") -> List[Dict[str, Any]]:
        """Split code and maintain context information"""
        chunks = self.split_code(code, language)
        
        # Add context to each chunk
        chunked_data = []
        for i, chunk in enumerate(chunks):
            chunked_data.append({
                "chunk_id": i,
                "content": chunk,
                "start_line": self._estimate_start_line(code, chunk),
                "total_chunks": len(chunks),
                "language": language
            })
        
        return chunked_data
    
    def _estimate_start_line(self, full_code: str, chunk: str) -> int:
        """Estimate starting line number of a chunk"""
        try:
            position = full_code.find(chunk)
            if position == -1:
                return 1
            return full_code[:position].count('\n') + 1
        except:
            return 1

# ============================================================================
# OUTPUT PARSERS
# ============================================================================

class OutputParsers:
    """Enhanced output parsers for structured responses"""
    
    @staticmethod
    def get_complete_review_parser():
        """Parser for complete code review"""
        return PydanticOutputParser(pydantic_object=CompleteReview)
    
    @staticmethod
    def get_issues_parser():
        """Parser for issues list"""
        return PydanticOutputParser(pydantic_object=List[CodeIssue])
    
    @staticmethod
    def get_optimizations_parser():
        """Parser for optimizations list"""
        return PydanticOutputParser(pydantic_object=List[CodeOptimization])
    
    @staticmethod
    def get_summary_parser():
        """Parser for review summary"""
        return PydanticOutputParser(pydantic_object=ReviewSummary)
    
    @staticmethod
    def parse_json_response(response: str) -> Dict[str, Any]:
        """Safely parse JSON response with multiple extraction strategies"""
        try:
            # Strategy 1: Direct JSON parse
            try:
                return json.loads(response)
            except json.JSONDecodeError:
                pass
            
            # Strategy 2: Extract JSON from markdown code block
            if "```json" in response:
                start = response.find("```json") + 7
                end = response.find("```", start)
                json_str = response[start:end].strip()
                return json.loads(json_str)
            
            # Strategy 3: Extract JSON from plain code block
            if "```" in response:
                start = response.find("```") + 3
                end = response.find("```", start)
                json_str = response[start:end].strip()
                return json.loads(json_str)
            
            # Strategy 4: Find JSON object boundaries
            if "{" in response and "}" in response:
                start = response.find("{")
                end = response.rfind("}") + 1
                json_str = response[start:end]
                return json.loads(json_str)
            
            # Strategy 5: Try to clean and parse
            cleaned = response.strip()
            if cleaned.startswith("```") and cleaned.endswith("```"):
                lines = cleaned.split('\n')
                json_str = '\n'.join(lines[1:-1])
                return json.loads(json_str)
            
            raise ValueError("No valid JSON found in response")
            
        except json.JSONDecodeError as e:
            logger.error(f"JSON decode error: {e}")
            logger.error(f"Response preview: {response[:500]}")
            return {
                "error": "Failed to parse JSON",
                "details": str(e),
                "raw_response": response[:1000]
            }
        except Exception as e:
            logger.error(f"Unexpected parsing error: {e}")
            return {
                "error": "Parsing failed",
                "details": str(e),
                "raw_response": response[:1000]
            }
    
    @staticmethod
    def validate_and_fix_review(review_data: Dict[str, Any]) -> Dict[str, Any]:
        """Validate and fix review data structure"""
        try:
            # Ensure required top-level keys
            review_data.setdefault("issues", [])
            review_data.setdefault("optimizations", [])
            review_data.setdefault("summary", {})
            
            # Fix issues
            fixed_issues = []
            for issue in review_data.get("issues", []):
                if isinstance(issue, dict):
                    fixed_issues.append({
                        "type": issue.get("type", "bug"),
                        "severity": issue.get("severity", "medium"),
                        "line": issue.get("line"),
                        "message": issue.get("message", "Issue detected"),
                        "suggestion": issue.get("suggestion", "Fix required"),
                        "impact": issue.get("impact", "May cause problems"),
                        "category": issue.get("category", "maintainability")
                    })
            review_data["issues"] = fixed_issues
            
            # Fix optimizations
            fixed_optimizations = []
            for opt in review_data.get("optimizations", []):
                if isinstance(opt, dict):
                    fixed_optimizations.append({
                        "type": opt.get("type", "best_practice"),
                        "title": opt.get("title", "Optimization opportunity"),
                        "description": opt.get("description", "Improvement suggested"),
                        "current_code": opt.get("current_code", ""),
                        "improved_code": opt.get("improved_code", ""),
                        "benefits": opt.get("benefits", "Improved code quality"),
                        "effort": opt.get("effort", "medium"),
                        "priority": opt.get("priority", "medium"),
                        "metrics": opt.get("metrics", "")
                    })
            review_data["optimizations"] = fixed_optimizations
            
            # Fix summary
            summary = review_data.get("summary", {})
            summary.setdefault("overall_quality", "fair")
            summary.setdefault("quality_score", 5)
            summary.setdefault("maintainability", "fair")
            summary.setdefault("maintainability_score", 5)
            summary.setdefault("performance", "fair")
            summary.setdefault("performance_score", 5)
            summary.setdefault("security", "fair")
            summary.setdefault("security_score", 5)
            summary.setdefault("reliability", "fair")
            summary.setdefault("reliability_score", 5)
            summary.setdefault("best_practices_score", 5)
            summary.setdefault("code_complexity", "medium")
            summary.setdefault("technical_debt", "medium")
            summary.setdefault("test_coverage_needed", "yes")
            summary.setdefault("refactoring_needed", "no")
            summary.setdefault("strengths", [])
            summary.setdefault("weaknesses", [])
            summary.setdefault("recommendations", [])
            summary.setdefault("priority_actions", [])
            summary.setdefault("code_smells", [])
            summary.setdefault("positive_patterns", [])
            summary.setdefault("estimated_fix_time", "Unknown")
            
            # Ensure lists are actually lists
            for key in ["strengths", "weaknesses", "recommendations", "priority_actions", "code_smells", "positive_patterns"]:
                if not isinstance(summary.get(key), list):
                    summary[key] = []
            
            review_data["summary"] = summary
            
            return review_data
            
        except Exception as e:
            logger.error(f"Validation error: {e}")
            return review_data

# ============================================================================
# HELPER UTILITIES
# ============================================================================

class ReviewHelper:
    """Helper utilities for code review processing"""
    
    @staticmethod
    def extract_code_snippets(code: str, max_lines: int = 5) -> List[Dict[str, Any]]:
        """Extract important code snippets for analysis"""
        lines = code.split('\n')
        snippets = []
        
        # Extract function definitions
        func_pattern = re.compile(r'^\s*def\s+\w+\s*\(')
        for i, line in enumerate(lines):
            if func_pattern.match(line):
                start = max(0, i - 1)
                end = min(len(lines), i + max_lines)
                snippets.append({
                    "type": "function",
                    "line": i + 1,
                    "code": '\n'.join(lines[start:end])
                })
        
        return snippets
    
    @staticmethod
    def calculate_complexity(code: str) -> Dict[str, Any]:
        """Calculate basic code complexity metrics"""
        lines = code.split('\n')
        
        metrics = {
            "total_lines": len(lines),
            "code_lines": len([l for l in lines if l.strip() and not l.strip().startswith('#')]),
            "comment_lines": len([l for l in lines if l.strip().startswith('#')]),
            "blank_lines": len([l for l in lines if not l.strip()]),
            "avg_line_length": sum(len(l) for l in lines) / len(lines) if lines else 0
        }
        
        # Count functions and classes
        metrics["functions"] = len(re.findall(r'^\s*def\s+\w+', code, re.MULTILINE))
        metrics["classes"] = len(re.findall(r'^\s*class\s+\w+', code, re.MULTILINE))
        
        return metrics
    
    @staticmethod
    def prioritize_issues(issues: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Sort issues by severity priority"""
        severity_order = {"critical": 0, "high": 1, "medium": 2, "low": 3}
        
        return sorted(
            issues,
            key=lambda x: severity_order.get(x.get("severity", "medium"), 2)
        )
    
    @staticmethod
    def prioritize_optimizations(optimizations: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Sort optimizations by priority"""
        priority_order = {"high": 0, "medium": 1, "low": 2}
        
        return sorted(
            optimizations,
            key=lambda x: priority_order.get(x.get("priority", "medium"), 1)
        )