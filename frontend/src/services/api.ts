/**
 * API service for communicating with the FastAPI backend
 */
import axios from "axios";
import type {
  VisualizationData,
  VisualizationRequest,
  ExamplesResponse,
  ErrorResponse,
} from "../types/visualization";
import type { PortfolioData } from "../types/portfolio";

// Configure base URL - defaults to localhost:8000 in development
const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 30000, // 30 second timeout for AI generation
  headers: {
    "Content-Type": "application/json",
  },
});

/**
 * Generate a visualization for a given topic
 */
export async function generateVisualization(
  topic: string
): Promise<VisualizationData> {
  try {
    const request: VisualizationRequest = { topic };

    const response = await api.post<VisualizationData>(
      "/api/generate-visualization",
      request
    );

    if (!response.data.success) {
      throw new Error("Visualization generation failed");
    }

    return response.data;
  } catch (error) {
    if (axios.isAxiosError(error)) {
      if (error.response?.status === 429) {
        throw new Error("Rate limit exceeded. Please try again in a minute.");
      }

      const errorData = error.response?.data as ErrorResponse | undefined;
      throw new Error(
        errorData?.error || error.message || "Failed to generate visualization"
      );
    }

    throw error;
  }
}

/**
 * Get example topics
 */
export async function getExamples(): Promise<ExamplesResponse> {
  try {
    const response = await api.get<ExamplesResponse>("/api/examples");
    return response.data;
  } catch (error) {
    console.error("Failed to fetch examples:", error);
    // Return fallback examples if API fails
    return {
      examples: [
        {
          category: "Computer Science",
          topics: [
            "Binary Search Tree",
            "Merge Sort Algorithm",
            "How Hash Tables Work",
          ],
        },
        {
          category: "Biology",
          topics: ["How Photosynthesis Works", "Cell Division (Mitosis)"],
        },
        {
          category: "Physics",
          topics: ["Newton's Laws of Motion", "Electric Circuit Flow"],
        },
      ],
    };
  }
}

/**
 * Health check
 */
export async function healthCheck(): Promise<boolean> {
  try {
    const response = await api.get("/health");
    return response.status === 200;
  } catch (error) {
    return false;
  }
}

/**
 * Parse resume using Gemini API
 */
export async function parseResume(
  base64Data: string,
  mimeType: string
): Promise<PortfolioData> {
  try {
    const response = await api.post<PortfolioData>("/api/parse-resume", {
      base64Data,
      mimeType,
    });

    return response.data;
  } catch (error) {
    if (axios.isAxiosError(error)) {
      const errorData = error.response?.data as ErrorResponse | undefined;
      throw new Error(
        errorData?.error || "Failed to parse resume. Please try a different file."
      );
    }
    throw error;
  }
}

// Resume ATS Analyzer Types
export interface AnalyzeResumeRequest {
  file: File;
  jobRole?: string;
  seniorityLevel?: string;
  jobDescription?: string;
}

export interface AnalyzeResumeResponse {
  ats_score: number;
  keyword_intelligence: KeywordIntelligence[];
  missing_keywords: string[];
  resume_structure: ResumeStructure;
  ai_insights: AIInsights;
  parsed_resume: any;
}

export interface KeywordIntelligence {
  name: string;
  match: number;
  breakdown: {
    professional_years: number;
    project_years: number;
    has_certification: boolean;
  };
}

export interface ResumeStructure {
  sections: SectionStatus[];
  overall_completeness: number;
}

export interface SectionStatus {
  name: string;
  status: 'complete' | 'warning' | 'incomplete';
  details?: string;
}

export interface AIInsights {
  strengths: InsightItem[];
  opportunities: InsightItem[];
  critical_issues: InsightItem[];
}

export interface InsightItem {
  title: string;
  description: string;
}

export interface RewriteRequest {
  text: string;
  job_description: string;
}

export interface RewriteResponse {
  original: string;
  rewritten: string;
}

/**
 * Analyze resume for ATS compatibility
 */
export async function analyzeResume(
  request: AnalyzeResumeRequest
): Promise<AnalyzeResumeResponse> {
  try {
    const formData = new FormData();
    formData.append('file', request.file);
    
    if (request.jobRole) {
      formData.append('job_role', request.jobRole);
    }
    if (request.seniorityLevel) {
      formData.append('seniority_level', request.seniorityLevel);
    }
    if (request.jobDescription) {
      formData.append('job_description', request.jobDescription);
    }

    const response = await api.post<AnalyzeResumeResponse>(
      "/api/analyze-resume",
      formData,
      {
        headers: {
          "Content-Type": "multipart/form-data",
        },
        timeout: 300000, // 5 minutes for analysis
      }
    );

    return response.data;
  } catch (error) {
    if (axios.isAxiosError(error)) {
      const errorData = error.response?.data as ErrorResponse | undefined;
      throw new Error(
        errorData?.error || errorData?.detail || error.message || "Failed to analyze resume"
      );
    }
    throw error;
  }
}

/**
 * Rewrite resume text using AI
 */
export async function rewriteResumeText(
  request: RewriteRequest
): Promise<RewriteResponse> {
  try {
    const response = await api.post<RewriteResponse>(
      "/api/rewrite-resume-text",
      request
    );
    return response.data;
  } catch (error) {
    if (axios.isAxiosError(error)) {
      const errorData = error.response?.data as ErrorResponse | undefined;
      throw new Error(
        errorData?.error || errorData?.detail || error.message || "Failed to rewrite text"
      );
    }
    throw error;
  }
}

