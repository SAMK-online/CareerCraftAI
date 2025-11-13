"""
Cold Email Generator Service
Generates personalized cold emails for networking and outreach
"""

from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from app.config import settings


class ColdEmailGenerator:
    """Generate cold emails for networking and outreach"""
    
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
        recipient_name: str = "",
        recipient_title: str = "",
        purpose: str = "job_application",
        tone: str = "professional",
        creativity: float = 0.5,
        length: str = "short"
    ) -> str:
        """
        Generate a cold email
        
        Args:
            resume_text: Raw resume text content
            job_description: Job description or context
            recipient_name: Name of the recipient
            recipient_title: Title/role of the recipient
            purpose: Purpose of email (job_application, networking, informational_interview, referral_request)
            tone: Tone of the email (professional, friendly, casual, formal)
            creativity: Creativity level (0.0 to 1.0)
            length: Length preference (short, medium, long)
        
        Returns:
            Generated cold email text
        """
        
        # Determine length
        length_map = {
            "short": "100-150 words",
            "medium": "200-250 words",
            "long": "300-400 words"
        }
        target_length = length_map.get(length, "150-200 words")
        
        # Purpose descriptions
        purpose_map = {
            "job_application": "expressing interest in a job opportunity",
            "networking": "building a professional connection",
            "informational_interview": "requesting an informational interview",
            "referral_request": "requesting a referral for a position"
        }
        purpose_desc = purpose_map.get(purpose, "professional outreach")
        
        # Adjust temperature based on creativity
        temperature = 0.5 + (creativity * 0.5)
        self.llm.temperature = temperature
        
        greeting = f"Dear {recipient_name}" if recipient_name else "Hello"
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are an expert at writing effective cold emails. Write a compelling, personalized cold email that:
1. Gets attention with a strong subject line and opening
2. Clearly states the purpose: {purpose_desc}
3. Shows genuine interest and research
4. Highlights relevant experience briefly
5. Includes a clear call to action
6. Uses the specified tone: {tone}
7. Is approximately {target_length} in length
8. Is respectful of the recipient's time

The email should be concise, value-driven, and avoid being pushy or salesy."""),
            ("human", """Generate a cold email based on the following resume and context.

Resume:
{resume_text}

Context/Job Description:
{job_description}

Recipient: {greeting}
Recipient Title: {recipient_title}
Purpose: {purpose_desc}
Tone: {tone}
Creativity Level: {creativity}
Target Length: {target_length}

Write an engaging cold email that:
1. Gets attention with a strong subject line and opening
2. Clearly states the purpose: {purpose_desc}
3. Shows genuine interest and research
4. Highlights relevant experience from the resume briefly
5. Includes a clear call to action
6. Uses the specified tone: {tone}
7. Is approximately {target_length} in length
8. Is respectful of the recipient's time

The email should be concise, value-driven, and avoid being pushy or salesy.""")
        ])
        
        chain = prompt | self.llm
        
        response = await chain.ainvoke({
            "resume_text": resume_text,
            "job_description": job_description,
            "greeting": greeting,
            "recipient_title": recipient_title,
            "purpose_desc": purpose_desc,
            "tone": tone,
            "creativity": creativity,
            "target_length": target_length
        })
        
        return response.content.strip()

