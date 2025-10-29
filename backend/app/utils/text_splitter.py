"""
Text splitting utilities for handling large code files
"""
from langchain.text_splitter import RecursiveCharacterTextSplitter
from typing import List


def split_code(code: str, chunk_size: int = 3000, chunk_overlap: int = 200) -> List[str]:
    """
    Split large code files into manageable chunks for LLM processing
    
    Args:
        code: Source code to split
        chunk_size: Maximum characters per chunk
        chunk_overlap: Overlap between chunks to maintain context
        
    Returns:
        List of code chunks
    """
    # Create text splitter with code-aware separators
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        length_function=len,
        separators=[
            "\n\n",  # Double newlines (function/class boundaries)
            "\n",    # Single newlines
            " ",     # Spaces
            "",      # Characters
        ]
    )
    
    chunks = text_splitter.split_text(code)
    return chunks


def estimate_tokens(text: str) -> int:
    """
    Estimate token count for text (rough approximation)
    
    Args:
        text: Text to estimate
        
    Returns:
        Estimated token count
    """
    # Rough estimation: ~4 characters per token
    return len(text) // 4


def should_split_code(code: str, max_tokens: int = 6000) -> bool:
    """
    Determine if code should be split based on size
    
    Args:
        code: Source code to check
        max_tokens: Maximum tokens before splitting
        
    Returns:
        True if code should be split
    """
    estimated_tokens = estimate_tokens(code)
    return estimated_tokens > max_tokens