/**
 * Get all available job roles
 */
export async function getJobRoles(): Promise<string[]> {
  try {
    const response = await api.get<{ roles: string[] }>("/api/jobs/roles");
    return response.data.roles;
  } catch (error) {
    console.error("Failed to fetch job roles:", error);
    return [];
  }
}

/**
 * Get all available seniority levels
 */
export async function getSeniorityLevels(): Promise<string[]> {
  try {
    const response = await api.get<{ levels: string[] }>("/api/jobs/seniority-levels");
    return response.data.levels;
  } catch (error) {
    console.error("Failed to fetch seniority levels:", error);
    return [];
  }
}

// Cover Letter Generator
export interface GenerateCoverLetterRequest {
  file: File;
  jobRole?: string;
  seniorityLevel?: string;
  jobDescription?: string;
  tone?: string;
  creativity?: number;
  length?: string;
}

export interface GenerateCoverLetterResponse {
  cover_letter: string;
}

export async function generateCoverLetter(
  request: GenerateCoverLetterRequest
): Promise<GenerateCoverLetterResponse> {
  try {
    const formData = new FormData();
    formData.append("file", request.file);
    if (request.jobRole) formData.append("job_role", request.jobRole);
    if (request.seniorityLevel) formData.append("seniority_level", request.seniorityLevel);
    if (request.jobDescription) formData.append("job_description", request.jobDescription);
    formData.append("tone", request.tone || "professional");
    formData.append("creativity", String(request.creativity || 0.5));
    formData.append("length", request.length || "medium");

    const response = await api.post<GenerateCoverLetterResponse>(
      "/api/generate-cover-letter",
      formData,
      {
        headers: {
          "Content-Type": "multipart/form-data",
        },
        timeout: 120000,
      }
    );
    return response.data;
  } catch (error) {
    if (axios.isAxiosError(error)) {
      throw new Error(error.response?.data?.detail || "Failed to generate cover letter");
    }
    throw error;
  }
}

// Cold Email Generator
export interface GenerateColdEmailRequest {
  file: File;
  jobRole?: string;
  seniorityLevel?: string;
  jobDescription?: string;
  recipientName?: string;
  recipientTitle?: string;
  purpose?: string;
  tone?: string;
  creativity?: number;
  length?: string;
}

export interface GenerateColdEmailResponse {
  email: string;
}

export async function generateColdEmail(
  request: GenerateColdEmailRequest
): Promise<GenerateColdEmailResponse> {
  try {
    const formData = new FormData();
    formData.append("file", request.file);
    if (request.jobRole) formData.append("job_role", request.jobRole);
    if (request.seniorityLevel) formData.append("seniority_level", request.seniorityLevel);
    if (request.jobDescription) formData.append("job_description", request.jobDescription || "");
    formData.append("recipient_name", request.recipientName || "");
    formData.append("recipient_title", request.recipientTitle || "");
    formData.append("purpose", request.purpose || "job_application");
    formData.append("tone", request.tone || "professional");
    formData.append("creativity", String(request.creativity || 0.5));
    formData.append("length", request.length || "short");

    const response = await api.post<GenerateColdEmailResponse>(
      "/api/generate-cold-email",
      formData,
      {
        headers: {
          "Content-Type": "multipart/form-data",
        },
        timeout: 120000,
      }
    );
    return response.data;
  } catch (error) {
    if (axios.isAxiosError(error)) {
      throw new Error(error.response?.data?.detail || "Failed to generate cold email");
    }
    throw error;
  }
}

// LinkedIn Reach Out Generator
export interface GenerateLinkedInReachOutRequest {
  file: File;
  jobRole?: string;
  seniorityLevel?: string;
  jobDescription?: string;
  recipientName?: string;
  recipientTitle?: string;
  messageType?: string;
  tone?: string;
  creativity?: number;
  length?: string;
}

export interface GenerateLinkedInReachOutResponse {
  message: string;
}

export async function generateLinkedInReachOut(
  request: GenerateLinkedInReachOutRequest
): Promise<GenerateLinkedInReachOutResponse> {
  try {
    const formData = new FormData();
    formData.append("file", request.file);
    if (request.jobRole) formData.append("job_role", request.jobRole);
    if (request.seniorityLevel) formData.append("seniority_level", request.seniorityLevel);
    if (request.jobDescription) formData.append("job_description", request.jobDescription || "");
    formData.append("recipient_name", request.recipientName || "");
    formData.append("recipient_title", request.recipientTitle || "");
    formData.append("message_type", request.messageType || "connection_request");
    formData.append("tone", request.tone || "professional");
    formData.append("creativity", String(request.creativity || 0.5));
    formData.append("length", request.length || "short");

    const response = await api.post<GenerateLinkedInReachOutResponse>(
      "/api/generate-linkedin-reachout",
      formData,
      {
        headers: {
          "Content-Type": "multipart/form-data",
        },
        timeout: 120000,
      }
    );
    return response.data;
  } catch (error) {
    if (axios.isAxiosError(error)) {
      throw new Error(error.response?.data?.detail || "Failed to generate LinkedIn message");
    }
    throw error;
  }
}

export default api;
