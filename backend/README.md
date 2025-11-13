# CareerCraftAI - Backend API

FastAPI backend for CareerCraftAI platform, providing AI-powered services for visual learning, portfolio building, resume analysis, and professional content generation.

## Features

- **Resume Analysis**: ATS scoring, keyword intelligence, structure analysis, and AI insights
- **Content Generation**: Cover letters, cold emails, and LinkedIn messages
- **Visual Learning**: AI-powered interactive visualizations
- **Portfolio Building**: AI-powered portfolio generation
- **RESTful API**: Clean, documented API endpoints
- **Rate Limiting**: Protects against abuse (10 requests/minute per IP)
- **CORS Enabled**: Ready for frontend integration
- **Type-Safe**: Full Pydantic validation
- **Production-Ready**: Structured logging, error handling, health checks

## Setup

### 1. Create Virtual Environment

```bash
cd backend
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Environment

Copy `.env.example` to `.env` and add your API keys:

```bash
cp .env.example .env
```

Edit `.env`:
```env
# Required: Choose your AI provider
OPENAI_API_KEY=sk-your-key-here
# OR
ANTHROPIC_API_KEY=sk-ant-your-key-here

AI_PROVIDER=openai  # or 'anthropic'
OPENAI_MODEL=gpt-4-turbo-preview
ANTHROPIC_MODEL=claude-3-5-sonnet-20241022

# Optional: Server configuration
PORT=8000
DEBUG=True
CORS_ORIGINS=http://localhost:5173,http://localhost:3000
```

### 4. Run the Server

```bash
# Development mode (auto-reload)
python run.py

# Or using uvicorn directly
uvicorn app.main:app --reload --port 8000
```

The API will be available at:
- **API**: http://localhost:8000
- **Docs**: http://localhost:8000/api/docs
- **ReDoc**: http://localhost:8000/api/redoc

## API Endpoints

### Resume Analysis

#### POST `/api/analyze-resume`
Comprehensive resume analysis with ATS scoring, keyword intelligence, structure analysis, and AI insights.

**Request:**
- `file`: Resume file (PDF or DOCX)
- `job_description` (optional): Custom job description
- `job_role` (optional): Job role from predefined list
- `seniority_level` (optional): Seniority level from predefined list

**Response:**
```json
{
  "ats_score": 85,
  "keyword_intelligence": {...},
  "missing_keywords": [...],
  "resume_structure": {...},
  "ai_insights": {...}
}
```

#### POST `/api/rewrite-resume-text`
AI-powered text rewriting for resume sections.

**Request:**
- `text`: Text to rewrite
- `context`: Context for rewriting
- `tone`: Desired tone

### Content Generation

#### POST `/api/generate-cover-letter`
Generate personalized cover letter.

**Request:**
- `file`: Resume file
- `job_description` (optional): Job description
- `job_role` (optional): Job role
- `seniority_level` (optional): Seniority level
- `tone`: professional, friendly, formal, casual
- `creativity`: 0.0 to 1.0
- `length`: short, medium, long

#### POST `/api/generate-cold-email`
Generate cold email.

**Request:**
- `file`: Resume file
- `recipient_name`: Recipient name
- `recipient_title`: Recipient title
- `purpose`: job_application, networking, informational_interview, referral_request
- `job_description` (optional): Context
- `tone`, `creativity`, `length`: Generation controls

#### POST `/api/generate-linkedin-reachout`
Generate LinkedIn message.

**Request:**
- `file`: Resume file
- `recipient_name`: Recipient name
- `recipient_title`: Recipient title
- `message_type`: connection_request, follow_up, thank_you, informational_interview
- `job_description` (optional): Context
- `tone`, `creativity`, `length`: Generation controls

### Job Configuration

#### GET `/api/jobs/roles`
Get available job roles.

#### GET `/api/jobs/seniority-levels`
Get available seniority levels.

### Visual Learning

#### POST `/api/generate-visualization`
Generate interactive visualization for a topic.

**Request:**
```json
{
  "topic": "Binary Search Tree"
}
```

#### GET `/api/examples`
Get example topics organized by category.

### Health

#### GET `/health`
Health check endpoint.

## Project Structure

```
backend/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI application with all endpoints
│   ├── config.py            # Configuration management
│   ├── services/            # Business logic services
│   │   ├── __init__.py
│   │   ├── resume_parser.py          # Resume text extraction
│   │   ├── ats_scorer.py             # ATS compatibility scoring
│   │   ├── keyword_intelligence.py  # Keyword analysis
│   │   ├── missing_keywords.py       # Missing keyword detection
│   │   ├── resume_structure.py       # Structure analysis
│   │   ├── ai_insights.py            # AI-powered insights
│   │   ├── ai_rewrite.py             # Text rewriting
│   │   ├── cover_letter_generator.py # Cover letter generation
│   │   ├── cold_email_generator.py   # Cold email generation
│   │   └── linkedin_reachout_generator.py # LinkedIn message generation
│   └── job_config/           # Job description configurations
│       └── default_jds.py   # Default job descriptions
├── requirements.txt          # Python dependencies
├── .env.example             # Environment template
├── .env                     # Your local config (gitignored)
├── run.py                   # Development server
└── README.md
```

## Configuration

All configuration is managed through environment variables (see `.env.example`):

- `OPENAI_API_KEY`: Your OpenAI API key
- `ANTHROPIC_API_KEY`: Your Anthropic API key
- `AI_PROVIDER`: Which AI to use (`openai` or `anthropic`)
- `OPENAI_MODEL`: OpenAI model (default: `gpt-4-turbo-preview`)
- `ANTHROPIC_MODEL`: Claude model (default: `claude-3-5-sonnet-20241022`)
- `MAX_REQUESTS_PER_MINUTE`: Rate limit (default: 10)
- `CORS_ORIGINS`: Allowed origins (default: `http://localhost:5173,http://localhost:3000`)
- `PORT`: Server port (default: 8000)
- `DEBUG`: Debug mode (default: True)

