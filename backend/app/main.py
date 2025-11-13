"""
Main FastAPI application for Visual Learning Platform
"""
import asyncio
import logging
from contextlib import asynccontextmanager
from pathlib import Path
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, HTMLResponse, FileResponse
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

from app.config import settings
from app.models import (
    VisualizationRequest,
    VisualizationResponse,
    ErrorResponse,
    HealthResponse,
    ResumeParseRequest,
    PortfolioDataResponse,
)
from app.ai_service import get_ai_service
from app.services.resume_parser import ResumeParser
from app.services.ats_scorer import ATSScorer
from app.services.keyword_intelligence import KeywordIntelligence
from app.services.missing_keywords import MissingKeywordsAnalyzer
from app.services.resume_structure import ResumeStructureAnalyzer
from app.services.ai_insights import AIInsightsGenerator
from app.services.ai_rewrite import AIRewriteService
from app.services.cover_letter_generator import CoverLetterGenerator
from app.services.cold_email_generator import ColdEmailGenerator
from app.services.linkedin_reachout_generator import LinkedInReachOutGenerator
from app.job_config.default_jds import JobRole, SeniorityLevel, get_default_jd, get_all_roles, get_all_seniority_levels
from fastapi import UploadFile, File, Form
from typing import Optional

# Configure logging
logging.basicConfig(
    level=logging.INFO if not settings.debug else logging.DEBUG,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

# Rate limiter
limiter = Limiter(key_func=get_remote_address)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifecycle manager for startup and shutdown events"""
    # Startup
    logger.info("Starting Visual Learning Platform API")
    logger.info(f"AI Provider: {settings.ai_provider}")
    logger.info(f"CORS Origins: {settings.cors_origins_list}")

    # Initialize AI service
    try:
        get_ai_service()
        logger.info("AI Service initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize AI service: {e}")
        raise

    yield

    # Shutdown
    logger.info("Shutting down Visual Learning Platform API")


# Create FastAPI app
app = FastAPI(
    title="Visual Learning Platform API",
    description="AI-powered API for generating interactive educational visualizations",
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    lifespan=lifespan,
)

# Add rate limit handler
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Handle all uncaught exceptions"""
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content=ErrorResponse(
            error="Internal server error",
            details=str(exc) if settings.debug else None,
        ).model_dump(),
    )


# Routes
@app.get("/", response_model=dict)
async def root():
    """Root endpoint"""
    return {
        "message": "Visual Learning Platform API",
        "version": "1.0.0",
        "docs": "/api/docs",
        "health": "/health",
    }


@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    return HealthResponse(
        status="healthy",
        version="1.0.0",
        ai_provider=settings.ai_provider,
    )


@app.post(
    "/api/generate-visualization",
    response_model=VisualizationResponse,
    responses={
        400: {"model": ErrorResponse, "description": "Invalid request"},
        429: {"model": ErrorResponse, "description": "Rate limit exceeded"},
        500: {"model": ErrorResponse, "description": "Server error"},
    },
)
@limiter.limit(f"{settings.max_requests_per_minute}/minute")
async def generate_visualization(request: Request, body: VisualizationRequest):
    """
    Generate an interactive visualization for a given topic

    This endpoint uses AI (OpenAI GPT or Anthropic Claude) to analyze the topic
    and generate a structured visualization with components, animations, and
    interactive elements.

    Rate limit: 10 requests per minute per IP address
    """
    try:
        logger.info(f"Received visualization request for topic: {body.topic}")

        # Special-case Binary Search Tree topics to open the interactive demo
        topic_lower = body.topic.strip().lower()
        bst_keywords = ["binary search tree", "bst", "binary tree"]
        if any(keyword in topic_lower for keyword in bst_keywords):
            logger.info("BST topic detected, returning interactive demo redirect metadata")
            return VisualizationResponse(
                success=True,
                topic=body.topic,
                title="Binary Search Tree - Interactive Demo",
                description="Redirecting to interactive BST visualizer...",
                visualization_type="tree",
                components=[],
                steps=[],
                interactive_elements=[],
                metadata={
                    "demo_redirect": True,
                    "demo_url": "/api/bst-demo",
                    "message": "This topic opens the interactive BST demo for a richer experience.",
                },
            )

        # Get AI service
        ai_service = get_ai_service()

        # Generate visualization
        visualization = await ai_service.generate_visualization(body.topic)

        logger.info(
            f"Successfully generated visualization for: {body.topic} "
            f"(type: {visualization.visualization_type})"
        )

        return visualization

    except ValueError as e:
        logger.warning(f"Validation error: {e}")
        raise HTTPException(status_code=400, detail=str(e))

    except Exception as e:
        logger.error(f"Error generating visualization: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=ErrorResponse(
                error="Failed to generate visualization",
                details=str(e) if settings.debug else None,
            ).model_dump(),
        )


