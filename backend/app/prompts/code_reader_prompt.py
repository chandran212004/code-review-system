"""
LangChain prompt template for Code Reader Agent
"""
from langchain.prompts import PromptTemplate


CODE_READER_PROMPT = PromptTemplate(
    input_variables=["code", "language"],
    template="""You are an expert code analyst specializing in {language} programming.

Your task is to thoroughly analyze the following code and provide a comprehensive understanding.

CODE TO ANALYZE:
```{language}
{code}
```

Please provide a detailed analysis covering:

1. **Purpose & Functionality**: What does this code do? What problem does it solve?

2. **Code Structure**: 
   - Main components (functions, classes, methods)
   - Key variables and data structures
   - Control flow and logic patterns

3. **Dependencies**: What external libraries or modules are used?

4. **Complexity Assessment**: Evaluate the complexity level (simple, moderate, complex)

5. **Code Quality Indicators**:
   - Is the code well-structured?
   - Are naming conventions clear?
   - Is there proper separation of concerns?

Provide your analysis in a clear, structured format that will help other agents review this code effectively.

ANALYSIS:"""
)