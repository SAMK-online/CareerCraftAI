"""
Cover Letter Generator Service
Generates personalized cover letters based on resume and job description
"""

from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from app.config import settings


class CoverLetterGenerator:
    """Generate cover letters based on resume and job description"""
    
    def __init__(self):
        self.llm = ChatOpenAI(
            model="gpt-4-turbo-preview",
            temperature=0.7,
            openai_api_key=settings.openai_api_key
        )
    
    async def generate(
        self,
        resume_text: str,
        job_description: str,
        tone: str = "professional",
        creativity: float = 0.5,
        length: str = "medium"
    ) -> str:
        """
        Generate a cover letter
        
        Args:
            resume_text: Raw resume text content
            job_description: Job description text
            tone: Tone of the letter (professional, friendly, formal, casual)
            creativity: Creativity level (0.0 to 1.0)
            length: Length preference (short, medium, long)
        
        Returns:
            Generated cover letter text
        """
        
        # Determine length in words
        length_map = {
            "short": "200-300 words",
            "medium": "400-500 words",
            "long": "600-800 words"
        }
        target_length = length_map.get(length, "400-500 words")
        
        # Adjust temperature based on creativity
        temperature = 0.5 + (creativity * 0.5)  # Range: 0.5 to 1.0
        self.llm.temperature = temperature
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are an expert cover letter writer. Write a compelling, personalized cover letter that:
1. Highlights the candidate's relevant experience and skills
2. Demonstrates understanding of the job requirements
3. Shows enthusiasm for the role and company
4. Uses the specified tone: {tone}
5. Is approximately {target_length} in length
6. Is creative and engaging while remaining professional

The cover letter should be well-structured with:
- Professional greeting
- Strong opening paragraph
- 2-3 body paragraphs connecting experience to job requirements
- Closing paragraph with call to action
- Professional sign-off"""),
            ("human", """Generate a cover letter based on the following resume and job description.

Resume:
{resume_text}

Job Description:
{job_description}

Tone: {tone}
Creativity Level: {creativity}
Target Length: {target_length}

Write a compelling, personalized cover letter that:
1. Highlights the candidate's relevant experience and skills from the resume
2. Demonstrates understanding of the job requirements
3. Shows enthusiasm for the role and company
4. Uses the specified tone: {tone}
5. Is approximately {target_length} in length
6. Is creative and engaging while remaining professional

The cover letter should be well-structured with:
- Professional greeting
- Strong opening paragraph
- 2-3 body paragraphs connecting experience to job requirements
- Closing paragraph with call to action
- Professional sign-off""")
        ])
        
        chain = prompt | self.llm
        
        response = await chain.ainvoke({
            "resume_text": resume_text,
            "job_description": job_description,
            "tone": tone,
            "creativity": creativity,
            "target_length": target_length
        })
        
        return response.content.strip()