@app.get("/api/examples", response_model=dict)
async def get_examples():
    """Get example topics for software engineering and computer science learning"""
    return {
        "examples": [
            {
                "category": "Data Structures",
                "topics": [
                    "Binary Search Tree",
                    "Hash Tables",
                    "Linked Lists",
                    "Stack and Queue",
                    "AVL Trees",
                ],
            },
            {
                "category": "Algorithms",
                "topics": [
                    "Merge Sort Algorithm",
                    "Quick Sort Algorithm",
                    "Depth-First Search",
                    "Breadth-First Search",
                    "Dijkstra's Algorithm",
                ],
            },
            {
                "category": "System Design",
                "topics": [
                    "Load Balancer Architecture",
                    "Database Sharding",
                    "Microservices Pattern",
                    "Caching Strategy (Redis)",
                    "Message Queue (Kafka)",
                ],
            },
            {
                "category": "Programming Concepts",
                "topics": [
                    "Object-Oriented Programming",
                    "Recursion vs Iteration",
                    "Big O Notation",
                    "Dynamic Programming",
                    "Memory Management",
                ],
            },
            {
                "category": "Web & Networks",
                "topics": [
                    "How DNS Works",
                    "HTTP Request Lifecycle",
                    "TCP/IP Protocol Stack",
                    "RESTful API Design",
                    "WebSocket Communication",
                ],
            },
            {
                "category": "AI & ML",
                "topics": [
                    "Neural Network Architecture",
                    "Convolutional Neural Networks",
                    "Decision Trees",
                    "K-Means Clustering",
                    "Gradient Descent",
                ],
            },
        ]
    }


@app.get("/api/bst-demo", response_class=HTMLResponse)
async def get_bst_demo():
    """
    Serve the interactive BST demo HTML page
    
    This is a fully functional Binary Search Tree visualizer with:
    - Interactive node insertion
    - Tree traversals (in-order, pre-order, post-order, level-order)
    - Visual animations
    - Example trees
    """
    try:
        static_dir = Path(__file__).parent / "static"
        bst_demo_path = static_dir / "bst_demo.html"
        
        if not bst_demo_path.exists():
            raise HTTPException(status_code=404, detail="BST demo file not found")
        
        with open(bst_demo_path, "r", encoding="utf-8") as f:
            html_content = f.read()
        
        return HTMLResponse(content=html_content, status_code=200)
    
    except Exception as e:
        logger.error(f"Error serving BST demo: {e}")
        raise HTTPException(status_code=500, detail="Failed to load BST demo")


@app.post("/api/chatbot", response_model=dict)
async def chatbot(request: Request, body: dict):
    """
    Interactive chatbot for answering questions about visualizations

    Provides contextual answers about data structures, algorithms, and concepts
    """
    try:
        message = body.get("message", "")
        context = body.get("context", {})

        logger.info(f"Chatbot question: {message} | Context: {context}")

        # Get AI service
        ai_service = get_ai_service()

        # Create a prompt for the chatbot
        system_prompt = """You are a helpful teaching assistant specializing in software engineering,
        computer science, data structures, algorithms, system design, and programming concepts.
        Provide clear, concise, educational answers. Use bullet points and examples when helpful.
        Keep responses under 200 words."""

        context_info = f"The user is currently viewing a {context.get('tree_type', 'tree')} " \
                      f"with {context.get('traversal', 'standard')} traversal." if context else ""

        full_prompt = f"{context_info}\n\nQuestion: {message}"

        # Generate response using AI
        if settings.ai_provider == "openai":
            response = ai_service.openai_client.chat.completions.create(
                model=ai_service.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": full_prompt},
                ],
                temperature=0.7,
                max_tokens=300,
            )
            answer = response.choices[0].message.content
        else:  # anthropic
            message_obj = ai_service.anthropic_client.messages.create(
                model=ai_service.model,
                max_tokens=300,
                temperature=0.7,
                system=system_prompt,
                messages=[{"role": "user", "content": full_prompt}],
            )
            answer = "".join([block.text for block in message_obj.content if hasattr(block, "text")])

        return {"response": answer}

    except Exception as e:
        logger.error(f"Chatbot error: {e}")
        return {
            "response": "I'm having trouble processing that question. Try asking about:\n"
                       "• Time/space complexity\n"
                       "• Tree operations\n"
                       "• Use cases\n"
                       "• Comparison with other structures"
        }


