"""
Bug Finder Agent - Detects potential bugs and errors
"""
from crewai import Agent
from langchain_groq import ChatGroq
from app.config import settings


def create_bug_finder_agent() -> Agent:
    """
    Create the Bug Finder Agent
    
    Returns:
        Configured CrewAI Agent
    """
    llm = ChatGroq(
        api_key=settings.GROQ_API_KEY,
        model=settings.GROQ_MODEL,
        temperature=0.2,  # Slightly higher for creative bug finding
    )
    
    agent = Agent(
        role="Bug Detection Specialist",
        goal="Identify all potential bugs, errors, and issues in the code that could cause problems",
        backstory="""You are a meticulous bug detection specialist with expertise 
        in identifying syntax errors, logic flaws, runtime issues, and common 
        pitfalls across all major programming languages. You have an eye for detail 
        and can spot issues that others might miss. Your thorough analysis has 
        prevented countless production bugs.""",
        verbose=True,
        allow_delegation=False,
        llm=llm,
    )
    
    return agent    