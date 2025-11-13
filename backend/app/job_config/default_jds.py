"""
Default Job Descriptions for different roles and seniority levels
"""

from typing import Dict, List, Literal, Optional
from pydantic import BaseModel

JobRole = Literal[
    "sde",
    "sdet",
    "ai-engineer",
    "data-analyst",
    "data-engineer",
    "ml-engineer",
    "product-manager",
    "frontend-developer",
    "backend-developer",
    "fullstack-developer"
]

SeniorityLevel = Literal[
    "entry-level",
    "staff",
    "senior",
    "lead",
    "manager"
]


class JobDescription(BaseModel):
    role: JobRole
    seniority: SeniorityLevel
    title: str
    description: str
    requirements: List[str]
    skills: List[str]
    responsibilities: List[str]


# Default JDs - Full Stack Developer examples
DEFAULT_JDS: Dict[JobRole, Dict[SeniorityLevel, JobDescription]] = {
    "fullstack-developer": {
        "entry-level": JobDescription(
            role="fullstack-developer",
            seniority="entry-level",
            title="Full Stack Developer - Entry Level",
            description="Start your career as a Full Stack Developer working on both frontend and backend technologies.",
            requirements=[
                "Bachelor's degree in Computer Science or related field",
                "Knowledge of frontend (HTML, CSS, JavaScript) and backend technologies",
                "Understanding of full-stack frameworks",
                "Basic knowledge of databases",
                "Understanding of version control"
            ],
            skills=["HTML/CSS/JavaScript", "React/Vue/Angular", "Node.js/Python", "Database", "REST APIs", "Git", "Basic Testing"],
            responsibilities=[
                "Develop full-stack features",
                "Build user interfaces and APIs",
                "Write database queries",
                "Fix bugs across the stack",
                "Collaborate with team members"
            ]
        ),
        "senior": JobDescription(
            role="fullstack-developer",
            seniority="senior",
            title="Senior Full Stack Developer",
            description="Build end-to-end applications with expertise in both frontend and backend technologies.",
            requirements=[
                "3-5 years of full-stack development experience",
                "Strong proficiency in frontend and backend technologies",
                "Experience with system design",
                "Knowledge of cloud platforms",
                "Understanding of scalability"
            ],
            skills=["React/Vue/Angular", "Node.js/Python/Java", "TypeScript", "Database Systems", "REST/GraphQL", "State Management", "Testing", "CI/CD"],
            responsibilities=[
                "Develop full-stack features",
                "Design system architecture",
                "Optimize application performance",
                "Mentor junior developers",
                "Participate in code reviews"
            ]
        ),
        "staff": JobDescription(
            role="fullstack-developer",
            seniority="staff",
            title="Full Stack Developer - Staff",
            description="Lead full-stack development initiatives, design end-to-end systems, and mentor junior developers.",
            requirements=[
                "5+ years of full-stack development experience",
                "Expert-level proficiency in both frontend and backend",
                "Deep understanding of system architecture",
                "Experience with modern frameworks and tools",
                "Strong leadership abilities"
            ],
            skills=["Full Stack Frameworks", "System Design", "Cloud Platforms", "State Management", "API Development", "Database Design", "DevOps", "Testing"],
            responsibilities=[
                "Design and architect full-stack systems",
                "Mentor junior developers",
                "Optimize application performance",
                "Lead technical decisions",
                "Establish best practices"
            ]
        ),
        "lead": JobDescription(
            role="fullstack-developer",
            seniority="lead",
            title="Lead Full Stack Developer",
            description="Lead full-stack engineering teams, set technical direction, and drive architecture decisions.",
            requirements=[
                "7+ years of full-stack development experience",
                "Proven leadership experience",
                "Expert in system architecture",
                "Strong communication skills",
                "Experience with large-scale applications"
            ],
            skills=["Technical Leadership", "Full Stack Architecture", "Team Management", "Cloud Infrastructure", "DevOps", "Performance Optimization", "Strategic Planning"],
            responsibilities=[
                "Lead full-stack engineering teams",
                "Define technical strategy",
                "Architect scalable systems",
                "Mentor and develop team members",
                "Collaborate with product teams"
            ]
        ),
        "manager": JobDescription(
            role="fullstack-developer",
            seniority="manager",
            title="Full Stack Engineering Manager",
            description="Manage full-stack engineering teams, drive technical excellence, and ensure successful project delivery.",
            requirements=[
                "8+ years of full-stack development experience",
                "3+ years of engineering management experience",
                "Strong leadership and people management skills",
                "Experience with agile methodologies",
                "Excellent communication skills"
            ],
            skills=["Team Management", "Project Management", "Agile Methodologies", "Full Stack Strategy", "Hiring", "Performance Management"],
            responsibilities=[
                "Manage and grow full-stack teams",
                "Drive project planning and execution",
                "Hire and develop talent",
                "Set technical direction",
                "Collaborate with cross-functional leaders"
            ]
        )
    },
    "frontend-developer": {
        "entry-level": JobDescription(
            role="frontend-developer",
            seniority="entry-level",
            title="Frontend Developer - Entry Level",
            description="Join our team as an entry-level Frontend Developer to build beautiful and responsive user interfaces.",
            requirements=[
                "Bachelor's degree in Computer Science or related field",
                "Knowledge of HTML, CSS, and JavaScript",
                "Understanding of responsive design principles",
                "Familiarity with at least one frontend framework (React, Vue, Angular)",
                "Basic understanding of version control"
            ],
            skills=["HTML/CSS", "JavaScript", "React/Vue/Angular", "Responsive Design", "Git", "Basic Testing"],
            responsibilities=[
                "Build responsive user interfaces",
                "Implement UI/UX designs",
                "Fix frontend bugs",
                "Write clean, maintainable code",
                "Collaborate with designers and backend developers"
            ]
        ),
        "senior": JobDescription(
            role="frontend-developer",
            seniority="senior",
            title="Senior Frontend Developer",
            description="Build complex, performant frontend applications using modern technologies and best practices.",
            requirements=[
                "3-5 years of frontend development experience",
                "Strong proficiency in React, Vue, or Angular",
                "Experience with state management libraries",
                "Knowledge of performance optimization techniques",
                "Understanding of modern build tools"
            ],
            skills=["React/Vue/Angular", "TypeScript", "State Management (Redux, Zustand)", "CSS-in-JS", "Testing", "Build Tools", "REST/GraphQL"],
            responsibilities=[
                "Develop complex frontend features",
                "Optimize application performance",
                "Mentor junior developers",
                "Participate in code reviews",
                "Collaborate with UX/UI designers"
            ]
        ),
        "staff": JobDescription(
            role="frontend-developer",
            seniority="staff",
            title="Frontend Developer - Staff",
            description="Lead frontend development initiatives, architect scalable frontend systems, and mentor junior developers.",
            requirements=[
                "5+ years of frontend development experience",
                "Expert-level proficiency in modern JavaScript frameworks",
                "Deep understanding of frontend architecture and state management",
                "Experience with performance optimization",
                "Strong leadership abilities"
            ],
            skills=["React/Vue/Angular", "TypeScript", "State Management", "Performance Optimization", "Webpack/Vite", "Testing (Jest, Cypress)", "Accessibility", "Design Systems"],
            responsibilities=[
                "Architect frontend applications",
                "Mentor junior developers",
                "Optimize application performance",
                "Lead technical decisions",
                "Establish best practices"
            ]
        ),
        "lead": JobDescription(
            role="frontend-developer",
            seniority="lead",
            title="Lead Frontend Developer",
            description="Lead frontend engineering teams, set technical direction, and drive frontend architecture decisions.",
            requirements=[
                "7+ years of frontend development experience",
                "Proven leadership experience",
                "Expert in frontend architecture and design patterns",
                "Strong communication skills",
                "Experience with large-scale applications"
            ],
            skills=["Technical Leadership", "Frontend Architecture", "Team Management", "Performance Optimization", "Design Systems", "Micro-frontends", "CI/CD"],
            responsibilities=[
                "Lead frontend engineering teams",
                "Define frontend technical strategy",
                "Architect scalable frontend systems",
                "Mentor and develop team members",
                "Collaborate with product and design teams"
            ]
        ),
        "manager": JobDescription(
            role="frontend-developer",
            seniority="manager",
            title="Frontend Engineering Manager",
            description="Manage frontend engineering teams, drive technical excellence, and ensure successful delivery of frontend projects.",
            requirements=[
                "8+ years of frontend development experience",
                "3+ years of engineering management experience",
                "Strong leadership and people management skills",
                "Experience with agile methodologies",
                "Excellent communication skills"
            ],
            skills=["Team Management", "Project Management", "Agile Methodologies", "Frontend Strategy", "Hiring", "Performance Management"],
            responsibilities=[
                "Manage and grow frontend teams",
                "Drive project planning and execution",
                "Hire and develop talent",
                "Set technical direction",
                "Collaborate with cross-functional leaders"
            ]
        )
    },
    "backend-developer": {
        "entry-level": JobDescription(
            role="backend-developer",
            seniority="entry-level",
            title="Backend Developer - Entry Level",
            description="Start your career as a Backend Developer building robust server-side applications and APIs.",
            requirements=[
                "Bachelor's degree in Computer Science or related field",
                "Knowledge of at least one backend language (Node.js, Python, Java, Go)",
                "Understanding of RESTful APIs",
                "Basic knowledge of databases (SQL or NoSQL)",
                "Understanding of version control"
            ],
            skills=["Node.js/Python/Java/Go", "REST APIs", "Database (SQL/NoSQL)", "Git", "Basic Testing", "API Documentation"],
            responsibilities=[
                "Develop backend APIs",
                "Write database queries",
                "Fix bugs and implement features",
                "Write unit tests",
                "Collaborate with frontend developers"
            ]
        ),
        "senior": JobDescription(
            role="backend-developer",
            seniority="senior",
            title="Senior Backend Developer",
            description="Build scalable, high-performance backend systems using modern technologies and best practices.",
            requirements=[
                "3-5 years of backend development experience",
                "Strong proficiency in backend technologies",
                "Experience with system design and architecture",
                "Knowledge of cloud platforms",
                "Understanding of scalability and performance"
            ],
            skills=["Backend Frameworks", "System Design", "Cloud Computing", "Database Systems", "API Development", "Caching", "Message Queues", "Testing"],
            responsibilities=[
                "Develop scalable backend services",
                "Design database schemas",
                "Optimize application performance",
                "Mentor junior developers",
                "Participate in architectural discussions"
            ]
        ),
        "staff": JobDescription(
            role="backend-developer",
            seniority="staff",
            title="Backend Developer - Staff",
            description="Lead backend development initiatives, design scalable systems, and mentor junior engineers.",
            requirements=[
                "5+ years of backend development experience",
                "Expert-level proficiency in multiple backend technologies",
                "Deep understanding of system architecture and design patterns",
                "Experience with microservices and distributed systems",
                "Strong leadership abilities"
            ],
            skills=["System Design", "Microservices", "Cloud Platforms", "Database Design", "API Architecture", "Message Queues", "Caching", "DevOps"],
            responsibilities=[
                "Design and architect backend systems",
                "Mentor junior developers",
                "Optimize system performance",
                "Lead technical decisions",
                "Establish best practices"
            ]
        ),
        "lead": JobDescription(
            role="backend-developer",
            seniority="lead",
            title="Lead Backend Developer",
            description="Lead backend engineering teams, set technical direction, and drive backend architecture decisions.",
            requirements=[
                "7+ years of backend development experience",
                "Proven leadership experience",
                "Expert in system architecture and design patterns",
                "Strong communication skills",
                "Experience with large-scale systems"
            ],
            skills=["Technical Leadership", "System Architecture", "Team Management", "Microservices", "Cloud Infrastructure", "DevOps", "Performance Optimization"],
            responsibilities=[
                "Lead backend engineering teams",
                "Define backend technical strategy",
                "Architect scalable systems",
                "Mentor and develop team members",
                "Collaborate with product and infrastructure teams"
            ]
        ),
        "manager": JobDescription(
            role="backend-developer",
            seniority="manager",
            title="Backend Engineering Manager",
            description="Manage backend engineering teams, drive technical excellence, and ensure successful delivery of backend projects.",
            requirements=[
                "8+ years of backend development experience",
                "3+ years of engineering management experience",
                "Strong leadership and people management skills",
                "Experience with agile methodologies",
                "Excellent communication skills"
            ],
            skills=["Team Management", "Project Management", "Agile Methodologies", "Backend Strategy", "Hiring", "Performance Management"],
            responsibilities=[
                "Manage and grow backend teams",
                "Drive project planning and execution",
                "Hire and develop talent",
                "Set technical direction",
                "Collaborate with cross-functional leaders"
            ]
        )
    },
    "sde": {
        "entry-level": JobDescription(
            role="sde",
            seniority="entry-level",
            title="Software Development Engineer - Entry Level",
            description="We are seeking a motivated Software Development Engineer to join our team. You will work on building scalable software solutions and learn from experienced engineers.",
            requirements=[
                "Bachelor's degree in Computer Science or related field",
                "Strong programming fundamentals in at least one language (Java, Python, JavaScript, C++)",
                "Understanding of data structures and algorithms",
                "Basic knowledge of software development lifecycle",
                "Good problem-solving skills"
            ],
            skills=["Programming", "Data Structures", "Algorithms", "Version Control (Git)", "Basic Testing"],
            responsibilities=[
                "Write clean, maintainable code under supervision",
                "Participate in code reviews",
                "Fix bugs and implement small features",
                "Learn and apply best practices",
                "Collaborate with team members"
            ]
        ),
        "senior": JobDescription(
            role="sde",
            seniority="senior",
            title="Senior Software Development Engineer",
            description="Join our team as a Senior SDE to build robust, scalable applications. You'll work on challenging problems and contribute to architectural decisions.",
            requirements=[
                "3-5 years of software development experience",
                "Strong proficiency in multiple programming languages",
                "Experience with system design and architecture",
                "Knowledge of cloud platforms and distributed systems",
                "Excellent problem-solving and debugging skills"
            ],
            skills=["System Design", "Cloud Computing", "API Development", "Database Systems", "Testing Frameworks", "CI/CD", "Agile/Scrum"],
            responsibilities=[
                "Design and develop scalable software solutions",
                "Participate in architectural discussions",
                "Mentor junior engineers",
                "Optimize application performance",
                "Collaborate with cross-functional teams"
            ]
        ),
        "staff": JobDescription(
            role="sde",
            seniority="staff",
            title="Software Development Engineer - Staff",
            description="We are looking for an experienced Software Development Engineer who can design and implement complex systems, mentor junior engineers, and drive technical decisions.",
            requirements=[
                "5+ years of software development experience",
                "Expert-level proficiency in multiple programming languages",
                "Deep understanding of system design and architecture",
                "Experience with distributed systems and microservices",
                "Strong leadership and mentoring abilities"
            ],
            skills=["System Design", "Microservices", "Cloud Platforms (AWS/Azure/GCP)", "Database Design", "API Development", "DevOps", "Agile Methodologies"],
            responsibilities=[
                "Design and architect scalable systems",
                "Mentor junior engineers and conduct code reviews",
                "Make critical technical decisions",
                "Optimize system performance and reliability",
                "Lead cross-functional initiatives"
            ]
        ),
        "lead": JobDescription(
            role="sde",
            seniority="lead",
            title="Lead Software Development Engineer",
            description="Lead a team of engineers in building cutting-edge software solutions. Drive technical strategy and ensure high-quality deliverables.",
            requirements=[
                "7+ years of software development experience",
                "Proven leadership experience",
                "Expert in system architecture and design",
                "Strong communication and stakeholder management skills",
                "Experience with large-scale distributed systems"
            ],
            skills=["Technical Leadership", "System Architecture", "Team Management", "Strategic Planning", "Cloud Infrastructure", "DevOps", "Performance Optimization"],
            responsibilities=[
                "Lead and mentor engineering teams",
                "Define technical strategy and roadmap",
                "Architect complex systems",
                "Collaborate with product and business teams",
                "Ensure code quality and best practices"
            ]
        ),
        "manager": JobDescription(
            role="sde",
            seniority="manager",
            title="Software Engineering Manager",
            description="Manage a team of software engineers, drive technical excellence, and ensure successful project delivery.",
            requirements=[
                "8+ years of software development experience",
                "3+ years of engineering management experience",
                "Strong leadership and people management skills",
                "Experience with agile methodologies",
                "Excellent communication and organizational skills"
            ],
            skills=["Team Management", "Project Management", "Agile Methodologies", "Technical Strategy", "Hiring", "Performance Management", "Stakeholder Communication"],
            responsibilities=[
                "Manage and grow engineering teams",
                "Drive project planning and execution",
                "Hire and develop talent",
                "Set technical direction and standards",
                "Collaborate with cross-functional leaders"
            ]
        )
    },
    "ai-engineer": {
        "entry-level": JobDescription(
            role="ai-engineer",
            seniority="entry-level",
            title="AI Engineer - Entry Level",
            description="Start your career in AI and machine learning. You will work on implementing ML models, processing data, and learning from experienced AI engineers.",
            requirements=[
                "Bachelor's degree in Computer Science, Data Science, or related field",
                "Fundamental understanding of machine learning concepts",
                "Proficiency in Python programming",
                "Basic knowledge of statistics and linear algebra",
                "Familiarity with ML libraries (TensorFlow, PyTorch, or scikit-learn)"
            ],
            skills=["Python", "Machine Learning", "TensorFlow/PyTorch", "Data Science", "NumPy", "Pandas", "Statistics"],
            responsibilities=[
                "Implement and train basic ML models",
                "Process and clean datasets",
                "Evaluate model performance",
                "Collaborate with data scientists and engineers",
                "Learn and apply ML best practices"
            ]
        ),
        "senior": JobDescription(
            role="ai-engineer",
            seniority="senior",
            title="Senior AI Engineer",
            description="Build production ML systems and models. Design and deploy scalable AI solutions that solve real-world problems.",
            requirements=[
                "3-5 years of ML/AI engineering experience",
                "Strong expertise in deep learning and neural networks",
                "Experience with MLOps and model deployment",
                "Knowledge of cloud ML platforms (AWS SageMaker, GCP AI Platform, Azure ML)",
                "Understanding of model optimization and production systems"
            ],
            skills=["Machine Learning", "Deep Learning", "MLOps", "Cloud ML", "Model Deployment", "TensorFlow/PyTorch", "Docker", "Kubernetes"],
            responsibilities=[
                "Develop and deploy production ML models",
                "Build ML pipelines and infrastructure",
                "Optimize model performance and latency",
                "Mentor junior AI engineers",
                "Collaborate with product and engineering teams"
            ]
        ),
        "staff": JobDescription(
            role="ai-engineer",
            seniority="staff",
            title="AI Engineer - Staff",
            description="Lead AI initiatives and develop advanced ML systems. Drive technical decisions and establish best practices for AI engineering.",
            requirements=[
                "5+ years of ML/AI engineering experience",
                "Expert-level proficiency in ML/DL frameworks",
                "Deep understanding of ML research and state-of-the-art techniques",
                "Experience with large-scale ML systems",
                "Strong leadership and mentoring abilities"
            ],
            skills=["Deep Learning", "MLOps", "Model Deployment", "ML Infrastructure", "Production ML", "Research", "Leadership"],
            responsibilities=[
                "Design and architect ML systems",
                "Lead AI/ML projects and initiatives",
                "Mentor and develop AI engineering team",
                "Drive technical strategy for AI",
                "Research and implement cutting-edge ML techniques"
            ]
        ),
        "lead": JobDescription(
            role="ai-engineer",
            seniority="lead",
            title="Lead AI Engineer",
            description="Lead AI engineering teams and drive ML strategy. Set technical direction and ensure successful delivery of AI projects.",
            requirements=[
                "7+ years of ML/AI engineering experience",
                "Proven leadership experience in AI teams",
                "Expert in ML architecture and system design",
                "Strong communication and strategic thinking",
                "Experience with large-scale AI systems"
            ],
            skills=["AI Strategy", "Team Leadership", "ML Architecture", "MLOps", "Research", "Strategic Planning"],
            responsibilities=[
                "Lead AI engineering teams",
                "Define ML strategy and roadmap",
                "Architect scalable ML systems",
                "Mentor and develop team members",
                "Collaborate with research and product teams"
            ]
        ),
        "manager": JobDescription(
            role="ai-engineer",
            seniority="manager",
            title="AI Engineering Manager",
            description="Manage AI engineering teams and drive AI initiatives. Ensure technical excellence and successful delivery of AI projects.",
            requirements=[
                "8+ years of ML/AI engineering experience",
                "3+ years of engineering management experience",
                "Strong leadership and people management skills",
                "Experience with agile methodologies",
                "Excellent communication and organizational skills"
            ],
            skills=["Team Management", "AI Strategy", "MLOps", "Hiring", "Performance Management", "Project Management"],
            responsibilities=[
                "Manage and grow AI engineering teams",
                "Drive AI strategy and initiatives",
                "Hire and develop AI talent",
                "Set technical direction and standards",
                "Collaborate with cross-functional leaders"
            ]
        )
    }
}


def get_default_jd(role: JobRole, seniority: SeniorityLevel) -> Optional[JobDescription]:
    """Get default job description for a role and seniority level"""
    return DEFAULT_JDS.get(role, {}).get(seniority)


def get_all_roles() -> List[JobRole]:
    """Get all available job roles"""
    return list(DEFAULT_JDS.keys())


def get_all_seniority_levels() -> List[SeniorityLevel]:
    """Get all available seniority levels"""
    return ["entry-level", "staff", "senior", "lead", "manager"]