@app.post("/api/parse-resume", response_model=PortfolioDataResponse)
@limiter.limit(f"{settings.max_requests_per_minute}/minute")
async def parse_resume(request: Request, data: ResumeParseRequest):
    """
    Parse resume using Google Gemini API
    
    Extracts portfolio data from resume file
    """
    try:
        import google.generativeai as genai
        import json
        
        # Configure Gemini
        if not settings.gemini_api_key:
            raise HTTPException(
                status_code=500,
                detail="Gemini API key not configured"
            )
        
        genai.configure(api_key=settings.gemini_api_key)
        model = genai.GenerativeModel('gemini-2.0-flash-exp')
        
        # Prompt for resume parsing
        prompt = """You are an expert resume parser. Analyze the following resume file and extract the information into JSON format. Be accurate and complete.

IMPORTANT: 
- Never use null or None values
- If information is missing, use empty strings "" or empty arrays []
- All URLs must be complete valid URLs or empty strings
- Ensure all required fields are present

Extract:
- name: Full name (required)
- title: Professional title or job role (if missing, use "Professional")
- summary: Professional summary/objective (if missing, use empty string)
- email: Email address (if missing, use empty string)
- imageUrl: Use 'https://picsum.photos/seed/portfolio/400/400'
- links: Array of {name, url} for GitHub, LinkedIn, etc. If URL not found, use empty string for url
- skills: Array of technical skills and technologies
- experience: Array of {role, company, startDate, endDate, description}
- projects: Array of {name, description, technologies, demoUrl, sourceUrl}

Example structure:
{
  "name": "John Doe",
  "title": "Software Engineer",
  "summary": "Experienced developer...",
  "email": "john@example.com",
  "imageUrl": "https://picsum.photos/seed/portfolio/400/400",
  "links": [{"name": "GitHub", "url": "https://github.com/johndoe"}],
  "skills": ["Python", "React"],
  "experience": [{"role": "Developer", "company": "Tech Co", "startDate": "Jan 2020", "endDate": "Present", "description": "Built apps"}],
  "projects": [{"name": "Project", "description": "Cool project", "technologies": ["React"], "demoUrl": "", "sourceUrl": ""}]
}

Return ONLY valid JSON, no markdown formatting, no additional text."""
        
        # Call Gemini API
        response = model.generate_content([
            prompt,
            {"mime_type": data.mimeType, "data": data.base64Data}
        ])
        
        # Parse response
        json_text = response.text.strip()
        # Remove markdown code blocks if present
        if json_text.startswith("```"):
            json_text = json_text.split("```")[1]
            if json_text.startswith("json"):
                json_text = json_text[4:]
            json_text = json_text.strip()
        
        portfolio_data = json.loads(json_text)
        
        # Clean up None values to prevent validation errors
        if portfolio_data.get('title') is None:
            portfolio_data['title'] = 'Professional'
        if portfolio_data.get('summary') is None:
            portfolio_data['summary'] = ''
        if portfolio_data.get('email') is None:
            portfolio_data['email'] = ''
        if portfolio_data.get('imageUrl') is None:
            portfolio_data['imageUrl'] = 'https://picsum.photos/seed/portfolio/400/400'
        
        # Clean up links with None URLs
        if 'links' in portfolio_data:
            for link in portfolio_data['links']:
                if link.get('url') is None:
                    link['url'] = ''
        
        return PortfolioDataResponse(**portfolio_data)
        
    except Exception as e:
        logger.error(f"Resume parsing error: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to parse resume: {str(e)}"
        )


# Resume ATS Analyzer Endpoints
def normalize_job_role(role: str) -> Optional[JobRole]:
    """Normalize job role string to match JobRole literal type"""
    role_lower = role.lower().replace(" ", "-")
    role_mapping = {
        "ai-engineer": "ai-engineer",
        "ai engineer": "ai-engineer",
        "data-analyst": "data-analyst",
        "data analyst": "data-analyst",
        "data-engineer": "data-engineer",
        "data engineer": "data-engineer",
        "ml-engineer": "ml-engineer",
        "ml engineer": "ml-engineer",
        "machine learning engineer": "ml-engineer",
        "product-manager": "product-manager",
        "product manager": "product-manager",
        "frontend-developer": "frontend-developer",
        "frontend developer": "frontend-developer",
        "backend-developer": "backend-developer",
        "backend developer": "backend-developer",
        "fullstack-developer": "fullstack-developer",
        "fullstack developer": "fullstack-developer",
        "full stack developer": "fullstack-developer",
        "sde": "sde",
        "sdet": "sdet",
    }
    return role_mapping.get(role_lower)


