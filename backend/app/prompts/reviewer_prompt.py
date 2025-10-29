"""
LangChain prompt template for Reviewer Agent
"""
from langchain.prompts import PromptTemplate


REVIEWER_PROMPT = PromptTemplate(
    input_variables=["code", "language", "code_analysis", "bugs_found", "optimizations"],
    template="""You are a senior code reviewer providing final assessment and recommendations.

CODE REVIEWED:
```{language}
{code}
```

CODE ANALYSIS:
{code_analysis}

BUGS FOUND:
{bugs_found}

OPTIMIZATIONS SUGGESTED:
{optimizations}

Your task is to synthesize all the findings into a comprehensive final review.

Provide:

1. **Overall Quality Assessment**: Rate as excellent/good/fair/needs improvement

2. **Key Points**: 3-5 most important observations (both positive and negative)

3. **Quality Score**: Rate from 0-10 based on:
   - Correctness (bugs found)
   - Code quality (structure, readability)
   - Best practices adherence
   - Security considerations
   - Performance

4. **Final Recommendation**: Clear action items for the developer

Be constructive, specific, and actionable in your feedback.

Return your review in this JSON format:
{{
  "summary": {{
    "overall_quality": "excellent|good|fair|needs improvement",
    "key_points": ["point 1", "point 2", "point 3"],
    "rating": number (0-10),
    "recommendation": "final recommendation text"
  }}
}}

FINAL REVIEW:"""
)