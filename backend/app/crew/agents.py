"""
Specialized agents for code review using CrewAI
"""
from crewai import Agent
from langchain_groq import ChatGroq
from app.config import settings
import logging

logger = logging.getLogger(__name__)

def get_llm():
    """Get configured LLM instance for CrewAI"""
    if settings.GROQ_API_KEY and settings.GROQ_API_KEY != "your_groq_api_key_here":
        try:
            import os
            
            # Clear any conflicting environment variables
            env_vars_to_clear = ['OPENAI_API_KEY', 'ANTHROPIC_API_KEY', 'COHERE_API_KEY']
            for var in env_vars_to_clear:
                if var in os.environ:
                    del os.environ[var]
            
            # Set Groq environment variables
            os.environ["GROQ_API_KEY"] = settings.GROQ_API_KEY
            
            # For CrewAI compatibility, try different approaches
            try:
                # Method 1: Direct ChatGroq
                llm = ChatGroq(
                    groq_api_key=settings.GROQ_API_KEY,
                    model_name="llama-3.1-8b-instant",
                    temperature=0.1
                )
                logger.info("✅ Groq LLM initialized for CrewAI (Direct)")
                return llm
            except Exception as e1:
                logger.warning(f"Direct ChatGroq failed: {e1}")
                
                # Method 2: String-based model specification for CrewAI
                try:
                    return "groq/llama-3.1-8b-instant"
                except Exception as e2:
                    logger.warning(f"String model failed: {e2}")
                    return None
                    
        except Exception as e:
            logger.error(f"Failed to initialize Groq LLM: {e}")
            return None
    else:
        logger.warning("No valid Groq API key found")
        return None

class CodeReviewAgents:
    """Factory class for creating specialized code review agents"""
    
    def __init__(self):
        self.llm = get_llm()
    
    def code_reader_agent(self) -> Agent:
        """Agent that reads and understands code structure"""
        return Agent(
            role="Code Reader Specialist",
            goal="Analyze and understand the structure, purpose, and functionality of submitted code",
            backstory="""You are an expert code reader with years of experience in multiple 
            programming languages. You excel at quickly understanding code structure, identifying 
            the main components, functions, classes, and overall architecture. You provide clear 
            summaries of what the code does and how it's organized.""",
            verbose=True,
            allow_delegation=False,
            llm=self.llm
        )
    
    def bug_finder_agent(self) -> Agent:
        """Agent that detects potential bugs and issues"""
        return Agent(
            role="Bug Detection Expert",
            goal="Identify potential bugs, syntax errors, logical issues, and security vulnerabilities",
            backstory="""You are a meticulous bug hunter with extensive experience in debugging 
            and code analysis. You have a keen eye for spotting potential issues including syntax 
            errors, logical flaws, security vulnerabilities, edge cases, and common programming 
            mistakes. You provide detailed explanations of issues and their potential impact.""",
            verbose=True,
            allow_delegation=False,
            llm=self.llm
        )
    
    def optimization_agent(self) -> Agent:
        """Agent that suggests performance and readability improvements"""
        return Agent(
            role="Code Optimization Specialist",
            goal="Suggest improvements for performance, readability, maintainability, and best practices",
            backstory="""You are a performance optimization expert and clean code advocate. 
            You specialize in identifying opportunities to improve code efficiency, readability, 
            and maintainability. You suggest better algorithms, cleaner syntax, proper design 
            patterns, and adherence to coding standards and best practices.""",
            verbose=True,
            allow_delegation=False,
            llm=self.llm
        )
    
    def reviewer_agent(self) -> Agent:
        """Agent that synthesizes all feedback into a comprehensive review"""
        return Agent(
            role="Senior Code Reviewer",
            goal="Synthesize all analysis into a comprehensive, actionable code review report",
            backstory="""You are a senior software engineer and code review expert with years 
            of experience leading development teams. You excel at synthesizing technical feedback 
            from multiple sources into clear, actionable reports. You prioritize issues by severity, 
            provide constructive feedback, and create comprehensive summaries that help developers 
            improve their code quality.""",
            verbose=True,
            allow_delegation=False,
            llm=self.llm
        )