def normalize_seniority(level: str) -> Optional[SeniorityLevel]:
    """Normalize seniority level string to match SeniorityLevel literal type"""
    level_lower = level.lower().replace(" ", "-")
    level_mapping = {
        "entry-level": "entry-level",
        "entry level": "entry-level",
        "staff": "staff",
        "senior": "senior",
        "lead": "lead",
        "manager": "manager",
    }
    return level_mapping.get(level_lower)


@app.post("/api/analyze-resume")
@limiter.limit(f"{settings.max_requests_per_minute}/minute")
async def analyze_resume(
    request: Request,
    file: UploadFile = File(..., description="Resume file (PDF, DOC, or DOCX)"),
    job_role: Optional[str] = Form(None, description="Job role (e.g., 'ai-engineer', 'sde')"),
    seniority_level: Optional[str] = Form(None, description="Seniority level (e.g., 'entry-level', 'senior')"),
    job_description: Optional[str] = Form(None, description="Job description text")
):
    """
    Analyze a resume against a job description.
    
    Either provide:
    - job_description (text), OR
    - Both job_role and seniority_level (to use default JD)
    """
    try:
        logger.info(f"Received resume analysis request - job_role={job_role}, seniority_level={seniority_level}, filename={file.filename}")
        
        # Read file content
        file_content = await file.read()
        file_extension = file.filename.split('.')[-1].lower()
        
        if file_extension not in ['pdf', 'doc', 'docx']:
            raise HTTPException(
                status_code=400,
                detail=f"Unsupported file format: {file_extension}. Supported formats: pdf, doc, docx"
            )
        
        # Normalize job role and seniority level
        normalized_role: Optional[JobRole] = None
        normalized_seniority: Optional[SeniorityLevel] = None
        
        if job_role:
            normalized_role = normalize_job_role(job_role)
            if not normalized_role:
                raise HTTPException(
                    status_code=400,
                    detail=f"Invalid job role: '{job_role}'. Valid roles: sde, sdet, ai-engineer, data-analyst, data-engineer, ml-engineer, product-manager, frontend-developer, backend-developer, fullstack-developer"
                )
        
        if seniority_level:
            normalized_seniority = normalize_seniority(seniority_level)
            if not normalized_seniority:
                raise HTTPException(
                    status_code=400,
                    detail=f"Invalid seniority level: '{seniority_level}'. Valid levels: entry-level, staff, senior, lead, manager"
                )
        
        # Get job description
        if job_description and job_description.strip():
            jd_text = job_description.strip()
            logger.info(f"Using provided job_description (length: {len(jd_text)})")
        elif normalized_role and normalized_seniority:
            default_jd = get_default_jd(normalized_role, normalized_seniority)
            if not default_jd:
                available_roles = get_all_roles()
                raise HTTPException(
                    status_code=400,
                    detail=f"No default JD found for {normalized_role} - {normalized_seniority}. Available roles with JDs: {', '.join(available_roles)}. Please provide a job_description instead."
                )
            jd_text = f"{default_jd.description}\n\nRequirements: {', '.join(default_jd.requirements)}\n\nSkills: {', '.join(default_jd.skills)}"
            logger.info(f"Using default JD (length: {len(jd_text)})")
        else:
            raise HTTPException(
                status_code=400,
                detail=f"Either job_description or both job_role and seniority_level must be provided."
            )
        
        # Parse resume (must happen first)
        parser = ResumeParser()
        parsed_resume = await parser.parse(file_content, file_extension)
        
        # Run independent analyses in parallel for speed
        # Initialize all analyzers
        ats_scorer = ATSScorer()
        keyword_intel = KeywordIntelligence()
        structure_analyzer = ResumeStructureAnalyzer()
        insights_generator = AIInsightsGenerator()
        
        # Run independent tasks in parallel (these don't depend on each other)
        ats_score_task = ats_scorer.calculate_score(parsed_resume, jd_text)
        keyword_intelligence_task = keyword_intel.analyze(parsed_resume, jd_text)
        resume_structure_task = structure_analyzer.analyze(parsed_resume)
        ai_insights_task = insights_generator.generate(parsed_resume, jd_text)
        
        # Wait for all parallel tasks to complete
        ats_score, keyword_intelligence, resume_structure, ai_insights = await asyncio.gather(
            ats_score_task,
            keyword_intelligence_task,
            resume_structure_task,
            ai_insights_task
        )
        
        # Missing Keywords depends on keyword_intelligence, so run it after
        missing_kw = MissingKeywordsAnalyzer()
        missing_keywords = await missing_kw.find_missing(parsed_resume, jd_text, keyword_intelligence)
        
        # Convert to dict to ensure proper JSON serialization
        result_dict = {
            "ats_score": float(ats_score),
            "keyword_intelligence": keyword_intelligence,
            "missing_keywords": missing_keywords,
            "resume_structure": resume_structure,
            "ai_insights": ai_insights,
            "parsed_resume": parsed_resume
        }
        
        logger.info(f"Resume analysis completed - ats_score={ats_score}")
        return result_dict
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in analyze_resume: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@app.post("/api/rewrite-resume-text")
@limiter.limit(f"{settings.max_requests_per_minute}/minute")
async def rewrite_resume_text(request: Request, body: dict):
    """
    AI-powered text rewrite based on job description
    """
    try:
        text = body.get("text", "")
        job_description = body.get("job_description", "")
        
        if not text or not job_description:
            raise HTTPException(status_code=400, detail="Both 'text' and 'job_description' are required")
        
        rewrite_service = AIRewriteService()
        rewritten_text = await rewrite_service.rewrite(text, job_description)
        return {"original": text, "rewritten": rewritten_text}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in rewrite_resume_text: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/jobs/roles")
