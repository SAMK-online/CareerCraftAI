"""
AI Rewrite Service
Rewrites resume text based on job description for better ATS compatibility
"""

from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from app.config import settings


class AIRewriteService:
    """AI-powered text rewriting service"""
    
    def __init__(self):
        self.llm = ChatOpenAI(
            model="gpt-4-turbo-preview",
            temperature=0.7,
            openai_api_key=settings.openai_api_key
        )
    
    async def rewrite(self, text: str, job_description: str) -> str:
        """
        Rewrite resume text to be more impactful and ATS-friendly
        
        Args:
            text: Original text to rewrite
            job_description: Job description for context
        
        Returns:
            Rewritten text
        """
        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are an expert resume writer. Rewrite the given resume text to:
            1. Make it more impactful and achievement-oriented
            2. Include quantifiable metrics and results where possible
            3. Use action verbs and industry-standard language
            4. Align with keywords from the job description
            5. Make it ATS-friendly while maintaining readability
            6. Format as bullet points if the original was in bullet format
            
            Return only the rewritten text, no explanations or markdown formatting.
            """),
            ("human", """Job Description Context:
            {job_description}
            
            Original Text:
            {text}
            
            Rewrite this text:""")
        ])
        
        messages = prompt.format_messages(
            job_description=job_description,
            text=text
        )
        
        response = await self.llm.ainvoke(messages)
        return response.content.strip()

