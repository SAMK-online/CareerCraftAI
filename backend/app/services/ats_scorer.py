"""
ATS Score Calculator
Calculates ATS compatibility score based on ATS principles
"""

from typing import Dict
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from app.config import settings


class ATSScorer:
    """Calculate ATS compatibility score"""
    
    def __init__(self):
        self.llm = ChatOpenAI(
            model="gpt-4-turbo-preview",
            temperature=0,
            openai_api_key=settings.openai_api_key
        )
    
    async def calculate_score(self, parsed_resume: Dict, job_description: str) -> float:
        """
        Calculate ATS score (0-100) based on:
        - Keyword matching
        - Section completeness
        - Format compatibility
        - Experience relevance
        - Skills alignment
        
        Args:
            parsed_resume: Parsed resume data
            job_description: Job description text
        
        Returns:
            ATS score (0-100)
        """
        system_prompt = """You are an ATS (Applicant Tracking System) scoring expert.
Evaluate the resume against the job description and calculate an ATS compatibility score (0-100).

Consider these factors:
1. Keyword matching (30%): How well do resume keywords match JD keywords?
2. Section completeness (20%): Are all required sections present and complete?
3. Format compatibility (15%): Is the resume in ATS-friendly format?
4. Experience relevance (25%): How relevant is the work experience to the role?
5. Skills alignment (10%): How well do skills match the job requirements?

Return ONLY a JSON object with this structure:
{{
    "score": 0-100,
    "breakdown": {{
        "keyword_matching": 0-30,
        "section_completeness": 0-20,
        "format_compatibility": 0-15,
        "experience_relevance": 0-25,
        "skills_alignment": 0-10
    }},
    "reasoning": "Brief explanation"
}}"""
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", system_prompt),
            ("human", """Resume Data:
{resume_data}

Job Description:
{job_description}

Calculate the ATS score.""")
        ])
        
        import json
        resume_str = json.dumps(parsed_resume, indent=2)
        
        messages = prompt.format_messages(
            resume_data=resume_str,
            job_description=job_description
        )
        
        response = await self.llm.ainvoke(messages)
        content = response.content
        
        # Extract JSON from response
        try:
            if "```json" in content:
                json_start = content.find("```json") + 7
                json_end = content.find("```", json_start)
                content = content[json_start:json_end].strip()
            elif "```" in content:
                json_start = content.find("```") + 3
                json_end = content.find("```", json_start)
                content = content[json_start:json_end].strip()
            
            result = json.loads(content)
            return float(result.get("score", 0))
        except (json.JSONDecodeError, KeyError):
            # Fallback: simple keyword-based scoring
            return await self._fallback_score(parsed_resume, job_description)
    
    async def _fallback_score(self, parsed_resume: Dict, job_description: str) -> float:
        """Fallback scoring method"""
        # Simple keyword matching
        resume_text = str(parsed_resume).lower()
        jd_text = job_description.lower()
        
        resume_words = set(resume_text.split())
        jd_words = set(jd_text.split())
        
        common_words = resume_words.intersection(jd_words)
        match_ratio = len(common_words) / len(jd_words) if jd_words else 0
        
        # Base score from keyword matching
        base_score = min(match_ratio * 100, 70)
        
        # Add points for completeness
        sections = ["work_experience", "skills", "education"]
        complete_sections = sum(1 for section in sections if parsed_resume.get(section))
        completeness_bonus = (complete_sections / len(sections)) * 30
        
        return min(base_score + completeness_bonus, 100)