async def get_job_roles():
    """Get all available job roles"""
    return {"roles": get_all_roles()}


@app.get("/api/jobs/seniority-levels")
async def get_seniority_levels():
    """Get all available seniority levels"""
    return {"levels": get_all_seniority_levels()}


@app.post("/api/generate-cover-letter")
@limiter.limit(f"{settings.max_requests_per_minute}/minute")
async def generate_cover_letter(
    request: Request,
    file: UploadFile = File(..., description="Resume file (PDF, DOC, or DOCX)"),
    job_role: Optional[str] = Form(None),
    seniority_level: Optional[str] = Form(None),
    job_description: Optional[str] = Form(None),
    tone: str = Form("professional", description="Tone: professional, friendly, formal, casual"),
    creativity: float = Form(0.5, description="Creativity level: 0.0 to 1.0"),
    length: str = Form("medium", description="Length: short, medium, long")
):
    """Generate a personalized cover letter"""
    try:
        # Read and extract text from resume
        file_content = await file.read()
        file_extension = file.filename.split('.')[-1].lower()
        
        if file_extension not in ['pdf', 'doc', 'docx']:
            raise HTTPException(status_code=400, detail="Unsupported file format")
        
        # Extract text directly (no parsing needed)
        parser = ResumeParser()
        resume_text = await parser.extract_text(file_content, file_extension)
        
        # Get job description
        if job_description and job_description.strip():
            jd_text = job_description.strip()
        elif job_role and seniority_level:
            normalized_role = normalize_job_role(job_role)
            normalized_seniority = normalize_seniority(seniority_level)
            if normalized_role and normalized_seniority:
                default_jd = get_default_jd(normalized_role, normalized_seniority)
                if default_jd:
                    jd_text = f"{default_jd.description}\n\nRequirements: {', '.join(default_jd.requirements)}\n\nSkills: {', '.join(default_jd.skills)}"
                else:
                    raise HTTPException(status_code=400, detail="No default JD found. Please provide job_description.")
            else:
                raise HTTPException(status_code=400, detail="Invalid job_role or seniority_level")
        else:
            raise HTTPException(status_code=400, detail="Either job_description or both job_role and seniority_level must be provided")
        
        # Generate cover letter
        generator = CoverLetterGenerator()
        cover_letter = await generator.generate(
            resume_text,
            jd_text,
            tone=tone,
            creativity=creativity,
            length=length
        )
        
        return {"cover_letter": cover_letter}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in generate_cover_letter: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/generate-cold-email")
