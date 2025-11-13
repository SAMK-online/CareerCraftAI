"""
Resume Structure Analyzer
Checks completeness of resume sections
"""

from typing import Dict, List
import os


class ResumeStructureAnalyzer:
    """Analyze resume structure and section completeness"""
    
    REQUIRED_SECTIONS = [
        "contact_info",
        "professional_summary",
        "work_experience",
        "skills",
        "education",
        "projects"
    ]
    
    def __init__(self):
        pass
    
    async def analyze(self, parsed_resume: Dict) -> Dict:
        """
        Analyze resume structure and return status for each section
        
        Args:
            parsed_resume: Parsed resume data
        
        Returns:
            Dictionary with section statuses
        """
        sections = []
        
        # Check each required section
        section_mapping = {
            "Contact Information": "contact_info",
            "Professional Summary": "professional_summary",
            "Work Experience": "work_experience",
            "Skills & Technologies": "skills",
            "Education & Certifications": "education",
            "Projects Portfolio": "projects"
        }
        
        for section_name, section_key in section_mapping.items():
            status = self._check_section(parsed_resume, section_key)
            sections.append({
                "name": section_name,
                "status": status,
                "details": self._get_section_details(parsed_resume, section_key)
            })
        
        return {
            "sections": sections,
            "overall_completeness": self._calculate_completeness(sections)
        }
    
    def _check_section(self, parsed_resume: Dict, section_key: str) -> str:
        """Check if section is complete, needs improvement, or is missing"""
        section_data = parsed_resume.get(section_key)
        
        if not section_data:
            return "incomplete"
        
        if section_key == "contact_info":
            required_fields = ["name", "email"]
            has_required = all(section_data.get(field) for field in required_fields)
            return "complete" if has_required else "incomplete"
        
        elif section_key == "professional_summary":
            summary = section_data if isinstance(section_data, str) else ""
            if len(summary) > 100:
                return "complete"
            elif len(summary) > 50:
                return "warning"  # Needs improvement
            else:
                return "incomplete"
        
        elif section_key == "work_experience":
            if isinstance(section_data, list) and len(section_data) > 0:
                # Check if entries have required fields
                complete_entries = sum(
                    1 for entry in section_data
                    if entry.get("company") and entry.get("position")
                )
                if complete_entries == len(section_data) and len(section_data) >= 2:
                    return "complete"
                elif complete_entries > 0:
                    return "warning"
                else:
                    return "incomplete"
            return "incomplete"
        
        elif section_key == "skills":
            if isinstance(section_data, dict):
                technical = section_data.get("technical", [])
                if len(technical) >= 5:
                    return "complete"
                elif len(technical) >= 3:
                    return "warning"
                else:
                    return "incomplete"
            return "incomplete"
        
        elif section_key == "education":
            if isinstance(section_data, list) and len(section_data) > 0:
                return "complete"
            return "incomplete"
        
        elif section_key == "projects":
            if isinstance(section_data, list) and len(section_data) > 0:
                return "complete"
            return "incomplete"
        
        return "incomplete"
    
    def _get_section_details(self, parsed_resume: Dict, section_key: str) -> str:
        """Get details about section content"""
        section_data = parsed_resume.get(section_key)
        
        if section_key == "work_experience":
            if isinstance(section_data, list):
                return f"{len(section_data)} position(s) listed"
        elif section_key == "skills":
            if isinstance(section_data, dict):
                technical = section_data.get("technical", [])
                return f"{len(technical)} technical skill(s)"
        elif section_key == "projects":
            if isinstance(section_data, list):
                return f"{len(section_data)} project(s) listed"
        
        return ""
    
    def _calculate_completeness(self, sections: List[Dict]) -> float:
        """Calculate overall completeness percentage"""
        if not sections:
            return 0.0
        
        status_scores = {
            "complete": 1.0,
            "warning": 0.5,
            "incomplete": 0.0
        }
        
        total_score = sum(status_scores.get(section["status"], 0) for section in sections)
        return (total_score / len(sections)) * 100

