"""
Keyword Intelligence Service
Calculates skill percentages based on work experience, projects, and certifications
"""

import json
from typing import Dict, List
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from app.config import settings


class KeywordIntelligence:
    """Analyze keyword/skill proficiency based on experience"""
    
    def __init__(self):
        self.llm = ChatOpenAI(
            model="gpt-4-turbo-preview",
            temperature=0,
            openai_api_key=settings.openai_api_key
        )
    
    async def analyze(self, parsed_resume: Dict, job_description: str) -> List[Dict]:
        """
        Calculate skill proficiency percentages based on presence in:
        - Professional experience (50% weight)
        - Certifications (40% weight)
        - Personal projects (30% weight)
        
        Only includes skills that exist in the resume.
        Percentage calculation:
        - All 3 sections → 100%
        - Professional + Cert → 90%
        - Professional + Project → 80%
        - Cert + Project → 70%
        - Professional only → 50%
        - Cert only → 40%
        - Project only → 30%
        
        Args:
            parsed_resume: Parsed resume data
            job_description: Job description text
        
        Returns:
            List of skills with proficiency percentages (only skills present in resume)
        """
        # Extract skills from JD
        jd_skills = await self._extract_skills_from_jd(job_description)
        print(f"DEBUG: Extracted {len(jd_skills)} skills from JD: {jd_skills[:5]}...")  # Debug
        
        # Normalize skill names for matching (case-insensitive)
        jd_skills_normalized = {skill.lower(): skill for skill in jd_skills}
        
        # Track which skills appear in which sections
        skills_in_resume = {}
        
        # Check professional experience
        work_exp = parsed_resume.get("work_experience", [])
        resume_text_lower = ""
        for job in work_exp:
            technologies = job.get("technologies", [])
            description = job.get("description", "").lower()
            title = job.get("title", "").lower()
            resume_text_lower += f" {description} {title}"
            for tech in technologies:
                tech_lower = tech.lower()
                if tech_lower not in skills_in_resume:
                    skills_in_resume[tech_lower] = {
                        "name": tech,  # Keep original casing
                        "professional": False,
                        "project": False,
                        "certification": False
                    }
                skills_in_resume[tech_lower]["professional"] = True
        
        # Check projects
        projects = parsed_resume.get("projects", [])
        for project in projects:
            technologies = project.get("technologies", [])
            description = project.get("description", "").lower()
            name = project.get("name", "").lower()
            resume_text_lower += f" {description} {name}"
            for tech in technologies:
                tech_lower = tech.lower()
                if tech_lower not in skills_in_resume:
                    skills_in_resume[tech_lower] = {
                        "name": tech,
                        "professional": False,
                        "project": False,
                        "certification": False
                    }
                skills_in_resume[tech_lower]["project"] = True
        
        # Check certifications
        certifications = parsed_resume.get("certifications", [])
        for cert in certifications:
            cert_name = cert.get("name", "").lower()
            resume_text_lower += f" {cert_name}"
            # Extract skills from cert name
            cert_skills = self._extract_skills_from_text(cert.get("name", ""))
            for skill in cert_skills:
                skill_lower = skill.lower()
                if skill_lower not in skills_in_resume:
                    skills_in_resume[skill_lower] = {
                        "name": skill,
                        "professional": False,
                        "project": False,
                        "certification": False
                    }
                skills_in_resume[skill_lower]["certification"] = True
        
        # Check skills section (can be dict with "technical" and "soft" keys, or a list)
        skills_section = parsed_resume.get("skills", {})
        if isinstance(skills_section, dict):
            # Handle dict format: {"technical": [...], "soft": [...]}
            technical_skills = skills_section.get("technical", [])
            soft_skills = skills_section.get("soft", [])
            all_skills_list = technical_skills + soft_skills
        elif isinstance(skills_section, list):
            # Handle list format
            all_skills_list = skills_section
        else:
            all_skills_list = []
        
        for skill in all_skills_list:
            skill_lower = skill.lower() if isinstance(skill, str) else str(skill).lower()
            if skill_lower not in skills_in_resume:
                skills_in_resume[skill_lower] = {
                    "name": skill if isinstance(skill, str) else str(skill),
                    "professional": False,
                    "project": False,
                    "certification": False
                }
        
        # Build full resume text for fuzzy matching
        full_resume_text = resume_text_lower
        for job in work_exp:
            full_resume_text += f" {job.get('description', '').lower()} {job.get('title', '').lower()}"
        for project in projects:
            full_resume_text += f" {project.get('description', '').lower()} {project.get('name', '').lower()}"
        for cert in certifications:
            full_resume_text += f" {cert.get('name', '').lower()}"
        full_resume_text += " " + " ".join([s.lower() for s in all_skills_list])
        
        # Also check if JD skills appear in resume text (fuzzy matching)
        for jd_skill_lower, jd_skill_original in jd_skills_normalized.items():
            # Check if skill appears anywhere in resume text
            if jd_skill_lower in full_resume_text:
                if jd_skill_lower not in skills_in_resume:
                    skills_in_resume[jd_skill_lower] = {
                        "name": jd_skill_original,
                        "professional": False,
                        "project": False,
                        "certification": False
                    }
                # Try to determine which section it's in
                # Check if it's in work experience descriptions
                for job in work_exp:
                    job_text = f"{job.get('description', '')} {job.get('title', '')} {job.get('position', '')}".lower()
                    if jd_skill_lower in job_text:
                        skills_in_resume[jd_skill_lower]["professional"] = True
                # Check projects
                for project in projects:
                    project_text = f"{project.get('description', '')} {project.get('name', '')}".lower()
                    if jd_skill_lower in project_text:
                        skills_in_resume[jd_skill_lower]["project"] = True
                # Check if in skills section
                if jd_skill_lower in " ".join([s.lower() for s in all_skills_list]):
                    # If it's in skills but not in other sections, mark as project (personal skill)
                    if not skills_in_resume[jd_skill_lower]["professional"]:
                        skills_in_resume[jd_skill_lower]["project"] = True
        
        # Calculate percentages for JD skills that exist in resume
        results = []
        for jd_skill_lower, jd_skill_original in jd_skills_normalized.items():
            # Check if this skill exists in resume
            if jd_skill_lower in skills_in_resume:
                skill_data = skills_in_resume[jd_skill_lower]
                
                # Calculate percentage based on presence in sections
                has_professional = skill_data["professional"]
                has_certification = skill_data["certification"]
                has_project = skill_data["project"]
                
                # Weighted calculation
                if has_professional and has_certification and has_project:
                    percentage = 100
                elif has_professional and has_certification:
                    percentage = 90
                elif has_professional and has_project:
                    percentage = 80
                elif has_certification and has_project:
                    percentage = 70
                elif has_professional:
                    percentage = 50
                elif has_certification:
                    percentage = 40
                elif has_project:
                    percentage = 30
                else:
                    percentage = 0  # Shouldn't happen, but just in case
                
                results.append({
                    "name": skill_data["name"],
                    "match": round(percentage, 1),
                    "breakdown": {
                        "professional_years": 1 if has_professional else 0,
                        "project_years": 1 if has_project else 0,
                        "has_certification": has_certification
                    }
                })
        
        # Sort by match percentage
        results.sort(key=lambda x: x["match"], reverse=True)
        
        print(f"DEBUG: Keyword Intelligence - Found {len(results)} matching skills")
        if results:
            print(f"DEBUG: Sample results: {[r['name'] for r in results[:3]]}")
        else:
            print(f"DEBUG: No matching skills found. JD skills: {list(jd_skills_normalized.keys())[:5]}")
            print(f"DEBUG: Resume skills found: {list(skills_in_resume.keys())[:10]}")
        
        return results  # Return all skills that exist in resume
    
    async def _extract_skills_from_jd(self, job_description: str) -> List[str]:
        """Extract relevant skills from job description"""
        system_prompt = """Extract all technical skills, tools, and technologies mentioned in the job description.
Return a JSON array of skill names.
Example: ["React", "TypeScript", "Node.js", "AWS", "Docker"]"""
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", system_prompt),
            ("human", "Job Description:\n{job_description}\n\nExtract skills:")
        ])
        
        messages = prompt.format_messages(job_description=job_description)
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
            
            skills = json.loads(content)
            return skills if isinstance(skills, list) else []
        except (json.JSONDecodeError, ValueError):
            # Fallback: extract common tech keywords
            return self._extract_skills_from_text(job_description)
    
    def _extract_skills_from_text(self, text: str) -> List[str]:
        """Simple keyword extraction fallback"""
        common_skills = [
            "React", "Vue", "Angular", "JavaScript", "TypeScript", "Python", "Java",
            "Node.js", "AWS", "Docker", "Kubernetes", "Git", "SQL", "MongoDB",
            "PostgreSQL", "Redis", "GraphQL", "REST", "CI/CD", "Agile", "Scrum"
        ]
        text_lower = text.lower()
        found_skills = [skill for skill in common_skills if skill.lower() in text_lower]
        return found_skills