@limiter.limit(f"{settings.max_requests_per_minute}/minute")
async def generate_cold_email(
    request: Request,
    file: UploadFile = File(..., description="Resume file (PDF, DOC, or DOCX)"),
    job_role: Optional[str] = Form(None),
    seniority_level: Optional[str] = Form(None),
    job_description: Optional[str] = Form(None),
    recipient_name: str = Form("", description="Recipient's name"),
    recipient_title: str = Form("", description="Recipient's title/role"),
    purpose: str = Form("job_application", description="Purpose: job_application, networking, informational_interview, referral_request"),
    tone: str = Form("professional", description="Tone: professional, friendly, casual, formal"),
    creativity: float = Form(0.5, description="Creativity level: 0.0 to 1.0"),
    length: str = Form("short", description="Length: short, medium, long")
):
    """Generate a personalized cold email"""
    try:
        # Read and extract text from resume
        file_content = await file.read()
        file_extension = file.filename.split('.')[-1].lower()
        
        if file_extension not in ['pdf', 'doc', 'docx']:
            raise HTTPException(status_code=400, detail="Unsupported file format")
        
        # Extract text directly (no parsing needed)
        parser = ResumeParser()
        resume_text = await parser.extract_text(file_content, file_extension)
        
        # Get job description or context
        if job_description and job_description.strip():
            jd_text = job_description.strip()
        elif job_role and seniority_level:
            normalized_role = normalize_job_role(job_role)
            normalized_seniority = normalize_seniority(seniority_level)
            if normalized_role and normalized_seniority:
                default_jd = get_default_jd(normalized_role, normalized_seniority)
                if default_jd:
                    jd_text = f"{default_jd.description}\n\nRequirements: {', '.join(default_jd.requirements)}"
                else:
                    jd_text = f"Position: {normalized_role} - {normalized_seniority}"
            else:
                jd_text = "Professional outreach"
        else:
            jd_text = "Professional outreach"
        
        # Generate cold email
        generator = ColdEmailGenerator()
        email = await generator.generate(
            resume_text,
            jd_text,
            recipient_name=recipient_name,
            recipient_title=recipient_title,
            purpose=purpose,
            tone=tone,
            creativity=creativity,
            length=length
        )
        
        return {"email": email}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in generate_cold_email: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/generate-linkedin-reachout")
@limiter.limit(f"{settings.max_requests_per_minute}/minute")
async def generate_linkedin_reachout(
    request: Request,
    file: UploadFile = File(..., description="Resume file (PDF, DOC, or DOCX)"),
    job_role: Optional[str] = Form(None),
    seniority_level: Optional[str] = Form(None),
    job_description: Optional[str] = Form(None),
    recipient_name: str = Form("", description="Recipient's name"),
    recipient_title: str = Form("", description="Recipient's title/role"),
    message_type: str = Form("connection_request", description="Type: connection_request, follow_up, thank_you, informational_interview"),
    tone: str = Form("professional", description="Tone: professional, friendly, casual"),
    creativity: float = Form(0.5, description="Creativity level: 0.0 to 1.0"),
    length: str = Form("short", description="Length: short, medium")
):
    """Generate a personalized LinkedIn message"""
    try:
        # Read and extract text from resume
        file_content = await file.read()
        file_extension = file.filename.split('.')[-1].lower()
        
        if file_extension not in ['pdf', 'doc', 'docx']:
            raise HTTPException(status_code=400, detail="Unsupported file format")
        
        # Extract text directly (no parsing needed)
        parser = ResumeParser()
        resume_text = await parser.extract_text(file_content, file_extension)
        
        # Get job description or context
        if job_description and job_description.strip():
            jd_text = job_description.strip()
        elif job_role and seniority_level:
            normalized_role = normalize_job_role(job_role)
            normalized_seniority = normalize_seniority(seniority_level)
            if normalized_role and normalized_seniority:
                default_jd = get_default_jd(normalized_role, normalized_seniority)
                if default_jd:
                    jd_text = f"{default_jd.description}\n\nRequirements: {', '.join(default_jd.requirements)}"
                else:
                    jd_text = f"Position: {normalized_role} - {normalized_seniority}"
            else:
                jd_text = "Professional networking"
        else:
            jd_text = "Professional networking"
        
        # Generate LinkedIn message
        generator = LinkedInReachOutGenerator()
        message = await generator.generate(
            resume_text,
            jd_text,
            recipient_name=recipient_name,
            recipient_title=recipient_title,
            message_type=message_type,
            tone=tone,
            creativity=creativity,
            length=length
        )
        
        return {"message": message}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in generate_linkedin_reachout: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug,
        log_level="info",
    )
