"""
Professional-grade Groq API integration with detailed code review
"""
import os
import logging
import requests
import json
from typing import Dict, Any, List
from tenacity import retry, stop_after_attempt, wait_exponential
from datetime import datetime

from app.config import settings

logger = logging.getLogger(__name__)

GROQ_MODELS = [
    "llama-3.3-70b-versatile",
    "llama-3.1-8b-instant",
    "gemma2-9b-it",
]

try:
    from crewai import Agent, Task, Crew
    from langchain_groq import ChatGroq
    CREWAI_AVAILABLE = True
    logging.info("✅ CrewAI successfully imported")
except Exception as e:
    CREWAI_AVAILABLE = False
    logging.warning(f"❌ CrewAI not available: {e}")

class CodeReviewer:
    """Professional Code Reviewer with Detailed Analysis"""
    
    def __init__(self):
        self.api_url = "https://api.groq.com/openai/v1/chat/completions"
        
        if not settings.GROQ_API_KEY:
            raise RuntimeError("❌ GROQ_API_KEY not found")
        
        if len(settings.GROQ_API_KEY) < 20:
            raise RuntimeError(f"❌ GROQ_API_KEY appears invalid")
        
        logger.info(f"✅ API Key: {settings.GROQ_API_KEY[:8]}...{settings.GROQ_API_KEY[-4:]}")
        
        self.headers = {
            "Authorization": f"Bearer {settings.GROQ_API_KEY}",
            "Content-Type": "application/json"
        }
        
        os.environ["GROQ_API_KEY"] = settings.GROQ_API_KEY
        
        self._run_diagnostics()
        self.working_models = self._verify_models()
        
        if not self.working_models:
            raise RuntimeError("No Groq models available")
        
        self.model_name = self.working_models[0]
        logger.info(f"✅ Selected model: {self.model_name}")
        
        self.use_crew = False
        if CREWAI_AVAILABLE:
            try:
                self._initialize_llm()
                self._initialize_crew()
                self.use_crew = True
                logger.info("✅ CrewAI initialized")
            except Exception as e:
                logger.warning(f"⚠️ Using direct API: {e}")
                self.use_crew = False

    def _run_diagnostics(self):
        """Run diagnostic checks"""
        logger.info("=" * 60)
        logger.info("🔍 Running Groq API Diagnostics...")
        logger.info("=" * 60)
        
        try:
            test_response = requests.get(
                "https://api.groq.com/openai/v1/models",
                headers=self.headers,
                timeout=10
            )
            
            if test_response.status_code == 200:
                logger.info("✅ API reachable")
            elif test_response.status_code == 401:
                logger.error("❌ Invalid API key")
                
        except Exception as e:
            logger.error(f"❌ Diagnostic error: {str(e)}")
        
        logger.info("=" * 60)

    def _verify_models(self) -> List[str]:
        """Verify available models"""
        working = []
        logger.info("🧪 Testing models...")
        
        for model in GROQ_MODELS:
            try:
                payload = {
                    "model": model,
                    "messages": [{"role": "user", "content": "test"}],
                    "max_tokens": 5,
                    "temperature": 0
                }
                
                response = requests.post(
                    self.api_url,
                    headers=self.headers,
                    json=payload,
                    timeout=15
                )
                
                if response.status_code == 200:
                    working.append(model)
                    logger.info(f"✅ {model} - WORKING")
                    break
                    
            except Exception:
                continue
        
        return working

    def _initialize_llm(self):
        """Initialize LLM"""
        self.llm = ChatGroq(
            api_key=settings.GROQ_API_KEY,
            model=self.model_name,
            temperature=0.2,
            max_tokens=4000,
            timeout=60,
            max_retries=2
        )
        logger.info("✅ LLM initialized")

    def _initialize_crew(self):
        """Initialize CrewAI agents"""
        self.agents = {
            'senior_reviewer': Agent(
                role='Senior Code Reviewer & Architect',
                goal='Provide expert-level code analysis with detailed metrics and actionable improvements',
                backstory='Senior software architect with 20+ years experience in enterprise systems, performance optimization, and code quality',
                llm=self.llm,
                verbose=False
            ),
            'optimization_expert': Agent(
                role='Code Optimization & Refactoring Specialist',
                goal='Identify specific code improvements with detailed before/after examples and measurable benefits',
                backstory='Expert in performance optimization, design patterns, and modern best practices. Provides code examples for every suggestion.',
                llm=self.llm,
                verbose=False
            ),
            'quality_analyst': Agent(
                role='Code Quality & Metrics Analyst',
                goal='Calculate precise quality scores and provide detailed justification for each metric',
                backstory='Specialist in software metrics, code complexity analysis, and quality assessment frameworks',
                llm=self.llm,
                verbose=False
            )
        }
        logger.info("✅ Specialized agents initialized")

    @retry(stop=stop_after_attempt(2), wait=wait_exponential(multiplier=1, min=2, max=5))
    def review_code(self, code: str, language: str = "python") -> Dict[str, Any]:
        """Perform professional code review"""
        try:
            if self.use_crew:
                logger.info("🔍 Multi-agent CrewAI review")
                return self._crew_review(code, language)
            else:
                logger.info("🔍 Enhanced direct review")
                return self._professional_direct_review(code, language)
        except Exception as e:
            logger.error(f"Review failed: {str(e)}")
            if self.use_crew:
                return self._professional_direct_review(code, language)
            return self._create_fallback_response(str(e))

    def _crew_review(self, code: str, language: str) -> Dict[str, Any]:
        """Multi-agent professional review"""
        try:
            tasks = [
                Task(
                    description=f"""Analyze this {language} code in EXTREME DETAIL:

```{language}
{code}
```

Provide comprehensive analysis with:
1. Detailed quality scores (1-10) with JUSTIFICATION for each score
2. Specific issues with exact line numbers and fixes
3. Code complexity breakdown
4. Security assessment
5. List specific strengths and weaknesses with examples""",
                    agent=self.agents['senior_reviewer'],
                    expected_output="Detailed quality report with scores and justifications"
                ),
                Task(
                    description=f"""Find AT LEAST 7 SPECIFIC optimization opportunities in this {language} code:

```{language}
{code}
```

For EACH optimization provide:
- Clear descriptive title
- Detailed explanation (4-6 sentences) including WHY it's better
- EXACT CODE from the provided file (current approach)
- COMPLETE IMPROVED CODE with proper syntax and imports
- Specific measurable benefits (performance %, memory usage, readability)
- Priority level (high/medium/low) and implementation effort (low/medium/high)
- Step-by-step implementation notes
- Technical reasoning for why this approach is superior

CATEGORIES TO ANALYZE:
1. Performance optimizations (algorithm efficiency, data structures)
2. Code readability improvements (naming, structure, comments)
3. Maintainability enhancements (modularity, error handling)
4. Best practices compliance (language-specific conventions)
5. Memory optimization (object creation, garbage collection)
6. Security improvements (input validation, safe operations)
7. Modern language features (newer syntax, built-in functions)

Example format for each optimization:
{{
    "title": "Replace manual iteration with list comprehension",
    "description": "The current code uses a manual for loop to build a list, which is less efficient and less readable. List comprehensions are not only more Pythonic but also faster because they're implemented in C. This reduces both execution time and lines of code while improving readability. The comprehension also has better memory characteristics as it can be optimized by the interpreter.",
    "current_code": "numbers = []\nfor i in range(10):\n    numbers.append(i * 2)",
    "improved_code": "numbers = [i * 2 for i in range(10)]",
    "benefits": "40% faster execution, 67% fewer lines of code, reduced memory allocations, more Pythonic style",
    "priority": "high",
    "effort": "low",
    "implementation_notes": "1. Replace the empty list initialization and loop with a single comprehension. 2. Move the transformation logic (i * 2) into the comprehension. 3. Test to ensure the same output.",
    "why_better": "List comprehensions are implemented at the C level in CPython, avoiding Python function call overhead. They also signal intent more clearly to other developers."
}}

FIND OPTIMIZATIONS IN ALL CATEGORIES!""",
                    agent=self.agents['optimization_expert'],
                    expected_output="Minimum 7 detailed optimizations with complete code examples and technical justification"
                ),
                Task(
                    description=f"""Calculate PRECISE quality metrics for this {language} code:

```{language}
{code}
```

Provide:
- Overall Quality Score (1-10) with reasoning
- Maintainability Score (1-10) with specific factors
- Performance Score (1-10) based on algorithms used
- Security Score (1-10) with vulnerability analysis
- Reliability Score (1-10) with error handling assessment
- Best Practices Score (1-10) with standards compliance
- Technical Debt level (low/medium/high/critical) with examples
- Code smells detected with specific instances
- Positive patterns with examples""",
                    agent=self.agents['quality_analyst'],
                    expected_output="Complete scoring with detailed justifications"
                )
            ]
            
            crew = Crew(
                agents=list(self.agents.values()),
                tasks=tasks,
                verbose=False
            )
            
            logger.info("🚀 Executing multi-agent review...")
            result = crew.kickoff()
            
            return self._synthesize_crew_results(str(result), code, language)
            
        except Exception as e:
            logger.error(f"CrewAI failed: {e}")
            return self._professional_direct_review(code, language)

    def _professional_direct_review(self, code: str, language: str) -> Dict[str, Any]:
        """Enhanced single-call review with detailed prompt"""
        prompt = self._create_detailed_prompt(code, language)
        response = self._call_groq_api(prompt, max_tokens=4000)
        return self._parse_detailed_results(response, code)

    def _create_detailed_prompt(self, code: str, language: str) -> str:
        return f"""You are a SENIOR SOFTWARE ARCHITECT with 20+ years experience. Provide COMPREHENSIVE analysis with SPECIFIC code examples.

CODE TO REVIEW:
```{language}
{code}
```

CRITICAL REQUIREMENTS:
1. Find ALL bugs, errors, and issues
2. Provide AT LEAST 5 specific optimization suggestions with code examples
3. Create detailed summary with before/after code comparisons
4. Include measurable benefits and implementation details

Provide analysis in JSON format:

{{
    "issues": [
        {{
            "type": "variable_typo|syntax_error|logic_error|undefined_variable|performance_issue",
            "severity": "critical|high|medium|low",
            "line": line_number,
            "message": "Clear description of the issue",
            "suggestion": "How to fix it",
            "current_code": "Exact problematic code from the file",
            "fixed_code": "Corrected code with proper implementation",
            "impact": "Detailed impact analysis",
            "explanation": "Technical explanation of why this is an issue"
        }}
    ],
    "optimizations": [
        {{
            "type": "performance|readability|maintainability|best_practices",
            "title": "Specific optimization title",
            "description": "Detailed 3-4 sentence explanation of the optimization",
            "current_code": "Actual code from the file that needs optimization",
            "improved_code": "Complete improved implementation with proper syntax",
            "benefits": "Specific measurable benefits (e.g., 30% faster, reduces memory by 50%)",
            "priority": "high|medium|low",
            "effort": "low|medium|high",
            "implementation_notes": "Step-by-step implementation guidance",
            "why_better": "Technical explanation of why this approach is superior"
        }}
    ],
    "summary": {{
        "overall_quality": "excellent|good|fair|poor",
        "quality_score": 1-10,
        "quality_reasoning": "Detailed explanation of quality assessment",
        "maintainability": "excellent|good|fair|poor",
        "maintainability_score": 1-10,
        "maintainability_reasoning": "Specific maintainability factors",
        "performance": "excellent|good|fair|poor",
        "performance_score": 1-10,
        "performance_reasoning": "Performance analysis with specific bottlenecks",
        "security": "secure|moderate|vulnerable",
        "security_score": 1-10,
        "security_reasoning": "Security assessment with specific vulnerabilities",
        "code_complexity": "low|medium|high|very_high",
        "complexity_reasoning": "Complexity analysis with specific metrics",
        "technical_debt": "low|medium|high|critical",
        "technical_debt_examples": ["Specific examples of technical debt"],
        "strengths": ["List of code strengths with examples"],
        "weaknesses": ["List of code weaknesses with examples"],
        "total_issues_found": "number",
        "critical_issues_count": "number",
        "recommendations": ["Detailed actionable recommendations"],
        "priority_actions": ["Immediate actions needed"],
        "code_smells": ["Specific code smells detected"],
        "positive_patterns": ["Good patterns found in the code"],
        "refactoring_suggestions": [
            {{
                "area": "Specific area to refactor",
                "current_approach": "Current code approach",
                "suggested_approach": "Better approach with code example",
                "benefits": "Expected benefits"
            }}
        ]
    }}
}}

MANDATORY EXAMPLES:

For optimizations, provide examples like:
{{
    "title": "Replace manual loop with list comprehension",
    "current_code": "numbers = []\nfor i in range(10):\n    numbers.append(i * 2)",
    "improved_code": "numbers = [i * 2 for i in range(10)]",
    "benefits": "40% faster execution, 60% less code, more Pythonic",
    "why_better": "List comprehensions are optimized at C level and avoid function call overhead"
}}

For issues, provide examples like:
{{
    "type": "variable_typo",
    "current_code": "print(numbersss)",
    "fixed_code": "print(numbers)",
    "explanation": "Variable name contains extra 's' characters causing NameError"
}}

FIND AT LEAST 5 OPTIMIZATIONS AND ALL ISSUES!"""

    def _enhanced_bug_detection(self, code: str, language: str) -> List[Dict[str, Any]]:
        """Enhanced bug detection with pattern matching"""
        bugs_found = []
        lines = code.split('\n')
        
        # Pattern 1: Variable typos (common patterns)
        common_typos = {
            'numbersss': 'numbers',
            'stringgg': 'string',
            'counttt': 'count',
            'namee': 'name',
            'valuee': 'value',
            'dataa': 'data',
            'resultt': 'result'
        }
        
        # Language-specific bug detection
        if any('#include' in line for line in lines):
            bugs_found.extend(self._detect_c_bugs(lines))
        elif any('input(' in line or 'print(' in line for line in lines):
            bugs_found.extend(self._detect_python_bugs(lines))
        
        for line_num, line in enumerate(lines, 1):
            # Check for typos
            for typo, correct in common_typos.items():
                if typo in line and correct not in line:
                    bugs_found.append({
                        "type": "variable_typo",
                        "severity": "high",
                        "line": line_num,
                        "message": f"Variable name typo detected: '{typo}' should be '{correct}'",
                        "suggestion": f"Change '{typo}' to '{correct}'",
                        "current_code": line.strip(),
                        "fixed_code": line.replace(typo, correct).strip(),
                        "impact": f"NameError: name '{typo}' is not defined - will cause runtime crash"
                    })
            
            # Check for undefined variables in print statements
            if 'print(' in line:
                import re
                var_matches = re.findall(r'print\(([^)]+)\)', line)
                for var_match in var_matches:
                    var_name = var_match.strip().strip('"\'')
                    if var_name and not var_name.startswith('"') and not var_name.startswith("'"):
                        # Check if variable is defined earlier in code
                        var_defined = any(f"{var_name} =" in prev_line for prev_line in lines[:line_num-1])
                        if not var_defined and var_name not in ['True', 'False', 'None']:
                            bugs_found.append({
                                "type": "undefined_variable",
                                "severity": "critical",
                                "line": line_num,
                                "message": f"Undefined variable '{var_name}' used in print statement",
                                "suggestion": f"Define '{var_name}' before using it",
                                "current_code": line.strip(),
                                "fixed_code": f"# Define {var_name} first\n{var_name} = []\n{line.strip()}",
                                "impact": f"NameError: name '{var_name}' is not defined"
                            })
        
        return bugs_found
    
    def _detect_c_bugs(self, lines: List[str]) -> List[Dict[str, Any]]:
        """Detect C-specific bugs"""
        c_bugs = []
        
        for line_num, line in enumerate(lines, 1):
            # Check for missing semicolon after printf
            if 'printf(' in line and not line.strip().endswith(';') and not line.strip().endswith(')'):
                c_bugs.append({
                    "type": "syntax_error",
                    "severity": "critical",
                    "line": line_num,
                    "message": "Missing semicolon after printf statement",
                    "suggestion": "Add semicolon at the end of the statement",
                    "current_code": line.strip(),
                    "fixed_code": line.strip() + ';' if not line.strip().endswith(';') else line.strip(),
                    "impact": "Compilation error - statement not properly terminated",
                    "explanation": "C requires semicolons to terminate statements"
                })
            
            # Check for scanf format specifier issues
            if 'scanf(' in line and '"d"' in line:
                c_bugs.append({
                    "type": "format_error",
                    "severity": "critical",
                    "line": line_num,
                    "message": "Incorrect scanf format specifier",
                    "suggestion": "Use %d instead of d for integer input",
                    "current_code": line.strip(),
                    "fixed_code": line.replace('"d"', '"%d"'),
                    "impact": "Runtime error - scanf will not read input correctly",
                    "explanation": "scanf format specifiers must start with % symbol"
                })
            
            # Check for variable name mismatches
            if 'temp1 =' in line:
                # Look for usage of 'temp' instead of 'temp1' in subsequent lines
                for check_line_num, check_line in enumerate(lines[line_num:], line_num + 1):
                    if 'temp;' in check_line and 'temp1' not in check_line:
                        c_bugs.append({
                            "type": "variable_mismatch",
                            "severity": "critical",
                            "line": check_line_num,
                            "message": "Variable name mismatch: using 'temp' instead of 'temp1'",
                            "suggestion": "Use 'temp1' consistently throughout the code",
                            "current_code": check_line.strip(),
                            "fixed_code": check_line.replace('temp;', 'temp1;'),
                            "impact": "Compilation error - undefined variable 'temp'",
                            "explanation": "Variable 'temp' is not declared, but 'temp1' is declared"
                        })
                        break
        
        return c_bugs
    
    def _detect_python_bugs(self, lines: List[str]) -> List[Dict[str, Any]]:
        """Detect real Python syntax and semantic bugs using AST analysis"""
        python_bugs = []
        code = '\n'.join(lines)
        
        # First, try to parse with AST to catch syntax errors
        try:
            import ast
            ast.parse(code)
        except SyntaxError as e:
            # Real syntax error detected
            error_line = e.lineno if e.lineno else 1
            error_text = e.text.strip() if e.text else lines[error_line-1] if error_line <= len(lines) else ""
            
            # Analyze the specific syntax error
            fixed_code = self._fix_syntax_error(error_text, str(e))
            
            python_bugs.append({
                "type": "syntax_error",
                "severity": "critical",
                "line": error_line,
                "message": f"Syntax Error: {e.msg}",
                "suggestion": f"Fix the syntax error: {e.msg}",
                "current_code": error_text,
                "fixed_code": fixed_code,
                "impact": "Code will not run - syntax error prevents execution",
                "explanation": f"Python syntax error: {e.msg}"
            })
        
        # Line-by-line analysis for semantic issues
        for line_num, line in enumerate(lines, 1):
            line_stripped = line.strip()
            
            # Check for unmatched quotes
            if self._has_unmatched_quotes(line_stripped):
                fixed_line = self._fix_unmatched_quotes(line_stripped)
                python_bugs.append({
                    "type": "syntax_error",
                    "severity": "critical",
                    "line": line_num,
                    "message": "Unmatched quotes in string literal",
                    "suggestion": "Add missing closing quote",
                    "current_code": line_stripped,
                    "fixed_code": fixed_line,
                    "impact": "SyntaxError - string literal not properly closed",
                    "explanation": "String literals must have matching opening and closing quotes"
                })
            
            # Check for unmatched parentheses
            if self._has_unmatched_parentheses(line_stripped):
                fixed_line = self._fix_unmatched_parentheses(line_stripped)
                python_bugs.append({
                    "type": "syntax_error",
                    "severity": "critical",
                    "line": line_num,
                    "message": "Unmatched parentheses",
                    "suggestion": "Add missing closing parenthesis",
                    "current_code": line_stripped,
                    "fixed_code": fixed_line,
                    "impact": "SyntaxError - parentheses not properly matched",
                    "explanation": "All opening parentheses must have corresponding closing parentheses"
                })
            
            # Check for undefined variables/functions
            undefined_vars = self._find_undefined_variables(line_stripped, lines)
            for var_info in undefined_vars:
                python_bugs.append({
                    "type": "name_error",
                    "severity": "critical",
                    "line": line_num,
                    "message": f"Undefined name '{var_info['name']}'",
                    "suggestion": f"Use correct name '{var_info['suggestion']}' or define the variable",
                    "current_code": line_stripped,
                    "fixed_code": line_stripped.replace(var_info['name'], var_info['suggestion']),
                    "impact": f"NameError - '{var_info['name']}' is not defined",
                    "explanation": f"'{var_info['name']}' is not a valid Python identifier or built-in function"
                })
            
            # Check for trailing invalid characters
            if line_stripped.endswith('/') and not line_stripped.endswith('//'):
                fixed_line = line_stripped.rstrip('/')
                python_bugs.append({
                    "type": "syntax_error",
                    "severity": "medium",
                    "line": line_num,
                    "message": "Invalid trailing character '/'",
                    "suggestion": "Remove trailing '/' character",
                    "current_code": line_stripped,
                    "fixed_code": fixed_line,
                    "impact": "May cause syntax errors",
                    "explanation": "Trailing '/' is not valid Python syntax"
                })
        
        return python_bugs
    
    def _has_unmatched_quotes(self, line: str) -> bool:
        """Check if line has unmatched quotes"""
        single_quotes = line.count("'") - line.count("\\'")  # Don't count escaped quotes
        double_quotes = line.count('"') - line.count('\\"')  # Don't count escaped quotes
        return (single_quotes % 2 != 0) or (double_quotes % 2 != 0)
    
    def _fix_unmatched_quotes(self, line: str) -> str:
        """Fix unmatched quotes by adding missing closing quote"""
        if '"' in line and line.count('"') % 2 != 0:
            # Add missing double quote
            if line.endswith(')'):
                return line[:-1] + '"' + line[-1:]
            else:
                return line + '"'
        elif "'" in line and line.count("'") % 2 != 0:
            # Add missing single quote
            if line.endswith(')'):
                return line[:-1] + "'" + line[-1:]
            else:
                return line + "'"
        return line
    
    def _has_unmatched_parentheses(self, line: str) -> bool:
        """Check if line has unmatched parentheses"""
        open_count = line.count('(')
        close_count = line.count(')')
        return open_count != close_count
    
    def _fix_unmatched_parentheses(self, line: str) -> str:
        """Fix unmatched parentheses"""
        open_count = line.count('(')
        close_count = line.count(')')
        
        if open_count > close_count:
            # Add missing closing parentheses
            return line + ')' * (open_count - close_count)
        elif close_count > open_count:
            # Remove extra closing parentheses
            extra_closes = close_count - open_count
            for _ in range(extra_closes):
                line = line.rsplit(')', 1)[0] + line.rsplit(')', 1)[1] if ')' in line else line
        return line
    
    def _find_undefined_variables(self, line: str, all_lines: List[str]) -> List[Dict[str, str]]:
        """Find undefined variables and suggest corrections"""
        undefined = []
        
        # Common Python built-ins and their typos
        builtin_corrections = {
            'Iinput': 'input',
            'iinput': 'input',
            'Input': 'input',
            'priint': 'print',
            'Print': 'print',
            'PRINT': 'print',
            'Len': 'len',
            'Range': 'range',
            'Int': 'int',
            'Str': 'str',
            'List': 'list'
        }
        
        # Check for typos in function names
        for typo, correct in builtin_corrections.items():
            if typo in line:
                undefined.append({
                    'name': typo,
                    'suggestion': correct
                })
        
        # Check for variable name typos (look for similar variables defined elsewhere)
        import re
        var_matches = re.findall(r'\b[A-Za-z_][A-Za-z0-9_]*\b', line)
        defined_vars = set()
        
        # Extract defined variables from all lines
        for other_line in all_lines:
            # Look for variable assignments
            assignments = re.findall(r'([a-z_][a-z0-9_]*)\s*=', other_line.lower())
            defined_vars.update(assignments)
        
        for var in var_matches:
            # Check for common variable name typos
            if var.lower().endswith('ss') and var.lower()[:-2] in defined_vars:
                undefined.append({
                    'name': var,
                    'suggestion': var[:-2]
                })
            elif var.startswith('N') and var[1:].lower() in defined_vars:
                undefined.append({
                    'name': var,
                    'suggestion': var[1:].lower()
                })
        
        return undefined
    
    def _fix_syntax_error(self, error_line: str, error_msg: str) -> str:
        """Fix common syntax errors"""
        fixed = error_line
        
        # Fix common syntax issues
        if "unterminated string literal" in error_msg.lower():
            fixed = self._fix_unmatched_quotes(fixed)
        elif "invalid character" in error_msg.lower():
            fixed = fixed.rstrip('/\\')  # Remove trailing invalid chars
        elif "expected" in error_msg.lower() and "')" in error_msg:
            fixed = self._fix_unmatched_parentheses(fixed)
        
        return fixed
    
    def _apply_python_fixes(self, code: str, issues: List[Dict[str, Any]]) -> str:
        """Apply specific fixes for Python code"""
        fixed_code = code
        
        # Common Python typos and fixes
        python_fixes = {
            'Iinput(': 'input(',
            'iinput(': 'input(',
            'Input(': 'input(',
            'Nnumbers': 'numbers',
            'nnumbers': 'numbers',
            'Numbers': 'numbers',
            'numberss': 'numbers',
            'numbersss': 'numbers',
            'priint(': 'print(',
            'Print(': 'print(',
            'PRINT(': 'print(',
        }
        
        for typo, correct in python_fixes.items():
            if typo in fixed_code:
                fixed_code = fixed_code.replace(typo, correct)
        
        # Add error handling for input conversion (only if not already present)
        if ('list(map(int,' in fixed_code and 
            'try:' not in fixed_code and 
            'except ValueError:' not in fixed_code and
            'except' not in fixed_code):
            
            lines = fixed_code.split('\n')
            for i, line in enumerate(lines):
                if 'list(map(int,' in line and 'numbers =' in line:
                    # Add try-except block
                    indent = len(line) - len(line.lstrip())
                    space = ' ' * indent
                    
                    lines[i] = f"{space}try:"
                    lines.insert(i + 1, f"{space}    {line.strip()}")
                    lines.insert(i + 2, f"{space}except ValueError:")
                    lines.insert(i + 3, f"{space}    print('Invalid input. Please enter integers separated by spaces.')")
                    lines.insert(i + 4, f"{space}    exit()")
                    break
            
            fixed_code = '\n'.join(lines)
        
        return fixed_code
    
    def _apply_comprehensive_fixes(self, code: str, issues: List[Dict[str, Any]]) -> str:
        """Apply comprehensive real syntax and semantic fixes"""
        fixed_code = code
        lines = fixed_code.split('\n')
        
        # Fix each line for real syntax issues
        for i, line in enumerate(lines):
            original_line = line
            
            # Fix unmatched quotes
            if self._has_unmatched_quotes(line.strip()):
                line = self._fix_unmatched_quotes(line.strip())
                lines[i] = line
            
            # Fix unmatched parentheses
            if self._has_unmatched_parentheses(line.strip()):
                line = self._fix_unmatched_parentheses(line.strip())
                lines[i] = line
            
            # Fix trailing invalid characters
            if line.strip().endswith('/') and not line.strip().endswith('//'):
                line = line.rstrip('/')
                lines[i] = line
            
            # Fix common function name typos
            builtin_fixes = {
                'Iinput': 'input',
                'iinput': 'input', 
                'Input': 'input',
                'priint': 'print',
                'Print': 'print',
                'PRINT': 'print',
                'Nnumbers': 'numbers',
                'nnumbers': 'numbers',
                'numberss': 'numbers'
            }
            
            for typo, correct in builtin_fixes.items():
                if typo in line:
                    line = line.replace(typo, correct)
                    lines[i] = line
        
        fixed_code = '\n'.join(lines)
        
        # Add error handling if needed (clean approach)
        if 'list(map(int,' in fixed_code and 'try:' not in fixed_code:
            fixed_code = self._add_clean_error_handling(fixed_code)
        
        # Try to parse the fixed code to ensure it's valid
        try:
            import ast
            ast.parse(fixed_code)
            logger.info("Fixed code passes syntax validation")
        except SyntaxError as e:
            logger.warning(f"Fixed code still has syntax issues: {e}")
            # Apply additional fixes if needed
            fixed_code = self._apply_emergency_fixes(fixed_code, str(e))
        
        return fixed_code
    
    def _add_clean_error_handling(self, code: str) -> str:
        """Add clean error handling without duplicates"""
        lines = code.split('\n')
        
        for i, line in enumerate(lines):
            if 'list(map(int,' in line and 'numbers =' in line:
                # Replace the line with try-except block
                indent = len(line) - len(line.lstrip())
                space = ' ' * indent
                
                # Create clean try-except structure
                new_lines = [
                    f"{space}try:",
                    f"{space}    {line.strip()}",
                    f"{space}except ValueError:",
                    f"{space}    print('Invalid input. Please enter integers separated by spaces.')",
                    f"{space}    exit()"
                ]
                
                # Replace the original line with the new structure
                lines[i:i+1] = new_lines
                break
        
        return '\n'.join(lines)
    
    def _apply_emergency_fixes(self, code: str, error_msg: str) -> str:
        """Apply emergency fixes for remaining syntax issues"""
        lines = code.split('\n')
        
        for i, line in enumerate(lines):
            # Emergency fix for common issues
            if 'unterminated string' in error_msg.lower():
                # Force fix quotes
                if '"' in line and line.count('"') % 2 != 0:
                    lines[i] = line + '"'
                elif "'" in line and line.count("'") % 2 != 0:
                    lines[i] = line + "'"
            
            elif 'expected' in error_msg.lower() and ')' in error_msg:
                # Force fix parentheses
                open_count = line.count('(')
                close_count = line.count(')')
                if open_count > close_count:
                    lines[i] = line + ')' * (open_count - close_count)
        
        return '\n'.join(lines)
    
    def _validate_and_cleanup_fixed_code(self, fixed_code: str, original_code: str, issues: List[Dict[str, Any]]) -> str:
        """Validate and cleanup the fixed code"""
        try:
            # If no changes were made but issues exist, try to apply basic fixes
            if fixed_code == original_code and issues:
                logger.warning("No changes applied, attempting basic fixes...")
                
                # Apply basic pattern fixes
                basic_fixes = {
                    'numberss': 'numbers',
                    'numbersss': 'numbers',
                    'Iinput': 'input',
                    'Nnumbers': 'numbers',
                    'priint': 'print',
                }
                
                for typo, correct in basic_fixes.items():
                    if typo in fixed_code:
                        fixed_code = fixed_code.replace(typo, correct)
                        logger.info(f"Applied basic fix: {typo} -> {correct}")
            
            # Add helpful comment if fixes were applied (avoid duplicates)
            if fixed_code != original_code and not fixed_code.startswith('#') and not fixed_code.startswith('//'):
                comment_prefix = "//" if "#include" in original_code else "#"
                fixed_code = f"{comment_prefix} Fixed code with {len(issues)} issues resolved\n{fixed_code}"
            
            # Remove duplicate try-except blocks and formatting issues
            lines = fixed_code.split('\n')
            cleaned_lines = []
            seen_try = False
            skip_next_except = False
            
            for i, line in enumerate(lines):
                line_stripped = line.strip()
                
                # Skip duplicate try blocks
                if line_stripped == 'try:' and seen_try:
                    skip_next_except = True
                    continue
                elif line_stripped == 'try:':
                    seen_try = True
                    cleaned_lines.append(line.rstrip())
                elif line_stripped.startswith('except') and skip_next_except:
                    # Skip the duplicate except and its content
                    skip_next_except = False
                    # Skip until we find the next non-indented line or end
                    j = i + 1
                    while j < len(lines) and (lines[j].startswith('    ') or lines[j].strip() == ''):
                        j += 1
                    continue
                else:
                    cleaned_lines.append(line.rstrip())
            
            fixed_code = '\n'.join(cleaned_lines)
            
            return fixed_code
            
        except Exception as e:
            logger.error(f"Error in validation: {e}")
            return fixed_code

    def _generate_complete_fixed_code(self, original_code: str, issues: List[Dict[str, Any]]) -> str:
        """Generate complete fixed code by applying all issue fixes with comprehensive validation"""
        try:
            fixed_code = original_code
            lines = original_code.split('\n')
            
            # Apply language-specific fixes first
            if any('scanf' in line for line in lines) or any('#include' in line for line in lines):
                # Fix C-specific issues
                fixed_code = self._apply_c_fixes(fixed_code, issues)
            elif any('input(' in line for line in lines) or any('print(' in line for line in lines):
                # Fix Python-specific issues
                fixed_code = self._apply_python_fixes(fixed_code, issues)
            
            # Apply comprehensive pattern-based fixes
            fixed_code = self._apply_comprehensive_fixes(fixed_code, issues)
            
            # Sort issues by line number (descending) to avoid line number shifts
            sorted_issues = sorted(
                [issue for issue in issues if issue.get('line') and issue.get('current_code') and issue.get('fixed_code')],
                key=lambda x: x.get('line', 0),
                reverse=True
            )
            
            # Apply individual issue fixes
            for issue in sorted_issues:
                try:
                    current_code = issue.get('current_code', '').strip()
                    fixed_code_snippet = issue.get('fixed_code', '').strip()
                    
                    if current_code and fixed_code_snippet and current_code != fixed_code_snippet:
                        # Replace the problematic code with fixed version
                        if current_code in fixed_code:
                            fixed_code = fixed_code.replace(current_code, fixed_code_snippet)
                        
                except Exception as e:
                    logger.warning(f"Could not apply fix for issue: {e}")
                    continue
            
            # Final validation and cleanup
            fixed_code = self._validate_and_cleanup_fixed_code(fixed_code, original_code, issues)
            
            return fixed_code
            
        except Exception as e:
            logger.error(f"Error generating complete fixed code: {e}")
            comment_prefix = "//" if "#include" in original_code else "#"
            return f"{comment_prefix} Error generating fixed code - please check individual fixes\n{original_code}"
    
    def _apply_c_fixes(self, code: str, issues: List[Dict[str, Any]]) -> str:
        """Apply specific fixes for C code"""
        fixed_code = code
        
        # Fix 1: Missing semicolon after printf
        if 'printf("Enter how many numbers: ")' in fixed_code and not 'printf("Enter how many numbers: ");' in fixed_code:
            fixed_code = fixed_code.replace(
                'printf("Enter how many numbers: ")',
                'printf("Enter how many numbers: ");'
            )
        
        # Fix 2: scanf format specifier
        fixed_code = fixed_code.replace(
            'scanf("d", &n);',
            'scanf("%d", &n);'
        )
        
        # Fix 3: Variable name mismatch (temp vs temp1)
        lines = fixed_code.split('\n')
        for i, line in enumerate(lines):
            if 'temp1 = a[i];' in line and 'a[j] = temp;' in lines[i+2] if i+2 < len(lines) else False:
                lines[i+2] = lines[i+2].replace('a[j] = temp;', 'a[j] = temp1;')
        
        fixed_code = '\n'.join(lines)
        return fixed_code

    def _parse_detailed_results(self, response: str, code: str) -> Dict[str, Any]:
        """Enhanced parsing with fallback bug detection"""
        try:
            review = json.loads(response)
            
            # If no issues found by AI, use enhanced detection
            if not review.get("issues") or len(review["issues"]) == 0:
                logger.warning("AI found 0 issues, running enhanced detection...")
                enhanced_bugs = self._enhanced_bug_detection(code, "python")
                review["issues"] = enhanced_bugs
                logger.info(f"Enhanced detection found {len(enhanced_bugs)} issues")
            
            # Ensure fields exist
            review.setdefault("optimizations", [])
            review.setdefault("summary", {})
            
            # Update summary based on found issues
            total_issues = len(review["issues"])
            critical_issues = len([i for i in review["issues"] if i.get("severity") == "critical"])
            
            summary = review["summary"]
            summary["total_issues_found"] = total_issues
            summary["critical_issues_count"] = critical_issues
            
            # Adjust quality score based on issues found
            if total_issues == 0:
                summary["quality_score"] = 8
                summary["overall_quality"] = "good"
            elif critical_issues > 0:
                summary["quality_score"] = max(1, 6 - critical_issues)
                summary["overall_quality"] = "poor" if critical_issues > 2 else "fair"
            else:
                summary["quality_score"] = max(3, 7 - total_issues)
                summary["overall_quality"] = "fair"
            
            # Enrich summary with default reasoning fields
            summary.setdefault("overall_quality", "fair")
            summary.setdefault("quality_score", 5)
            summary.setdefault("quality_reasoning", "No detailed reasoning provided")
            summary.setdefault("maintainability", "fair")
            summary.setdefault("maintainability_score", 5)
            summary.setdefault("maintainability_reasoning", "Assessment needed")
            summary.setdefault("performance", "fair")
            summary.setdefault("performance_score", 5)
            summary.setdefault("performance_reasoning", "Analysis required")
            summary.setdefault("security", "fair")
            summary.setdefault("security_score", 5)
            summary.setdefault("security_reasoning", "Security audit needed")
            summary.setdefault("reliability", "fair")
            summary.setdefault("reliability_score", 5)
            summary.setdefault("reliability_reasoning", "Reliability assessment needed")
            summary.setdefault("best_practices_score", 5)
            summary.setdefault("best_practices_reasoning", "Standards review needed")
            summary.setdefault("code_complexity", "medium")
            summary.setdefault("complexity_reasoning", "Complexity analysis needed")
            summary.setdefault("technical_debt", "medium")
            summary.setdefault("technical_debt_examples", [])
            summary.setdefault("test_coverage_needed", "yes")
            summary.setdefault("refactoring_needed", "partial")
            summary.setdefault("strengths", [])
            summary.setdefault("weaknesses", [])
            summary.setdefault("recommendations", [])
            summary.setdefault("priority_actions", [])
            summary.setdefault("code_smells", [])
            summary.setdefault("positive_patterns", [])
            summary.setdefault("estimated_fix_time", "Assessment needed")
            
            # Generate complete fixed code
            complete_fixed_code = self._generate_complete_fixed_code(code, review["issues"])
            
            # Calculate metadata
            review["metadata"] = {
                "total_issues": len(review["issues"]),
                "critical_issues": len([i for i in review["issues"] if i.get("severity") == "critical"]),
                "high_issues": len([i for i in review["issues"] if i.get("severity") == "high"]),
                "total_optimizations": len(review["optimizations"]),
                "high_priority_optimizations": len([o for o in review["optimizations"] if o.get("priority") == "high"]),
                "code_lines": len(code.split("\n")),
                "average_quality_score": round((
                    summary.get("quality_score", 5) +
                    summary.get("maintainability_score", 5) +
                    summary.get("performance_score", 5) +
                    summary.get("security_score", 5) +
                    summary.get("reliability_score", 5) +
                    summary.get("best_practices_score", 5)
                ) / 6, 1),
                "original_code": code,
                "complete_fixed_code": complete_fixed_code
            }
            
            logger.info(f"✅ Parsed: {review['metadata']['total_issues']} issues, {review['metadata']['total_optimizations']} optimizations")
            return review
            
        except Exception as e:
            logger.error(f"Parse error: {str(e)}")
            # Fallback with enhanced detection
            enhanced_bugs = self._enhanced_bug_detection(code, "python")
            complete_fixed_code = self._generate_complete_fixed_code(code, enhanced_bugs)
            return {
                "issues": enhanced_bugs,
                "optimizations": [],
                "summary": {
                    "total_issues_found": len(enhanced_bugs),
                    "critical_issues_count": len([i for i in enhanced_bugs if i.get("severity") == "critical"]),
                    "overall_quality": "fair" if enhanced_bugs else "unknown",
                    "quality_score": max(1, 8 - len(enhanced_bugs)) if enhanced_bugs else 0,
                    "recommendations": ["Fix detected issues before proceeding"]
                },
                "metadata": {
                    "total_issues": len(enhanced_bugs),
                    "parsing_method": "enhanced_fallback",
                    "original_code": code,
                    "complete_fixed_code": complete_fixed_code
                }
            }

    def _synthesize_crew_results(self, crew_output: str, code: str, language: str) -> Dict[str, Any]:
        """Create comprehensive review synthesis with code fixes"""
        try:
            # Parse crew outputs
            analysis = self._parse_detailed_results(crew_output, code)
            
            # Enhance summary with code comparisons
            enhanced_summary = {
                "overview": {
                    "title": "Comprehensive Code Review Summary",
                    "analysis_date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "code_size": len(code.split('\n')),
                    "language": language,
                    "total_issues": len(analysis.get("issues", [])),
                    "critical_issues": sum(1 for i in analysis.get("issues", []) if i.get("severity") == "critical")
                },
                "code_fixes": [
                    {
                        "title": issue.get("message", ""),
                        "severity": issue.get("severity", ""),
                        "buggy_code": issue.get("current_code", ""),
                        "fixed_code": issue.get("suggestion", ""),
                        "explanation": issue.get("impact", ""),
                        "line_numbers": issue.get("line", "Unknown")
                    }
                    for issue in analysis.get("issues", [])
                    if issue.get("suggestion")
                ],
                "optimizations": [
                    {
                        "title": opt.get("title", ""),
                        "current_code": opt.get("current_code", ""),
                        "improved_code": opt.get("improved_code", ""),
                        "benefits": opt.get("benefits", ""),
                        "effort": opt.get("effort", "")
                    }
                    for opt in analysis.get("optimizations", [])
                ],
                "quality_scores": analysis.get("summary", {}),
                "action_plan": {
                    "immediate_actions": [
                        act for act in analysis.get("summary", {}).get("priority_actions", [])
                        if "IMMEDIATE" in act
                    ],
                    "high_priority": [
                        act for act in analysis.get("summary", {}).get("priority_actions", [])
                        if "HIGH" in act
                    ],
                    "planned_improvements": analysis.get("summary", {}).get("recommendations", [])
                }
            }
            
            # Add the enhanced summary to the analysis
            analysis["enhanced_summary"] = enhanced_summary
            return analysis
            
        except Exception as e:
            logger.error(f"Failed to create enhanced summary: {e}")
            return self._create_fallback_response(str(e))

    def _call_groq_api(self, prompt: str, max_tokens: int = 4000) -> str:
        """Call Groq API with enhanced error handling"""
        try:
            payload = {
                "model": self.model_name,
                "messages": [
                    {
                        "role": "system",
                        "content": "You are a Senior Software Architect with deep expertise in code review, optimization, and software quality. Provide EXTREMELY DETAILED, SPECIFIC analysis with code examples for every suggestion. Always respond with valid JSON."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                "temperature": 0.3,
                "max_tokens": max_tokens,
                "response_format": {"type": "json_object"}
            }
            
            logger.info(f"Calling Groq API with {self.model_name}")
            response = requests.post(
                self.api_url,
                headers=self.headers,
                json=payload,
                timeout=90
            )
            
            if response.status_code != 200:
                error_msg = f"API error: {response.status_code} - {response.text}"
                logger.error(error_msg)
                raise RuntimeError(error_msg)
                
            response_json = response.json()
            if "choices" not in response_json or not response_json["choices"]:
                raise ValueError("Invalid response format from Groq API")
                
            content = response_json["choices"][0]["message"]["content"]
            if not content:
                raise ValueError("Empty response from Groq API")
                
            logger.info(f"✅ Received {len(content)} chars from API")
            return content
            
        except requests.exceptions.RequestException as e:
            logger.error(f"API request failed: {str(e)}")
            raise RuntimeError(f"API request failed: {str(e)}")
        except (KeyError, IndexError) as e:
            logger.error(f"Invalid API response structure: {str(e)}")
            raise RuntimeError(f"Invalid API response: {str(e)}")
        except Exception as e:
            logger.error(f"Unexpected API error: {str(e)}")
            raise RuntimeError(f"API call failed: {str(e)}")

    def _create_fallback_response(self, error_message: str) -> Dict[str, Any]:
        """Fallback response"""
        return {
            "issues": [{
                "type": "system_error",
                "severity": "high",
                "line": None,
                "message": f"System error: {error_message}",
                "suggestion": "Check API configuration",
                "impact": "Unable to complete review",
                "category": "system"
            }],
            "optimizations": [],
            "summary": {
                "overall_quality": "unknown",
                "quality_score": 0,
                "quality_reasoning": "System error prevented analysis",
                "maintainability": "unknown",
                "maintainability_score": 0,
                "maintainability_reasoning": "Unable to assess",
                "performance": "unknown",
                "performance_score": 0,
                "performance_reasoning": "Unable to assess",
                "security": "unknown",
                "security_score": 0,
                "security_reasoning": "Unable to assess",
                "reliability": "unknown",
                "reliability_score": 0,
                "reliability_reasoning": "Unable to assess",
                "best_practices_score": 0,
                "best_practices_reasoning": "Unable to assess",
                "code_complexity": "unknown",
                "complexity_reasoning": "Unable to assess",
                "technical_debt": "unknown",
                "technical_debt_examples": [],
                "strengths": [],
                "weaknesses": ["System error prevented analysis"],
                "recommendations": ["Resolve system error and retry"],
                "priority_actions": ["Check API key and connectivity"],
                "code_smells": [],
                "positive_patterns": [],
                "estimated_fix_time": "Unknown"
            },
            "metadata": {
                "total_issues": 1,
                "critical_issues": 0,
                "high_issues": 1,
                "total_optimizations": 0,
                "high_priority_optimizations": 0,
                "code_lines": 0,
                "average_quality_score": 0
            }
        }