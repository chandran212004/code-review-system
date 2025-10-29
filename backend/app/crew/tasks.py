"""
Tasks for the code review agents using CrewAI
"""
from crewai import Task
from typing import Dict, Any

class CodeReviewTasks:
    """Factory class for creating code review tasks"""
    
    @staticmethod
    def code_reading_task(agent, code: str, language: str) -> Task:
        """Task for reading and understanding code"""
        return Task(
            description=f"""
            Analyze the following {language} code and provide a comprehensive understanding:
            
            Code to analyze:
            ```{language}
            {code}
            ```
            
            Your analysis should include:
            1. Overall purpose and functionality of the code
            2. Main components (functions, classes, modules)
            3. Code structure and organization
            4. Dependencies and imports used
            5. Input/output behavior
            6. Key algorithms or logic patterns
            
            Provide a clear, structured summary that will help other agents understand the code.
            """,
            agent=agent,
            expected_output="A detailed structural analysis of the code including purpose, components, and organization"
        )
    
    @staticmethod
    def bug_detection_task(agent, code: str, language: str) -> Task:
        """Task for detecting bugs and issues"""
        return Task(
            description=f"""
            Thoroughly analyze the following {language} code for potential bugs, errors, and issues:
            
            Code to analyze:
            ```{language}
            {code}
            ```
            
            Look for:
            1. Syntax errors or typos
            2. Logical errors and edge cases
            3. Potential runtime exceptions
            4. Security vulnerabilities
            5. Resource leaks or memory issues
            6. Concurrency issues (if applicable)
            7. Input validation problems
            8. Error handling gaps
            
            For each issue found, provide:
            - Issue type and severity (Critical, High, Medium, Low)
            - Line number (if applicable)
            - Clear description of the problem
            - Potential impact
            - Suggested fix
            
            Return findings in JSON format with this structure:
            {{
                "issues": [
                    {{
                        "type": "issue_type",
                        "severity": "severity_level",
                        "line": line_number,
                        "message": "description",
                        "suggestion": "how_to_fix"
                    }}
                ]
            }}
            """,
            agent=agent,
            expected_output="JSON formatted list of bugs and issues with severity levels and fix suggestions"
        )
    
    @staticmethod
    def optimization_task(agent, code: str, language: str) -> Task:
        """Task for suggesting optimizations"""
        return Task(
            description=f"""
            Analyze the following {language} code for optimization opportunities:
            
            Code to analyze:
            ```{language}
            {code}
            ```
            
            Focus on:
            1. Performance improvements (algorithm efficiency, data structures)
            2. Code readability and clarity
            3. Maintainability enhancements
            4. Best practices adherence
            5. Design pattern applications
            6. Code duplication reduction
            7. Resource usage optimization
            8. Coding standards compliance
            
            For each optimization, provide:
            - Type of optimization
            - Description of the improvement
            - Before/after code examples (if applicable)
            - Expected benefits
            
            Return findings in JSON format:
            {{
                "optimizations": [
                    {{
                        "type": "optimization_type",
                        "description": "detailed_description",
                        "before": "current_code_snippet",
                        "after": "improved_code_snippet",
                        "benefits": "expected_improvements"
                    }}
                ]
            }}
            """,
            agent=agent,
            expected_output="JSON formatted list of optimization suggestions with before/after examples"
        )
    
    @staticmethod
    def review_synthesis_task(agent, code: str, language: str) -> Task:
        """Task for synthesizing all feedback into final review"""
        return Task(
            description=f"""
            Create a comprehensive code review report by synthesizing all previous analysis.
            
            Original code:
            ```{language}
            {code}
            ```
            
            Based on the analysis from other agents, create a final review that includes:
            
            1. Executive Summary
               - Overall code quality assessment
               - Key strengths and weaknesses
               - Priority recommendations
            
            2. Detailed Findings Summary
               - Critical issues that must be addressed
               - Important optimizations to consider
               - Minor improvements for better practices
            
            3. Quality Metrics
               - Overall quality score (1-10)
               - Maintainability assessment
               - Performance evaluation
               - Security assessment
            
            4. Action Items
               - Prioritized list of recommended changes
               - Estimated effort for each improvement
            
            Return the summary in JSON format:
            {{
                "summary": {{
                    "overall_quality": "assessment",
                    "maintainability": "score",
                    "performance": "evaluation",
                    "security": "assessment",
                    "recommendations": ["list", "of", "key", "recommendations"],
                    "priority_issues": ["critical", "issues"],
                    "quality_score": score_out_of_10
                }}
            }}
            """,
            agent=agent,
            expected_output="JSON formatted comprehensive review summary with quality metrics and recommendations"
        )
