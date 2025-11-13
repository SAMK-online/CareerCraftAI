"""
Resume Parser Service
Extracts structured data from resume files (PDF, DOC, DOCX)
"""

import io
from typing import Dict, List, Optional
from pypdf import PdfReader
from docx import Document
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from langchain.schema import HumanMessage
from app.config import settings


class ResumeParser:
    """Parse resume files and extract structured information"""
    
    def __init__(self):
        self.llm = ChatOpenAI(
            model="gpt-4-turbo-preview",
            temperature=0,
            openai_api_key=settings.openai_api_key
        )
    
    async def parse(self, file_content: bytes, file_extension: str) -> Dict:
        """
        Parse resume file and extract structured data
        
        Args:
            file_content: Raw file bytes
            file_extension: File extension (pdf, doc, docx)
        
        Returns:
            Dictionary with parsed resume data
        """
        # Extract text from file
        text = await self.extract_text(file_content, file_extension)
        
        # Use LLM to extract structured data
        structured_data = await self._extract_structured_data(text)
        
        return structured_data
    
    async def extract_text(self, file_content: bytes, file_extension: str) -> str:
        """Extract text from file based on extension"""
        if file_extension == "pdf":
            return self._extract_from_pdf(file_content)
        elif file_extension in ["doc", "docx"]:
            return self._extract_from_docx(file_content)
        else:
            raise ValueError(f"Unsupported file format: {file_extension}")
    
    def _extract_from_pdf(self, file_content: bytes) -> str:
        """Extract text from PDF"""
        pdf_file = io.BytesIO(file_content)
        reader = PdfReader(pdf_file)
        text = ""
        for page in reader.pages:
            text += page.extract_text() + "\n"
        return text
    
    def _extract_from_docx(self, file_content: bytes) -> str:
        """Extract text from DOCX"""
        doc_file = io.BytesIO(file_content)
        doc = Document(doc_file)
        text = "\n".join([paragraph.text for paragraph in doc.paragraphs])
        return text
    
    async def _extract_structured_data(self, text: str) -> Dict:
        """Use LLM to extract structured data from resume text"""
        system_prompt = """You are an expert resume parser. Extract structured information from the resume text.
Return a JSON object with the following structure:
{{
    "contact_info": {{
        "name": "",
        "email": "",
        "phone": "",
        "location": "",
        "linkedin": "",
        "github": ""
    }},
    "professional_summary": "",
    "work_experience": [
        {{
            "company": "",
            "position": "",
            "start_date": "",
            "end_date": "",
            "duration_years": 0,
            "responsibilities": [],
            "technologies": [],
            "achievements": []
        }}
    ],
    "skills": {{
        "technical": [],
        "soft": []
    }},
    "education": [
        {{
            "institution": "",
            "degree": "",
            "field": "",
            "graduation_date": ""
        }}
    ],
    "certifications": [
        {{
            "name": "",
            "issuer": "",
            "date": ""
        }}
    ],
    "projects": [
        {{
            "name": "",
            "description": "",
            "technologies": [],
            "duration_months": 0
        }}
    ]
}}"""
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", system_prompt),
            ("human", "Parse this resume:\n\n{text}")
        ])
        
        messages = prompt.format_messages(text=text)
        response = await self.llm.ainvoke(messages)
        
        import json
        try:
            # Extract JSON from response
            content = response.content
            # Try to find JSON in the response
            if "```json" in content:
                json_start = content.find("```json") + 7
                json_end = content.find("```", json_start)
                content = content[json_start:json_end].strip()
            elif "```" in content:
                json_start = content.find("```") + 3
                json_end = content.find("```", json_start)
                content = content[json_start:json_end].strip()
            
            return json.loads(content)
        except json.JSONDecodeError:
            # Fallback: return basic structure
            return {
                "contact_info": {},
                "professional_summary": text[:500],
                "work_experience": [],
                "skills": {"technical": [], "soft": []},
                "education": [],
                "certifications": [],
                "projects": []
            }

