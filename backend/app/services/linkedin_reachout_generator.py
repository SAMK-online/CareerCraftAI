"""
LinkedIn Reach Out Generator Service
Generates personalized LinkedIn connection messages and outreach
"""

from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from app.config import settings


class LinkedInReachOutGenerator:
    """Generate LinkedIn connection messages and outreach"""
    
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
        message_type: str = "connection_request",
        tone: str = "professional",
        creativity: float = 0.5,
        length: str = "short"
    ) -> str:
        """
        Generate a LinkedIn message
        
        Args:
            resume_text: Raw resume text content
            job_description: Job description or context
            recipient_name: Name of the recipient
            recipient_title: Title/role of the recipient
            message_type: Type of message (connection_request, follow_up, thank_you, informational_interview)
            tone: Tone of the message (professional, friendly, casual)
            creativity: Creativity level (0.0 to 1.0)
            length: Length preference (short, medium)
        
        Returns:
            Generated LinkedIn message text
        """
        
        # Determine length (LinkedIn messages should be concise)
        length_map = {
            "short": "50-100 words",
            "medium": "100-150 words"
        }
        target_length = length_map.get(length, "75-100 words")
        
        # Message type descriptions
        type_map = {
            "connection_request": "a connection request message",
            "follow_up": "a follow-up message after connecting",
            "thank_you": "a thank you message",
            "informational_interview": "a message requesting an informational interview"
        }
        type_desc = type_map.get(message_type, "a professional message")
        
        # Adjust temperature based on creativity
        temperature = 0.5 + (creativity * 0.5)
        self.llm.temperature = temperature
        
        greeting = recipient_name if recipient_name else "Hi there"
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are an expert at writing effective LinkedIn messages. Write a compelling, personalized LinkedIn message that:
1. Is concise and respectful of the recipient's time
2. Clearly states the purpose: {type_desc}
3. Shows genuine interest and personalization
4. Highlights relevant background briefly
5. Includes a clear, non-pushy call to action
6. Uses the specified tone: {tone}
7. Is approximately {target_length} in length
8. Feels authentic and human, not templated

LinkedIn messages should be warm, professional, and value-focused. Avoid being salesy or overly formal."""),
            ("human", """Generate a LinkedIn message based on the following resume and context.

Resume:
{resume_text}

Context/Job Description:
{job_description}

Recipient: {greeting}
Recipient Title: {recipient_title}
Message Type: {type_desc}
Tone: {tone}
Creativity Level: {creativity}
Target Length: {target_length}

Write an engaging LinkedIn message that:
1. Is concise and respectful of the recipient's time
2. Clearly states the purpose: {type_desc}
3. Shows genuine interest and personalization
4. Highlights relevant background from the resume briefly
5. Includes a clear, non-pushy call to action
6. Uses the specified tone: {tone}
7. Is approximately {target_length} in length
8. Feels authentic and human, not templated

LinkedIn messages should be warm, professional, and value-focused. Avoid being salesy or overly formal.""")
        ])
        
        chain = prompt | self.llm
        
        response = await chain.ainvoke({
            "resume_text": resume_text,
            "job_description": job_description,
            "greeting": greeting,
            "recipient_title": recipient_title,
            "type_desc": type_desc,
            "tone": tone,
            "creativity": creativity,
            "target_length": target_length
        })
        
        return response.content.strip()

