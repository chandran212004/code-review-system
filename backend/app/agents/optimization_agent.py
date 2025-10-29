"""
Optimization Agent - Suggests performance and code quality improvements
"""
from crewai import Agent
from langchain_groq import ChatGroq
from app.config import settings


def create_optimization_agent() -> Agent:
    """
    Create the Optimization Agent
    
    Returns:
        Configured CrewAI Agent
    """
    llm = ChatGroq(
        api_key=settings.GROQ_API_KEY,
        model=settings.GROQ_MODEL,
        temperature=0.3,  # Higher temperature for creative suggestions
    )
    
    agent = Agent(
        role="Code Optimization Expert",
        goal="Suggest improvements for performance, readability, security, and adherence to best practices",
        backstory="""You are a senior software architect and performance optimization 
        expert. You have deep knowledge of design patterns, SOLID principles, and 
        language-specific best practices. You focus on making code faster, cleaner, 
        more secure, and maintainable. Your suggestions have improved the performance 
        of countless applications.""",
        verbose=True,
        allow_delegation=False,
        llm=llm,
    )
    
    return agent