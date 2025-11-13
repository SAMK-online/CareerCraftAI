"""
Missing Keywords Analyzer
Identifies keywords from JD that are missing in the resume
"""

from typing import List, Dict
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
import json
from app.config import settings


class MissingKeywordsAnalyzer:
    """Find missing keywords from job description in resume"""
    
    def __init__(self):
        self.llm = ChatOpenAI(
            model="gpt-4-turbo-preview",
            temperature=0,
            openai_api_key=settings.openai_api_key
        )
    
    async def find_missing(self, parsed_resume: Dict, job_description: str, keyword_intelligence_results: List[Dict] = None) -> List[str]:
        """
        Find keywords in JD that are COMPLETELY MISSING from the resume.
        Excludes any skills that appear in keyword intelligence results.
        
        Args:
            parsed_resume: Parsed resume data
            job_description: Job description text
            keyword_intelligence_results: List of skills from keyword intelligence (to exclude)
        
        Returns:
            List of completely missing keywords
        """
        # Get skills that exist in resume (from keyword intelligence)
        existing_skills = set()
        if keyword_intelligence_results:
            for item in keyword_intelligence_results:
                existing_skills.add(item["name"].lower())
        
        # Also check resume data directly for any skills
        resume_skills = set()
        
        # Check work experience
        work_exp = parsed_resume.get("work_experience", [])
        for job in work_exp:
            technologies = job.get("technologies", [])
            for tech in technologies:
                resume_skills.add(str(tech).lower())
        
        # Check projects
        projects = parsed_resume.get("projects", [])
        for project in projects:
            technologies = project.get("technologies", [])
            for tech in technologies:
                resume_skills.add(str(tech).lower())
        
        # Check certifications
        certifications = parsed_resume.get("certifications", [])
        for cert in certifications:
            cert_name = cert.get("name", "").lower()
            resume_skills.add(cert_name)
        
        # Check skills section
        skills_section = parsed_resume.get("skills", [])
        for skill in skills_section:
            resume_skills.add(str(skill).lower())
        
        # Combine existing skills
        all_existing_skills = existing_skills.union(resume_skills)
        
        # Build resume text for fuzzy matching
        resume_text_parts = []
        for job in work_exp:
            resume_text_parts.append(job.get("description", "").lower())
            resume_text_parts.append(job.get("title", "").lower())
        for project in projects:
            resume_text_parts.append(project.get("description", "").lower())
            resume_text_parts.append(project.get("name", "").lower())
        resume_text = " ".join(resume_text_parts)
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are a resume optimization expert. Compare the resume with the job description
            and identify important keywords, skills, or technologies mentioned in the job description
            that are COMPLETELY MISSING from the resume.
            
            IMPORTANT: Only include skills that are:
            - Mentioned in the job description
            - Important for the role
            - COMPLETELY ABSENT from the resume (not found anywhere: work experience, projects, certifications, skills section)
            
            DO NOT include skills that appear in the resume, even if they have low proficiency.
            
            Focus on:
            - Technical skills and tools
            - Technologies and frameworks
            - Methodologies and practices
            - Domain-specific terms
            
            Return a JSON array of missing keywords, ordered by importance.
            Example: ["Docker", "Kubernetes", "CI/CD Pipeline", "Microservices"]
            """),
            ("human", """Resume Data:
            {resume_data}
            
            Job Description:
            {job_description}
            
            Skills already found in resume (DO NOT include these): {existing_skills}
            
            Identify ONLY completely missing keywords:""")
        ])
        
        import json as json_lib
        resume_str = json_lib.dumps(parsed_resume, indent=2)
        existing_skills_str = ", ".join(sorted(all_existing_skills)) if all_existing_skills else "None"
        
        messages = prompt.format_messages(
            resume_data=resume_str,
            job_description=job_description,
            existing_skills=existing_skills_str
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
            
            keywords = json_lib.loads(content)
            if not isinstance(keywords, list):
                keywords = []
            
            # Filter out any keywords that exist in resume (double-check)
            missing_keywords = []
            for keyword in keywords:
                keyword_lower = str(keyword).lower()
                # Check if it's in existing skills
                if keyword_lower not in all_existing_skills:
                    # Also check if it appears in resume text (fuzzy match)
                    if keyword_lower not in resume_text:
                        missing_keywords.append(keyword)
            
            return missing_keywords[:10]  # Return top 10
        except (json_lib.JSONDecodeError, ValueError):
            # Fallback: simple comparison
            return self._fallback_missing_keywords(parsed_resume, job_description, all_existing_skills)
    
    def _fallback_missing_keywords(self, parsed_resume: Dict, job_description: str, existing_skills: set = None) -> List[str]:
        """Fallback method for finding missing keywords"""
        if existing_skills is None:
            existing_skills = set()
        
        resume_text = str(parsed_resume).lower()
        jd_text = job_description.lower()
        
        # Common tech keywords to check
        common_keywords = [
            "docker", "kubernetes", "ci/cd", "microservices", "aws", "azure", "gcp",
            "react", "vue", "angular", "node.js", "python", "java", "typescript",
            "graphql", "rest", "sql", "nosql", "mongodb", "postgresql", "redis",
            "agile", "scrum", "devops", "testing", "jest", "cypress"
        ]
        
        missing = []
        for keyword in common_keywords:
            keyword_lower = keyword.lower()
            if keyword_lower in jd_text:
                # Check if it's in existing skills or resume text
                if keyword_lower not in existing_skills and keyword_lower not in resume_text:
                    missing.append(keyword.title())
        
        return missing[:10]  # Return top 10

