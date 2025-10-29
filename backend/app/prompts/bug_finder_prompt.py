"""
LangChain prompt template for Bug Finder Agent
"""
from langchain.prompts import PromptTemplate


BUG_FINDER_PROMPT = PromptTemplate(
    input_variables=["code", "language", "code_analysis"],
    template="""You are an expert bug detection specialist for {language} programming.

PREVIOUS ANALYSIS:
{code_analysis}

CODE TO REVIEW:
```{language}
{code}
```

Your task is to identify potential bugs, errors, and issues in this code.

Focus on:

1. **Syntax Errors**: Any syntax mistakes or invalid code constructs

2. **Logic Errors**: 
   - Incorrect conditions or loops
   - Off-by-one errors
   - Incorrect operator usage

3. **Runtime Errors**:
   - Potential null/undefined references
   - Division by zero
   - Array/list index out of bounds
   - Type mismatches

4. **Common Pitfalls**:
   - Memory leaks
   - Resource handling issues
   - Concurrency problems
   - Error handling gaps

5. **Anti-patterns**: Code patterns that are known to cause problems

For EACH issue found, provide:
- Issue type (error/warning/info)
- Specific line number (if identifiable)
- Clear description of the problem
- Severity level (critical/high/medium/low)
- Suggested fix

Return your findings in this JSON format:
{{
  "issues": [
    {{
      "type": "error|warning|info",
      "message": "description",
      "line": number or null,
      "severity": "critical|high|medium|low",
      "suggestion": "how to fix"
    }}
  ]
}}

If no issues are found, return: {{"issues": []}}

BUG ANALYSIS:"""
)