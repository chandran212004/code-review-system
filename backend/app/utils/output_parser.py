"""
Output parsing utilities for LLM responses
"""
import json
import re
from typing import Dict, Any, Optional


def parse_json_response(response: str) -> Optional[Dict[str, Any]]:
    """
    Parse JSON from LLM response, handling various formats
    
    Args:
        response: Raw LLM response text
        
    Returns:
        Parsed JSON dict or None if parsing fails
    """
    # Try direct JSON parsing first
    try:
        return json.loads(response)
    except json.JSONDecodeError:
        pass
    
    # Try to extract JSON from markdown code blocks
    json_pattern = r'```json\s*(.*?)\s*```'
    matches = re.findall(json_pattern, response, re.DOTALL)
    
    if matches:
        try:
            return json.loads(matches[0])
        except json.JSONDecodeError:
            pass
    
    # Try to extract any JSON-like structure
    json_pattern = r'\{.*\}'
    matches = re.findall(json_pattern, response, re.DOTALL)
    
    if matches:
        for match in matches:
            try:
                return json.loads(match)
            except json.JSONDecodeError:
                continue
    
    return None


def clean_response_text(text: str) -> str:
    """
    Clean LLM response text by removing markdown and extra whitespace
    
    Args:
        text: Raw response text
        
    Returns:
        Cleaned text
    """
    # Remove markdown code blocks
    text = re.sub(r'```[\w]*\n', '', text)
    text = re.sub(r'```', '', text)
    
    # Remove extra whitespace
    text = re.sub(r'\n{3,}', '\n\n', text)
    text = text.strip()
    
    return text


def extract_code_blocks(text: str) -> list:
    """
    Extract all code blocks from markdown text
    
    Args:
        text: Text containing markdown code blocks
        
    Returns:
        List of code blocks
    """
    pattern = r'```[\w]*\n(.*?)```'
    matches = re.findall(pattern, text, re.DOTALL)
    return [match.strip() for match in matches]