## Rate Limiting

- **Default**: 10 requests per minute per IP address
- Customize via `MAX_REQUESTS_PER_MINUTE` environment variable
- Returns HTTP 429 when limit exceeded

## Error Handling

The API returns structured error responses:

```json
{
  "detail": "Error message"
}
```

## File Processing

### Supported Formats
- **Resumes**: PDF, DOCX
- **Portfolio**: Various text and code formats

### File Size Limits
- Default: 10MB per file
- Configurable via environment variables

## Performance

- **Resume Analysis**: ~40-50 seconds (parallelized processing)
- **Content Generation**: 5-15 seconds per document
- **Visualization Generation**: 5-15 seconds
- **Parallel Processing**: Multiple analysis steps run concurrently for faster results

## Testing

Test the API using the interactive docs at `/api/docs` or with curl:

```bash
# Health check
curl http://localhost:8000/health

# Analyze resume
curl -X POST http://localhost:8000/api/analyze-resume \
  -F "file=@resume.pdf" \
  -F "job_role=Software Engineer" \
  -F "seniority_level=Mid-Level"

# Generate cover letter
curl -X POST http://localhost:8000/api/generate-cover-letter \
  -F "file=@resume.pdf" \
  -F "job_description=We are looking for..." \
  -F "tone=professional" \
  -F "creativity=0.5" \
  -F "length=medium"
```

## Production Deployment

### Using Uvicorn

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

### Using Docker

```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Environment Variables for Production

```env
DEBUG=False
HOST=0.0.0.0
PORT=8000
CORS_ORIGINS=https://yourdomain.com
MAX_REQUESTS_PER_MINUTE=100
```

## Security

- API keys stored in environment variables (never committed)
- Rate limiting enabled by default
- CORS configured for specific origins
- Input validation with Pydantic
- File type validation
- Structured logging for monitoring
- Secure file upload handling

## Dependencies

Key dependencies:
- `fastapi`: Web framework
- `uvicorn`: ASGI server
- `openai`: OpenAI API client
- `anthropic`: Anthropic API client
- `langchain`: AI orchestration
- `pypdf`: PDF processing
- `python-docx`: DOCX processing
- `pydantic`: Data validation
- `slowapi`: Rate limiting
- `numpy`, `pandas`, `scikit-learn`: Data analysis

See `requirements.txt` for complete list.

## License

MIT
