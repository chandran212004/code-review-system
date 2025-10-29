"""
LangChain prompt template for Optimization Agent
"""
from langchain.prompts import PromptTemplate


OPTIMIZATION_PROMPT = PromptTemplate(
    input_variables=["code", "language", "code_analysis", "bugs_found"],
    template="""You are an expert code optimization specialist for {language} programming.

PREVIOUS ANALYSIS:
{code_analysis}

BUGS FOUND:
{bugs_found}

CODE TO OPTIMIZE:
```{language}
{code}
```

Your task is to suggest improvements for performance, readability, and best practices.

Focus on:

1. **Performance Optimizations**:
   - Algorithm efficiency improvements
   - Better data structures
   - Reduced time/space complexity
   - Caching opportunities

2. **Readability Improvements**:
   - Better variable/function names
   - Code formatting
   - Simplified logic
   - Reduced nesting

3. **Best Practices**:
   - Design patterns
   - SOLID principles
   - DRY (Don't Repeat Yourself)
   - Proper error handling

4. **Security Enhancements**:
   - Input validation
   - SQL injection prevention
   - XSS prevention
   - Secure data handling

5. **Maintainability**:
   - Code documentation
   - Type hints/annotations
   - Modular design
   - Test coverage

For EACH optimization, provide:
- Category (performance/readability/security/maintainability)
- Specific suggestion
- Code example (if applicable)
- Impact level (high/medium/low)

Return your findings in this JSON format:
{{
  "optimizations": [
    {{
      "category": "performance|readability|security|maintainability",
      "suggestion": "description",
      "code_example": "example code or null",
      "impact": "high|medium|low"
    }}
  ]
}}

If no optimizations needed, return: {{"optimizations": []}}

OPTIMIZATION SUGGESTIONS:"""
)