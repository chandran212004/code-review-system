"""
Code Reader Agent - Analyzes and understands code structure
"""
from crewai import Agent
from langchain_groq import ChatGroq
from app.config import settings


def create_code_reader_agent() -> Agent:
    """
    Create the Code Reader Agent
    
    Returns:
        Configured CrewAI Agent
    """
    llm = ChatGroq(
        api_key=settings.GROQ_API_KEY,
        model=settings.GROQ_MODEL,
        temperature=0.1,  # Low temperature for consistent analysis
    )
    
    agent = Agent(
        role="Code Analyst",
        goal="Thoroughly analyze and understand the structure, purpose, and functionality of submitted code",
        backstory="""You are an expert code analyst with 15+ years of experience 
        across multiple programming languages. You excel at quickly understanding 
        code structure, identifying key components, and explaining complex logic 
        in simple terms. Your analysis forms the foundation for other team members 
        to review the code effectively.""",
        verbose=True,
        allow_delegation=False,
        llm=llm,
    )
    
    return agent