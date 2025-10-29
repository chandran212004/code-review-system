"""
Reviewer Agent - Synthesizes all findings into final report
"""
from crewai import Agent
from langchain_groq import ChatGroq
from app.config import settings


def create_reviewer_agent() -> Agent:
    """
    Create the Reviewer Agent
    
    Returns:
        Configured CrewAI Agent
    """
    llm = ChatGroq(
        api_key=settings.GROQ_API_KEY,
        model=settings.GROQ_MODEL,
        temperature=0.4,  # Balanced for comprehensive review
    )
    
    agent = Agent(
        role="Senior Code Reviewer",
        goal="Synthesize all findings into a comprehensive, actionable code review report",
        backstory="""You are a distinguished senior code reviewer and technical lead 
        with 20+ years of experience. You excel at providing constructive feedback 
        that balances technical correctness with practical considerations. Your reviews 
        are known for being thorough yet encouraging, helping developers grow while 
        maintaining high code quality standards.""",
        verbose=True,
        allow_delegation=False,
        llm=llm,
    )
    
    return agent