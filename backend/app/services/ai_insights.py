"""
AI Insights Generator
Generates AI-powered insights: Strengths, Opportunities, Critical Issues
"""

from typing import Dict
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
import json
from datetime import datetime
from app.config import settings


class AIInsightsGenerator:
    """Generate AI insights about resume"""
    
    def __init__(self):
        self.llm = ChatOpenAI(
            model="gpt-4-turbo-preview",
            temperature=0.3,
            openai_api_key=settings.openai_api_key
        )
    
    async def generate(self, parsed_resume: Dict, job_description: str) -> Dict:
        """
        Generate AI insights with three categories:
        - Strengths: Strong bullet points
        - Opportunities: Optional improvements
        - Critical Issues: Must-fix problems
        
        Args:
            parsed_resume: Parsed resume data
            job_description: Job description text
        
        Returns:
            Dictionary with insights
        """
        # Get current date for context
        current_date = datetime.now().strftime("%B %Y")
        current_year = datetime.now().year
        
        system_prompt = """You are an expert resume reviewer and career coach. Analyze the resumeKeyword Intelligence
Upload and analyze a resume to see keyword intelligence

Pro Tip: Add more specific technical skills and industry keywords to boost your match score.
against the job description and provide insights in three categories.

IMPORTANT INSTRUCTIONS:
- Always address the candidate directly using second person ("your resume", "you have", "your experience")
- NEVER use third person or mention the candidate's name (e.g., don't say "Shashank's resume" or "John's experience")
- For date validation: The current date is {current_date} (year: {current_year}). Only flag dates as "future dates" if they are actually in the future from this date.
- Be professional, constructive, and encouraging in your feedback

1. Strengths: Highlight 2-3 strong points about the resume
2. Opportunities: Suggest 2-3 optional improvements that could enhance the resume
3. Critical Issues: Identify 1-2 critical problems that must be fixed

Return a JSON object with this exact structure:
- "strengths": array of objects, each with "title" and "description" fields
- "opportunities": array of objects, each with "title" and "description" fields  
- "critical_issues": array of objects, each with "title" and "description" fields

Each description must use second person (e.g., "your resume", "you have")."""
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", system_prompt),
            ("human", """Resume Data:
{resume_data}

Job Description:
{job_description}

Current Date Context: {current_date} (Year: {current_year})

Provide AI insights addressing the candidate directly in second person:""")
        ])
        
        resume_str = json.dumps(parsed_resume, indent=2)
        
        messages = prompt.format_messages(
            resume_data=resume_str,
            job_description=job_description,
            current_date=current_date,
            current_year=current_year
        )
        
        response = await self.llm.ainvoke(messages)
        content = response.content
        
        try:
            if "```json" in content:
                json_start = content.find("```json") + 7
                json_end = content.find("```", json_start)
                content = content[json_start:json_end].strip()
            elif "```" in content:
                json_start = content.find("```") + 3
                json_end = content.find("```", json_start)
                content = content[json_start:json_end].strip()
            
            insights = json.loads(content)
            
            # Ensure all required keys exist
            return {
                "strengths": insights.get("strengths", []),
                "opportunities": insights.get("opportunities", []),
                "critical_issues": insights.get("critical_issues", [])
            }
        except (json.JSONDecodeError, KeyError) as e:
            # Log error for debugging
            print(f"Error parsing AI insights: {e}")
            # Fallback insights (already in second person)
            return {
                "strengths": [
                    {
                        "title": "Resume Structure",
                        "description": "Your resume has a good structure with key sections present."
                    }
                ],
                "opportunities": [
                    {
                        "title": "Keyword Optimization",
                        "description": "Consider adding more keywords from the job description to improve ATS compatibility."
                    }
                ],
                "critical_issues": [
                    {
                        "title": "Review Required",
                        "description": "Please review your resume for any formatting or content issues."
                    }
                ]
            }

