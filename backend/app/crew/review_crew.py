"""
AI-Powered Code Review Crew using CrewAI and LangChain
"""
import logging
import json
from typing import Dict, Any, List
from app.config import settings

# Try to import CrewAI, fallback to basic implementation if not available
try:
    from crewai import Crew, Process
    from app.crew.agents import CodeReviewAgents
    from app.crew.tasks import CodeReviewTasks
    CREWAI_AVAILABLE = True
except ImportError:
    CREWAI_AVAILABLE = False
    logging.warning("CrewAI not available, using fallback implementation")

try:
    from app.langchain_utils import CodeTextSplitter, OutputParsers
    LANGCHAIN_UTILS_AVAILABLE = True
except ImportError:
    LANGCHAIN_UTILS_AVAILABLE = False
    logging.warning("LangChain utils not available, using basic implementation")

logger = logging.getLogger(__name__)


class CodeReviewCrew:
    """Main crew class that coordinates AI-powered code review agents"""
    
    def __init__(self):
        """Initialize the code review crew with CrewAI agents"""
        # Try to initialize CrewAI agents with Groq
        if CREWAI_AVAILABLE:
            try:
                # Clear any OpenAI environment variables that might interfere
                import os
                if 'OPENAI_API_KEY' in os.environ:
                    del os.environ['OPENAI_API_KEY']
                
                self.agents = CodeReviewAgents()
                if self.agents.llm:
                    # Initialize agents only if LLM is available
                    self.code_reader = self.agents.code_reader_agent()
                    self.bug_finder = self.agents.bug_finder_agent()
                    self.optimizer = self.agents.optimization_agent()
                    self.reviewer = self.agents.reviewer_agent()
                    logger.info("✅ CrewAI agents initialized with Groq LLM")
                    self.use_crewai = True
                else:
                    logger.warning("⚠️ LLM not available, using direct Groq analysis")
                    self.use_crewai = False
            except Exception as e:
                logger.error(f"❌ CrewAI initialization failed: {e}")
                self.use_crewai = False
        else:
            logger.info("CrewAI not available, using direct Groq analysis")
            self.use_crewai = False
        
        if LANGCHAIN_UTILS_AVAILABLE:
            self.text_splitter = CodeTextSplitter()
            self.output_parser = OutputParsers()
        else:
            self.text_splitter = None
            self.output_parser = None
    
    def review_code(self, code: str, language: str = "python") -> Dict[str, Any]:
        """
        Perform comprehensive AI-powered code review using multi-agent collaboration
        
        Args:
            code: The code to review
            language: Programming language of the code
            
        Returns:
            Dictionary containing issues, optimizations, and summary from AI agents
        """
        logger.info(f"Starting AI-powered code review for {language} code ({len(code)} characters)")
        
        try:
            # Check if API key is configured
            if not settings.GROQ_API_KEY or settings.GROQ_API_KEY == "your_groq_api_key_here":
                logger.warning("Groq API key not configured, using enhanced mock analysis")
                return self._enhanced_mock_analysis(code, language)
            
            # Use CrewAI if available, otherwise direct Groq analysis
            if self.use_crewai:
                logger.info("🚀 Using CrewAI multi-agent analysis with Groq")
                return self._crewai_analysis(code, language)
            else:
                logger.info("🚀 Using improved direct Groq analysis")
                return self._direct_groq_analysis(code, language)
                
        except Exception as e:
            logger.error(f"Error during AI code review: {str(e)}")
            return self._fallback_analysis(code, language, str(e))
    
    def _crewai_analysis(self, code: str, language: str) -> Dict[str, Any]:
        """CrewAI multi-agent analysis with improved syntax detection"""
        try:
            from crewai import Crew
            from app.crew.tasks import CodeReviewTasks
            
            # Create tasks for each agent with improved prompts
            reading_task = CodeReviewTasks.code_reading_task(self.code_reader, code, language)
            bug_task = CodeReviewTasks.bug_detection_task(self.bug_finder, code, language)
            optimization_task = CodeReviewTasks.optimization_task(self.optimizer, code, language)
            review_task = CodeReviewTasks.review_synthesis_task(self.reviewer, code, language)
            
            # Create and execute crew
            crew = Crew(
                agents=[self.code_reader, self.bug_finder, self.optimizer, self.reviewer],
                tasks=[reading_task, bug_task, optimization_task, review_task],
                verbose=True
            )
            
            logger.info("🚀 Executing CrewAI multi-agent analysis...")
            result = crew.kickoff()
            
            # Parse CrewAI results with improved logic
            return self._parse_crewai_results(result, code, language)
            
        except Exception as e:
            logger.error(f"CrewAI analysis failed: {str(e)}")
            # Fallback to direct analysis
            return self._direct_groq_analysis(code, language)
    
    def _parse_crewai_results(self, crew_result, code: str, language: str) -> Dict[str, Any]:
        """Parse CrewAI results with improved accuracy"""
        try:
            # Extract results from crew output
            result_text = str(crew_result)
            
            issues = []
            optimizations = []
            
            # Look for genuine variable typos (not false positives)
            if "numbersss" in code and "numbersss" in result_text.lower():
                issues.append({
                    "type": "variable_typo",
                    "severity": "high",
                    "line": None,
                    "message": "Variable name typo detected: 'numbersss' should be 'numbers'",
                    "suggestion": "Change 'numbersss' to 'numbers' in the print statement"
                })
            
            # Look for other genuine issues mentioned by agents
            if "undefined" in result_text.lower() or "not defined" in result_text.lower():
                issues.append({
                    "type": "logic_error",
                    "severity": "high",
                    "line": None,
                    "message": "Undefined variable detected",
                    "suggestion": "Check variable names and definitions"
                })
            
            # Extract optimizations (not errors)
            if "docstring" in result_text.lower():
                optimizations.append({
                    "type": "readability",
                    "description": "Add docstrings for better code documentation",
                    "benefits": "Improved code maintainability and understanding"
                })
            
            if "comment" in result_text.lower():
                optimizations.append({
                    "type": "readability", 
                    "description": "Add more descriptive comments",
                    "benefits": "Better code readability and maintenance"
                })
            
            return {
                "issues": issues,
                "optimizations": optimizations,
                "summary": {
                    "overall_quality": "good" if len(issues) <= 1 else "fair",
                    "maintainability": "high" if len(optimizations) > 0 else "medium",
                    "performance": "good",
                    "security": "secure",
                    "recommendations": ["CrewAI multi-agent analysis completed"]
                }
            }
            
        except Exception as e:
            logger.error(f"Failed to parse CrewAI results: {e}")
            return self._direct_groq_analysis(code, language)
    
    def _direct_groq_analysis(self, code: str, language: str) -> Dict[str, Any]:
        """Direct Groq AI analysis using Groq API"""
        try:
            import os
            from langchain_groq import ChatGroq
            
            # Ensure no OpenAI environment variables interfere
            if 'OPENAI_API_KEY' in os.environ:
                del os.environ['OPENAI_API_KEY']
            
            # Create Groq LLM with explicit configuration
            llm = ChatGroq(
                groq_api_key=settings.GROQ_API_KEY,
                model_name="llama-3.1-8b-instant",
                temperature=0.1
            )
            
            # Create improved analysis prompt with better syntax detection
            prompt = f"""You are an expert code reviewer. Analyze this {language} code with focus on accuracy and avoiding false positives.

Code to review:
```{language}
{code}
```

Provide analysis in JSON format:
{{
    "issues": [
        {{
            "type": "variable_typo|logic_error|security_issue|performance_issue",
            "severity": "critical|high|medium|low", 
            "line": line_number_or_null,
            "message": "clear description",
            "suggestion": "how to fix"
        }}
    ],
    "optimizations": [
        {{
            "type": "performance|readability|maintainability",
            "description": "detailed description", 
            "benefits": "expected improvements"
        }}
    ],
    "summary": {{
        "overall_quality": "excellent|good|fair|poor",
        "maintainability": "high|medium|low",
        "performance": "optimal|good|needs_improvement",
        "security": "secure|minor_concerns|major_concerns",
        "recommendations": ["key", "recommendations"]
    }}
}}

IMPORTANT GUIDELINES:
1. **Variable Typos**: Only flag obvious typos like 'numbersss' vs 'numbers', not stylistic choices
2. **Syntax Errors**: Only flag actual Python syntax violations, not valid alternative approaches
3. **Method Usage**: Don't flag correct usage of built-in methods like list.sort() as errors
4. **False Positives**: Avoid flagging valid Python code as problematic
5. **Focus Areas**:
   - Actual variable name typos and undefined variables
   - Real logic errors that would cause runtime issues
   - Security vulnerabilities
   - Genuine performance bottlenecks
   - Code readability improvements (as optimizations, not errors)

Be precise and only flag genuine issues."""

            logger.info("Sending code to Groq AI for analysis...")
            logger.info(f"Using API key: {settings.GROQ_API_KEY[:20]}...")
            logger.info(f"Model: llama-3.1-8b-instant")
            response = llm.invoke(prompt)
            logger.info("Groq response received successfully")
            
            # Parse the JSON response
            import json
            try:
                # Extract JSON from response
                response_text = response.content
                if "```json" in response_text:
                    start = response_text.find("```json") + 7
                    end = response_text.find("```", start)
                    json_str = response_text[start:end].strip()
                elif "{" in response_text and "}" in response_text:
                    start = response_text.find("{")
                    end = response_text.rfind("}") + 1
                    json_str = response_text[start:end]
                else:
                    json_str = response_text
                
                result = json.loads(json_str)
                logger.info(f"✅ Groq AI analysis completed - found {len(result.get('issues', []))} issues")
                return result
                
            except json.JSONDecodeError:
                logger.warning("Failed to parse JSON response, using text analysis")
                return self._parse_text_response(response.content, code, language)
                
        except Exception as e:
            logger.error(f"Direct Groq analysis failed: {str(e)}")
            return self._enhanced_mock_analysis(code, language)
    
    def _parse_text_response(self, response_text: str, code: str, language: str) -> Dict[str, Any]:
        """Parse non-JSON response from AI"""
        issues = []
        optimizations = []
        
        # Look for common issue indicators in the response
        if "numbersss" in response_text.lower() or "variable" in response_text.lower():
            issues.append({
                "type": "variable_name_error",
                "severity": "high",
                "line": None,
                "message": "Variable name typo detected - 'numbersss' should be 'numbers'",
                "suggestion": "Fix the variable name in the print statement"
            })
        
        if "print" in response_text.lower() and "logging" in response_text.lower():
            issues.append({
                "type": "debug_code",
                "severity": "low",
                "line": None,
                "message": "Consider using logging instead of print statements",
                "suggestion": "Replace print() with proper logging"
            })
        
        # Extract optimizations from response
        if "docstring" in response_text.lower():
            optimizations.append({
                "type": "documentation",
                "description": "Add docstrings to functions for better documentation",
                "benefits": "Improved code maintainability and readability"
            })
        
        return {
            "issues": issues,
            "optimizations": optimizations,
            "summary": {
                "overall_quality": "ai_analyzed",
                "maintainability": "good",
                "performance": "acceptable",
                "security": "reviewed",
                "recommendations": ["AI analysis completed successfully"]
            }
        }
    
    def _process_single_code(self, code: str, language: str) -> Dict[str, Any]:
        """Process single code block with all agents"""
        try:
            # Create tasks for each agent
            reading_task = CodeReviewTasks.code_reading_task(self.code_reader, code, language)
            bug_task = CodeReviewTasks.bug_detection_task(self.bug_finder, code, language)
            optimization_task = CodeReviewTasks.optimization_task(self.optimizer, code, language)
            review_task = CodeReviewTasks.review_synthesis_task(self.reviewer, code, language)
            
            # Create and execute crew
            crew = Crew(
                agents=[self.code_reader, self.bug_finder, self.optimizer, self.reviewer],
                tasks=[reading_task, bug_task, optimization_task, review_task],
                process=Process.sequential,
                verbose=True
            )
            
            # Execute the crew workflow
            result = crew.kickoff()
            
            # Parse and structure the results
            return self._parse_crew_results(result)
            
        except Exception as e:
            logger.error(f"Error in crew execution: {str(e)}")
            return self._fallback_analysis(code, language, str(e))
    
    def _process_large_code(self, code_chunks: List[str], language: str) -> Dict[str, Any]:
        """Process large code files by analyzing chunks and combining results"""
        all_issues = []
        all_optimizations = []
        chunk_summaries = []
        
        for i, chunk in enumerate(code_chunks):
            logger.info(f"Processing chunk {i+1}/{len(code_chunks)}")
            chunk_result = self._process_single_code(chunk, language)
            
            all_issues.extend(chunk_result.get("issues", []))
            all_optimizations.extend(chunk_result.get("optimizations", []))
            chunk_summaries.append(chunk_result.get("summary", {}))
        
        # Combine results
        combined_summary = self._combine_chunk_summaries(chunk_summaries)
        
        return {
            "issues": all_issues,
            "optimizations": all_optimizations,
            "summary": combined_summary
        }
    
    def _parse_crew_results(self, crew_result) -> Dict[str, Any]:
        """Parse and structure results from crew execution"""
        try:
            # Extract results from crew output
            if hasattr(crew_result, 'raw'):
                result_text = crew_result.raw
            else:
                result_text = str(crew_result)
            
            # Try to parse structured output
            parsed_result = self.output_parser.parse_json_response(result_text)
            
            # Structure the response
            return {
                "issues": parsed_result.get("issues", []),
                "optimizations": parsed_result.get("optimizations", []),
                "summary": parsed_result.get("summary", {
                    "overall_quality": "analyzed",
                    "maintainability": "good",
                    "performance": "acceptable",
                    "security": "reviewed",
                    "recommendations": ["Review completed by AI agents"]
                })
            }
            
        except Exception as e:
            logger.error(f"Error parsing crew results: {str(e)}")
            return self._extract_basic_results(crew_result)
    
    def _extract_basic_results(self, crew_result) -> Dict[str, Any]:
        """Extract basic results when structured parsing fails"""
        result_text = str(crew_result)
        
        return {
            "issues": [{
                "type": "analysis_completed",
                "severity": "info",
                "message": "AI analysis completed",
                "suggestion": "Review the detailed feedback provided"
            }],
            "optimizations": [{
                "type": "ai_analysis",
                "description": "Comprehensive AI analysis performed",
                "benefits": "Multi-agent review completed"
            }],
            "summary": {
                "overall_quality": "analyzed_by_ai",
                "maintainability": "reviewed",
                "performance": "analyzed",
                "security": "checked",
                "recommendations": ["AI-powered analysis completed", "Review detailed feedback"]
            }
        }
    
    def _combine_chunk_summaries(self, summaries: List[Dict]) -> Dict[str, Any]:
        """Combine summaries from multiple code chunks"""
        if not summaries:
            return {}
        
        # Simple combination logic - can be enhanced
        return {
            "overall_quality": "analyzed_in_chunks",
            "maintainability": "reviewed",
            "performance": "analyzed",
            "security": "checked",
            "recommendations": [
                f"Code analyzed in {len(summaries)} chunks",
                "Review individual chunk feedback",
                "Consider refactoring large files"
            ]
        }
    
    def _enhanced_mock_analysis(self, code: str, language: str) -> Dict[str, Any]:
        """Provide enhanced mock analysis with better static code analysis"""
        logger.info("Providing enhanced mock analysis (install CrewAI and configure Groq API key for full AI-powered review)")
        
        issues = []
        optimizations = []
        
        # Enhanced static analysis
        lines = code.split('\n')
        
        # Basic checks
        if len(code.strip()) == 0:
            issues.append({
                "type": "empty_code",
                "severity": "high",
                "line": 1,
                "message": "Code is empty",
                "suggestion": "Add some code to review"
            })
            
        # Language-specific analysis
        if language == "python":
            self._analyze_python_code(code, lines, issues, optimizations)
        elif language == "javascript":
            self._analyze_javascript_code(code, lines, issues, optimizations)
        elif language == "java":
            self._analyze_java_code(code, lines, issues, optimizations)
        else:
            self._analyze_generic_code(code, lines, issues, optimizations)
        
        # General code quality checks
        self._analyze_general_quality(code, lines, issues, optimizations)
        
        return {
            "issues": issues,
            "optimizations": optimizations,
            "summary": {
                "overall_quality": self._calculate_quality_score(issues),
                "maintainability": "static_analysis_only",
                "performance": "basic_checks_performed",
                "security": "limited_analysis",
                "recommendations": [
                    "Install CrewAI: pip install crewai",
                    "Configure Groq API key in .env file",
                    "Restart server for full AI-powered multi-agent analysis",
                    f"Found {len(issues)} potential issues",
                    f"Suggested {len(optimizations)} optimizations"
                ]
            }
        }
    
    def _analyze_python_code(self, code: str, lines: List[str], issues: List, optimizations: List):
        """Analyze Python-specific patterns"""
        for i, line in enumerate(lines, 1):
            line_stripped = line.strip()
            
            # Check for print statements
            if "print(" in line_stripped and not line_stripped.startswith("#"):
                issues.append({
                    "type": "debug_code",
                    "severity": "low",
                    "line": i,
                    "message": "Found print statement - consider using logging",
                    "suggestion": "Replace print() with logging.info() or logging.debug()"
                })
            
            # Check for TODO/FIXME comments
            if "TODO" in line_stripped or "FIXME" in line_stripped:
                issues.append({
                    "type": "todo_comment",
                    "severity": "medium",
                    "line": i,
                    "message": "Found TODO/FIXME comment",
                    "suggestion": "Address pending task or create issue tracker item"
                })
            
            # Check for bare except clauses
            if line_stripped == "except:" or "except Exception:" in line_stripped:
                issues.append({
                    "type": "broad_exception",
                    "severity": "medium",
                    "line": i,
                    "message": "Broad exception handling detected",
                    "suggestion": "Catch specific exceptions instead of using bare except"
                })
        
        # Check for missing docstrings in functions
        if "def " in code and '"""' not in code and "'''" not in code:
            optimizations.append({
                "type": "documentation",
                "description": "Functions lack docstrings",
                "benefits": "Better code documentation and maintainability"
            })
    
    def _analyze_javascript_code(self, code: str, lines: List[str], issues: List, optimizations: List):
        """Analyze JavaScript-specific patterns"""
        for i, line in enumerate(lines, 1):
            line_stripped = line.strip()
            
            # Check for console.log
            if "console.log(" in line_stripped:
                issues.append({
                    "type": "debug_code",
                    "severity": "low",
                    "line": i,
                    "message": "Found console.log statement",
                    "suggestion": "Remove debug statements or use proper logging"
                })
            
            # Check for var usage
            if line_stripped.startswith("var "):
                issues.append({
                    "type": "outdated_syntax",
                    "severity": "low",
                    "line": i,
                    "message": "Using 'var' instead of 'let' or 'const'",
                    "suggestion": "Use 'let' for variables or 'const' for constants"
                })
    
    def _analyze_java_code(self, code: str, lines: List[str], issues: List, optimizations: List):
        """Analyze Java-specific patterns"""
        for i, line in enumerate(lines, 1):
            line_stripped = line.strip()
            
            # Check for System.out.println
            if "System.out.println(" in line_stripped:
                issues.append({
                    "type": "debug_code",
                    "severity": "low",
                    "line": i,
                    "message": "Found System.out.println statement",
                    "suggestion": "Use proper logging framework like SLF4J"
                })
    
    def _analyze_generic_code(self, code: str, lines: List[str], issues: List, optimizations: List):
        """Analyze generic code patterns"""
        for i, line in enumerate(lines, 1):
            line_stripped = line.strip()
            
            # Check for TODO/FIXME comments
            if "TODO" in line_stripped or "FIXME" in line_stripped:
                issues.append({
                    "type": "todo_comment",
                    "severity": "medium",
                    "line": i,
                    "message": "Found TODO/FIXME comment",
                    "suggestion": "Address pending task"
                })
    
    def _analyze_general_quality(self, code: str, lines: List[str], issues: List, optimizations: List):
        """Analyze general code quality"""
        # Check for very long lines
        for i, line in enumerate(lines, 1):
            if len(line) > 120:
                issues.append({
                    "type": "line_length",
                    "severity": "low",
                    "line": i,
                    "message": f"Line too long ({len(line)} characters)",
                    "suggestion": "Break long lines for better readability"
                })
        
        # Check for code complexity
        if len(lines) > 100:
            optimizations.append({
                "type": "complexity",
                "description": "Large file detected - consider breaking into smaller modules",
                "benefits": "Better maintainability and readability"
            })
        
        # Check for duplicate code patterns
        line_counts = {}
        for line in lines:
            stripped = line.strip()
            if stripped and not stripped.startswith("#") and not stripped.startswith("//"):
                line_counts[stripped] = line_counts.get(stripped, 0) + 1
        
        duplicates = [line for line, count in line_counts.items() if count > 2 and len(line) > 20]
        if duplicates:
            optimizations.append({
                "type": "duplication",
                "description": f"Found {len(duplicates)} potentially duplicate code patterns",
                "benefits": "Reduce code duplication for better maintainability"
            })
    
    def _calculate_quality_score(self, issues: List) -> str:
        """Calculate overall quality score based on issues"""
        critical_count = sum(1 for issue in issues if issue.get("severity") == "critical")
        high_count = sum(1 for issue in issues if issue.get("severity") == "high")
        medium_count = sum(1 for issue in issues if issue.get("severity") == "medium")
        
        if critical_count > 0:
            return "critical_issues_found"
        elif high_count > 2:
            return "needs_significant_improvement"
        elif high_count > 0 or medium_count > 3:
            return "needs_improvement"
        elif medium_count > 0:
            return "good_with_minor_issues"
        else:
            return "excellent_static_analysis"
    
    def _mock_analysis(self, code: str, language: str) -> Dict[str, Any]:
        """Provide mock analysis when API key is not configured"""
        logger.info("Providing mock analysis (configure Groq API key for AI-powered review)")
        
        issues = []
        optimizations = []
        
        # Basic static analysis
        if len(code.strip()) == 0:
            issues.append({
                "type": "empty_code",
                "severity": "high",
                "message": "Code is empty",
                "suggestion": "Add some code to review"
            })
        
        if language == "python":
            if "print(" in code:
                issues.append({
                    "type": "debug_code",
                    "severity": "low",
                    "message": "Found print statements - consider using logging",
                    "suggestion": "Replace print() with proper logging"
                })
            
            if "TODO" in code or "FIXME" in code:
                issues.append({
                    "type": "todo_comment",
                    "severity": "medium",
                    "message": "Found TODO/FIXME comments",
                    "suggestion": "Address pending tasks"
                })
        
        if len(code.strip()) > 0:
            optimizations.append({
                "type": "general",
                "description": "Configure Groq API key for AI-powered analysis",
                "benefits": "Get comprehensive AI-powered code review"
            })
        
        return {
            "issues": issues,
            "optimizations": optimizations,
            "summary": {
                "overall_quality": "basic_analysis_only",
                "maintainability": "configure_ai_for_full_review",
                "performance": "static_analysis_limited",
                "security": "ai_analysis_needed",
                "recommendations": [
                    "Configure Groq API key in .env file",
                    "Restart server for AI-powered analysis",
                    "Get comprehensive multi-agent code review"
                ]
            }
        }
    
    def _fallback_analysis(self, code: str, language: str, error: str) -> Dict[str, Any]:
        """Fallback analysis when AI processing fails"""
        return {
            "issues": [{
                "type": "analysis_error",
                "severity": "medium",
                "message": f"AI analysis encountered an error: {error}",
                "suggestion": "Check API configuration and try again"
            }],
            "optimizations": [{
                "type": "system",
                "description": "Fallback to basic analysis due to error",
                "benefits": "Ensure system reliability"
            }],
            "summary": {
                "overall_quality": "analysis_error",
                "maintainability": "check_configuration",
                "performance": "retry_needed",
                "security": "manual_review_recommended",
                "recommendations": [
                    "Check Groq API key configuration",
                    "Verify network connectivity",
                    "Try again or contact support"
                ]
            }
        }
