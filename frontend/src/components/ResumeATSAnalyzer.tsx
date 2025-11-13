import React, { useState, useRef, useEffect } from "react";
import {
  ArrowLeft,
  Upload,
  FileText,
  Loader2,
  CheckCircle2,
  AlertCircle,
  Circle,
  TrendingUp,
  Sparkles,
  FileSearch,
  Brain,
  Target,
  Zap,
} from "lucide-react";
import {
  analyzeResume,
  rewriteResumeText,
  getJobRoles,
  getSeniorityLevels,
  type AnalyzeResumeResponse,
} from "../services/api";
import { cn } from "../lib/utils";

interface ResumeATSAnalyzerProps {
  onBack?: () => void;
}

export default function ResumeATSAnalyzer({ onBack }: ResumeATSAnalyzerProps) {
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [jobRole, setJobRole] = useState<string>("");
  const [seniorityLevel, setSeniorityLevel] = useState<string>("");
  const [jobDescription, setJobDescription] = useState<string>("");
  const [analysisData, setAnalysisData] =
    useState<AnalyzeResumeResponse | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [jobRoles, setJobRoles] = useState<string[]>([]);
  const [seniorityLevels, setSeniorityLevels] = useState<string[]>([]);
  const [originalText, setOriginalText] = useState("");
  const [rewriteLoading, setRewriteLoading] = useState(false);
  const [rewrittenText, setRewrittenText] = useState<string>("");
  const [analysisStage, setAnalysisStage] = useState<string>("");
  const fileInputRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    getJobRoles().then(setJobRoles);
    getSeniorityLevels().then(setSeniorityLevels);
  }, []);

  const handleFileSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) {
      if (file.size > 5 * 1024 * 1024) {
        setError("File too large. Please upload a file smaller than 5MB");
        return;
      }
      setSelectedFile(file);
      setError(null);
    }
  };

  const handleDrop = (e: React.DragEvent<HTMLDivElement>) => {
    e.preventDefault();
    const file = e.dataTransfer.files[0];
    if (file) {
      if (file.size > 5 * 1024 * 1024) {
        setError("File too large. Please upload a file smaller than 5MB");
        return;
      }
      setSelectedFile(file);
      setError(null);
    }
  };

  const handleAnalyze = async () => {
    if (!selectedFile) {
      setError("Please select a resume file");
      return;
    }

    if (!jobDescription && (!jobRole || !seniorityLevel)) {
      setError(
        "Please provide either a job description or select both job role and seniority level"
      );
      return;
    }

    setIsLoading(true);
    setError(null);
    setAnalysisData(null);
    setAnalysisStage("parsing");

    // Simulate progress stages (optimized for parallel execution)
    // Parsing happens first, then everything else runs in parallel
    const stages = [
      { name: "parsing", label: "Parsing your resume...", delay: 3000 },
      { name: "scoring", label: "Calculating ATS score...", delay: 2000 },
      { name: "keywords", label: "Analyzing keywords...", delay: 2000 },
      { name: "structure", label: "Checking resume structure...", delay: 2000 },
      { name: "insights", label: "Generating AI insights...", delay: 2000 },
    ];

    let currentStageIndex = 0;
    const updateStage = () => {
      if (currentStageIndex < stages.length) {
        setAnalysisStage(stages[currentStageIndex].name);
        currentStageIndex++;
        if (currentStageIndex < stages.length) {
          setTimeout(updateStage, stages[currentStageIndex - 1].delay);
        }
      }
    };
    updateStage();

    try {
      const result = await analyzeResume({
        file: selectedFile,
        jobRole: jobRole || undefined,
        seniorityLevel: seniorityLevel || undefined,
        jobDescription: jobDescription || undefined,
      });
      setAnalysisData(result);
      setAnalysisStage("complete");
      // Small delay to show completion before hiding loader
      setTimeout(() => {
        setIsLoading(false);
        setAnalysisStage("");
      }, 500);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to analyze resume");
      setIsLoading(false);
      setAnalysisStage("");
    }
  };

  const handleRewrite = async () => {
    if (!originalText.trim()) {
      setError("Please enter text to rewrite");
      return;
    }

    const jd =
      jobDescription || analysisData?.parsed_resume?.professional_summary || "";
    if (!jd) {
      setError("Please provide a job description for context");
      return;
    }

    setRewriteLoading(true);
    try {
      const result = await rewriteResumeText({
        text: originalText,
        job_description: jd,
      });
      setRewrittenText(result.rewritten);
      setError(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to rewrite text");
    } finally {
      setRewriteLoading(false);
    }
  };

  const getStatusIcon = (status: string) => {
    switch (status) {
      case "complete":
        return <CheckCircle2 className="w-5 h-5 text-cyan-400" />;
      case "warning":
        return <AlertCircle className="w-5 h-5 text-yellow-500" />;
      case "incomplete":
        return <Circle className="w-5 h-5 text-gray-400" />;
      default:
        return null;
    }
  };

  const score = analysisData?.ats_score || 0;

  const getStageInfo = (stage: string) => {
    const stages: Record<
      string,
      { icon: React.ReactNode; label: string; description: string }
    > = {
      parsing: {
        icon: <FileSearch className="w-8 h-8" />,
        label: "Parsing Resume",
        description: "Extracting text and structure from your document...",
      },
      scoring: {
        icon: <Target className="w-8 h-8" />,
        label: "Calculating ATS Score",
        description:
          "Analyzing compatibility with applicant tracking systems...",
      },
      keywords: {
        icon: <Zap className="w-8 h-8" />,
        label: "Keyword Analysis",
        description: "Matching skills and keywords with job requirements...",
      },
      structure: {
        icon: <FileText className="w-8 h-8" />,
        label: "Structure Check",
        description: "Reviewing resume sections and completeness...",
      },
      insights: {
        icon: <Brain className="w-8 h-8" />,
        label: "AI Insights",
        description: "Generating personalized recommendations...",
      },
      complete: {
        icon: <CheckCircle2 className="w-8 h-8" />,
        label: "Analysis Complete!",
        description: "Your resume analysis is ready!",
      },
    };
    return stages[stage] || stages.parsing;
  };

  return (
    <div className="min-h-screen bg-[#F0EBE3] text-[#3d405b] p-4 sm:p-6 lg:p-8">
      <div className="max-w-7xl mx-auto">
        {/* Back Button */}
        {onBack && (
          <button
            onClick={onBack}
            className="flex items-center gap-2 text-[#3d405b] hover:text-[#81b29a] transition-colors mb-6 group"
          >
            <ArrowLeft className="w-5 h-5 group-hover:-translate-x-1 transition-transform" />
            <span className="font-medium">Back to Home</span>
          </button>
        )}

        {/* Hero Section */}
        <header className="text-center mb-8">
          <h1 className="text-4xl md:text-5xl font-bold text-[#81b29a] tracking-tight">
            Resume ATS Analyzer
          </h1>
          <p className="mt-2 text-lg text-[#3d405b]/80">
            Optimize your resume with AI-powered insights and beat Applicant
            Tracking Systems
          </p>
        </header>

        {/* Upload Section */}
        <div className="bg-white/50 backdrop-blur-sm p-6 rounded-2xl shadow-lg border border-gray-200/50 mb-8">
          <h2 className="text-xl font-bold text-[#3d405b] mb-4">
            Upload Your Resume
          </h2>

          {/* Upload Area */}
          <div className="mb-6">
            <input
              ref={fileInputRef}
              type="file"
              accept=".pdf,.doc,.docx"
              onChange={handleFileSelect}
              className="hidden"
            />
            <div
              className="border-2 border-dashed border-gray-300 rounded-lg p-6 text-center cursor-pointer hover:border-[#81b29a] transition-colors"
              onDrop={handleDrop}
              onDragOver={(e) => e.preventDefault()}
              onClick={() => fileInputRef.current?.click()}
            >
              {selectedFile ? (
                <div className="flex items-center justify-center gap-2">
                  <FileText className="w-6 h-6 text-[#81b29a]" />
                  <span className="text-sm font-medium text-[#3d405b]">
                    {selectedFile.name}
                  </span>
                </div>
              ) : (
                <div className="flex flex-col items-center gap-2">
                  <Upload className="w-8 h-8 text-gray-400" />
                  <span className="text-sm text-gray-600">
                    Click to upload or drag and drop
                  </span>
                  <p className="text-xs text-gray-500 mt-2">
                    Supports PDF, DOC, DOCX (Max 5MB)
                  </p>
                </div>
              )}
            </div>
          </div>

          <div className="space-y-4">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Job Role (Optional)
                </label>
                <select
                  value={jobRole}
                  onChange={(e) => setJobRole(e.target.value)}
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-[#81b29a] focus:border-[#81b29a] bg-white text-[#3d405b]"
                >
                  <option value="">Select a role</option>
                  {jobRoles.map((role) => (
                    <option key={role} value={role}>
                      {role
                        .replace(/-/g, " ")
                        .replace(/\b\w/g, (l) => l.toUpperCase())}
                    </option>
                  ))}
                </select>
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Seniority Level (Optional)
                </label>
                <select
                  value={seniorityLevel}
                  onChange={(e) => setSeniorityLevel(e.target.value)}
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-[#81b29a] focus:border-[#81b29a] bg-white text-[#3d405b]"
                >
                  <option value="">Select level</option>
                  {seniorityLevels.map((level) => (
                    <option key={level} value={level}>
                      {level
                        .replace(/-/g, " ")
                        .replace(/\b\w/g, (l) => l.toUpperCase())}
                    </option>
                  ))}
                </select>
              </div>
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Job Description (Optional if role and level selected)
              </label>
              <textarea
                value={jobDescription}
                onChange={(e) => setJobDescription(e.target.value)}
                placeholder="Paste the job description here..."
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-[#81b29a] focus:border-[#81b29a] min-h-[120px] bg-white text-[#3d405b]"
              />
            </div>

            <button
              onClick={handleAnalyze}
              disabled={!selectedFile || isLoading}
              className={cn(
                "w-full bg-[#81b29a] text-white font-bold py-3 px-4 rounded-lg hover:bg-[#6a9e82] transition-transform transform hover:scale-105 disabled:bg-gray-400 disabled:cursor-not-allowed disabled:scale-100 flex items-center justify-center gap-2 shadow-md",
                isLoading && "opacity-75"
              )}
            >
              {isLoading ? (
                <>
                  <Loader2 className="w-5 h-5 animate-spin" />
                  Analyzing Resume...
                </>
              ) : (
                "Analyze Resume"
              )}
            </button>

            {error && (
              <div className="p-4 bg-red-100 border border-red-400 text-red-700 rounded-lg text-sm">
                {error}
              </div>
            )}
          </div>
        </div>

        {/* Loading/Progress Screen */}
        {isLoading && (
          <div className="fixed inset-0 bg-[#F0EBE3]/95 backdrop-blur-sm z-50 flex items-center justify-center p-4">
            <div className="bg-white rounded-3xl shadow-2xl p-8 sm:p-12 max-w-2xl w-full">
              <div className="text-center">
                {/* Animated Icon */}
                <div className="mb-8 flex justify-center">
                  <div className="relative">
                    <div className="absolute inset-0 bg-[#81b29a]/20 rounded-full animate-ping" />
                    <div className="relative bg-[#81b29a] rounded-full p-6 text-white">
                      {analysisStage ? (
                        <div className="animate-spin-slow">
                          {getStageInfo(analysisStage).icon}
                        </div>
                      ) : (
                        <Loader2 className="w-12 h-12 animate-spin" />
                      )}
                    </div>
                  </div>
                </div>

                {/* Stage Label */}
                <h2 className="text-3xl font-bold text-[#3d405b] mb-4">
                  {analysisStage
                    ? getStageInfo(analysisStage).label
                    : "Analyzing Resume"}
                </h2>
                <p className="text-lg text-gray-600 mb-8">
                  {analysisStage
                    ? getStageInfo(analysisStage).description
                    : "Please wait while we process your resume..."}
                </p>

                {/* Progress Bar */}
                <div className="w-full bg-gray-200 rounded-full h-3 mb-6 overflow-hidden">
                  <div
                    className="bg-gradient-to-r from-[#81b29a] to-[#6a9e82] h-3 rounded-full transition-all duration-500 ease-out"
                    style={{
                      width:
                        analysisStage === "parsing"
                          ? "20%"
                          : analysisStage === "scoring"
                          ? "40%"
                          : analysisStage === "keywords"
                          ? "60%"
                          : analysisStage === "structure"
                          ? "80%"
                          : analysisStage === "insights"
                          ? "95%"
                          : analysisStage === "complete"
                          ? "100%"
                          : "10%",
                    }}
                  />
                </div>

                {/* Stage Indicators */}
                <div className="grid grid-cols-5 gap-2 mt-8">
                  {[
                    "parsing",
                    "scoring",
                    "keywords",
                    "structure",
                    "insights",
                  ].map((stage, idx) => {
                    const isActive = analysisStage === stage;
                    const isCompleted =
                      [
                        "parsing",
                        "scoring",
                        "keywords",
                        "structure",
                        "insights",
                      ].indexOf(analysisStage) > idx;
                    const stageLabels = [
                      "Parse",
                      "Score",
                      "Keywords",
                      "Structure",
                      "Insights",
                    ];

                    return (
                      <div key={stage} className="flex flex-col items-center">
                        <div
                          className={cn(
                            "w-12 h-12 rounded-full flex items-center justify-center transition-all duration-300",
                            isCompleted
                              ? "bg-green-500 text-white"
                              : isActive
                              ? "bg-[#81b29a] text-white scale-110"
                              : "bg-gray-200 text-gray-400"
                          )}
                        >
                          {isCompleted ? (
                            <CheckCircle2 className="w-6 h-6" />
                          ) : isActive ? (
                            <Loader2 className="w-6 h-6 animate-spin" />
                          ) : (
                            <Circle className="w-6 h-6" />
                          )}
                        </div>
                        <span
                          className={cn(
                            "text-xs mt-2 font-medium transition-colors",
                            isActive || isCompleted
                              ? "text-[#3d405b]"
                              : "text-gray-400"
                          )}
                        >
                          {stageLabels[idx]}
                        </span>
                      </div>
                    );
                  })}
                </div>

                {/* Animated Dots */}
                <div className="flex justify-center gap-2 mt-8">
                  {[0, 1, 2].map((i) => (
                    <div
                      key={i}
                      className="w-2 h-2 bg-[#81b29a] rounded-full animate-bounce"
                      style={{
                        animationDelay: `${i * 0.2}s`,
                        animationDuration: "1s",
                      }}
                    />
                  ))}
                </div>
              </div>
            </div>
          </div>
        )}

        {/* Results Section */}
        {analysisData && !isLoading && (
          <div className="space-y-6">
            {/* ATS Score */}
            <div className="bg-white/50 backdrop-blur-sm p-6 rounded-2xl shadow-lg border border-gray-200/50">
              <div className="flex items-center justify-between mb-4">
                <h2 className="text-2xl font-bold text-[#3d405b]">ATS Score</h2>
                <TrendingUp className="w-6 h-6 text-[#81b29a]" />
              </div>
              <div className="text-center">
                <div
                  className={cn(
                    "text-6xl font-bold mb-2",
                    score >= 80
                      ? "text-green-500"
                      : score >= 60
                      ? "text-yellow-500"
                      : "text-red-500"
                  )}
                >
                  {Math.round(score)}
                </div>
                <div className="w-full bg-gray-200 rounded-full h-4 mb-2">
                  <div
                    className={cn(
                      "h-4 rounded-full transition-all",
                      score >= 80
                        ? "bg-green-500"
                        : score >= 60
                        ? "bg-yellow-500"
                        : "bg-red-500"
                    )}
                    style={{ width: `${score}%` }}
                  />
                </div>
                <p className="text-sm text-gray-600">
                  {score >= 80
                    ? "Excellent match!"
                    : score >= 60
                    ? "Good match, but could be improved"
                    : "Needs significant improvement"}
                </p>
              </div>
            </div>

            {/* Results Grid */}
            <div className="grid lg:grid-cols-2 gap-8">
              {/* Keyword Intelligence */}
              {analysisData.keyword_intelligence.length > 0 && (
                <div className="bg-white/50 backdrop-blur-sm p-6 rounded-2xl shadow-lg border border-gray-200/50">
                  <h2 className="text-2xl font-bold text-[#3d405b] mb-4">
                    Keyword Intelligence
                  </h2>
                  <div className="space-y-2">
                    {analysisData.keyword_intelligence
                      .slice(0, 10)
                      .map((keyword, idx) => (
                        <div
                          key={idx}
                          className="flex items-center justify-between p-3 bg-gray-50 rounded-lg"
                        >
                          <span className="font-medium text-[#3d405b]">
                            {keyword.name}
                          </span>
                          <div className="flex items-center gap-2">
                            <div className="w-32 bg-gray-200 rounded-full h-2">
                              <div
                                className="bg-[#81b29a] h-2 rounded-full"
                                style={{ width: `${keyword.match}%` }}
                              />
                            </div>
                            <span className="text-sm font-semibold w-12 text-right text-[#3d405b]">
                              {keyword.match}%
                            </span>
                          </div>
                        </div>
                      ))}
                  </div>
                  <div className="mt-4 p-3 bg-blue-50 rounded-lg border border-blue-200">
                    <p className="text-sm text-gray-700">
                      <span className="font-semibold">Pro Tip:</span> Add more
                      specific technical skills and industry keywords to boost
                      your match score.
                    </p>
                  </div>
                </div>
              )}

              {/* Missing Keywords */}
              {analysisData.missing_keywords.length > 0 && (
                <div className="bg-white/50 backdrop-blur-sm p-6 rounded-2xl shadow-lg border border-gray-200/50">
                  <h2 className="text-2xl font-bold text-[#3d405b] mb-4">
                    Missing Keywords
                  </h2>
                  <div className="flex flex-wrap gap-2 mb-4">
                    {analysisData.missing_keywords.map((keyword, idx) => (
                      <span
                        key={idx}
                        className="px-3 py-1 bg-red-100 text-red-800 rounded-full text-sm font-medium"
                      >
                        {keyword}
                      </span>
                    ))}
                  </div>
                  <div className="p-3 bg-red-50 rounded-lg border border-red-200">
                    <p className="text-sm text-gray-700">
                      <span className="font-semibold text-red-600">
                        ⚠️ Action Needed:
                      </span>{" "}
                      These keywords appear in the job description but are
                      missing from your resume.
                    </p>
                  </div>
                </div>
              )}
            </div>

            {/* Resume Structure */}
            <div className="bg-white/50 backdrop-blur-sm p-6 rounded-2xl shadow-lg border border-gray-200/50">
              <h2 className="text-2xl font-bold text-[#3d405b] mb-4">
                Resume Structure
              </h2>
              <div className="space-y-3">
                {analysisData.resume_structure.sections.map((section, idx) => (
                  <div
                    key={idx}
                    className="flex items-center justify-between p-3 bg-gray-50 rounded-lg"
                  >
                    <div className="flex items-center gap-3">
                      {getStatusIcon(section.status)}
                      <div>
                        <span className="font-medium text-[#3d405b]">
                          {section.name}
                        </span>
                        {section.details && (
                          <p className="text-sm text-gray-600">
                            {section.details}
                          </p>
                        )}
                      </div>
                    </div>
                    <span
                      className={cn(
                        "text-sm font-semibold px-2 py-1 rounded",
                        section.status === "complete"
                          ? "bg-green-100 text-green-800"
                          : section.status === "warning"
                          ? "bg-yellow-100 text-yellow-800"
                          : "bg-red-100 text-red-800"
                      )}
                    >
                      {section.status === "complete"
                        ? "Complete"
                        : section.status === "warning"
                        ? "Improve"
                        : "Missing"}
                    </span>
                  </div>
                ))}
                <div className="mt-4 pt-4 border-t border-gray-200">
                  <div className="flex items-center justify-between">
                    <span className="font-semibold text-[#3d405b]">
                      Overall Completeness
                    </span>
                    <span className="text-lg font-bold text-[#81b29a]">
                      {Math.round(
                        analysisData.resume_structure.overall_completeness
                      )}
                      %
                    </span>
                  </div>
                </div>
              </div>
            </div>

            {/* AI Insights */}
            <div className="bg-white/50 backdrop-blur-sm p-6 rounded-2xl shadow-lg border border-gray-200/50">
              <div className="flex items-center gap-3 mb-4">
                <Sparkles className="w-6 h-6 text-[#81b29a]" />
                <h2 className="text-2xl font-bold text-[#3d405b]">
                  AI Insights
                </h2>
              </div>

              <div className="space-y-4">
                {analysisData.ai_insights.strengths.length > 0 && (
                  <div className="mb-6">
                    <h3 className="text-lg font-semibold text-green-700 mb-2 flex items-center gap-2">
                      ✨ Strengths
                    </h3>
                    <div className="space-y-2">
                      {analysisData.ai_insights.strengths.map((item, idx) => (
                        <div key={idx} className="p-3 bg-green-50 rounded-lg">
                          <p className="font-medium text-green-900">
                            {item.title}
                          </p>
                          <p className="text-sm text-green-700 mt-1">
                            {item.description}
                          </p>
                        </div>
                      ))}
                    </div>
                  </div>
                )}

                {analysisData.ai_insights.opportunities.length > 0 && (
                  <div className="mb-6">
                    <h3 className="text-lg font-semibold text-yellow-700 mb-2 flex items-center gap-2">
                      💡 Opportunities
                    </h3>
                    <div className="space-y-2">
                      {analysisData.ai_insights.opportunities.map(
                        (item, idx) => (
                          <div
                            key={idx}
                            className="p-3 bg-yellow-50 rounded-lg"
                          >
                            <p className="font-medium text-yellow-900">
                              {item.title}
                            </p>
                            <p className="text-sm text-yellow-700 mt-1">
                              {item.description}
                            </p>
                          </div>
                        )
                      )}
                    </div>
                  </div>
                )}

                {analysisData.ai_insights.critical_issues.length > 0 && (
                  <div>
                    <h3 className="text-lg font-semibold text-red-700 mb-2 flex items-center gap-2">
                      ⚠️ Critical Issues
                    </h3>
                    <div className="space-y-2">
                      {analysisData.ai_insights.critical_issues.map(
                        (item, idx) => (
                          <div key={idx} className="p-3 bg-red-50 rounded-lg">
                            <p className="font-medium text-red-900">
                              {item.title}
                            </p>
                            <p className="text-sm text-red-700 mt-1">
                              {item.description}
                            </p>
                          </div>
                        )
                      )}
                    </div>
                  </div>
                )}
              </div>
            </div>

            {/* AI Rewrite Section */}
            <div className="bg-white/50 backdrop-blur-sm p-6 rounded-2xl shadow-lg border border-gray-200/50">
              <div className="flex items-center gap-3 mb-4">
                <Sparkles className="w-6 h-6 text-[#81b29a]" />
                <h2 className="text-2xl font-bold text-[#3d405b]">
                  AI-Powered Rewrite
                </h2>
              </div>

              <div className="mb-6">
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Enter text to rewrite
                </label>
                <textarea
                  value={originalText}
                  onChange={(e) => setOriginalText(e.target.value)}
                  placeholder="Paste your resume text here to get AI-enhanced version..."
                  className="w-full min-h-[120px] px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-[#81b29a] focus:border-[#81b29a] resize-none mb-4 bg-white text-[#3d405b]"
                />
                {analysisData && (
                  <div className="mb-4">
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Job Description (for context)
                    </label>
                    <textarea
                      value={jobDescription}
                      onChange={(e) => setJobDescription(e.target.value)}
                      placeholder="Paste job description or leave empty to use analyzed resume context..."
                      className="w-full min-h-[80px] px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-[#81b29a] focus:border-[#81b29a] resize-none bg-white text-[#3d405b]"
                    />
                  </div>
                )}
              </div>

              <div className="grid md:grid-cols-2 gap-6">
                <div className="bg-gray-50 rounded-2xl p-6 border border-gray-200">
                  <div className="flex items-center justify-between mb-4">
                    <h3 className="font-semibold text-gray-600">Original</h3>
                    <span className="text-xs px-3 py-1 rounded-full bg-gray-200 text-gray-600">
                      Basic
                    </span>
                  </div>
                  <p className="text-sm leading-relaxed text-gray-700 whitespace-pre-wrap">
                    {originalText || "Enter text above to see original here"}
                  </p>
                </div>

                <div className="bg-[#81b29a]/10 rounded-2xl p-6 border border-[#81b29a]/30">
                  <div className="flex items-center justify-between mb-4">
                    <h3 className="font-semibold text-[#81b29a]">
                      AI Enhanced ✨
                    </h3>
                    <span className="text-xs px-3 py-1 rounded-full bg-[#81b29a]/20 text-[#81b29a] font-semibold">
                      Professional
                    </span>
                  </div>
                  <p className="text-sm leading-relaxed text-[#3d405b] whitespace-pre-line">
                    {rewrittenText || "Rewritten text will appear here"}
                  </p>
                </div>
              </div>

              <div className="flex flex-wrap gap-3 mt-6">
                <button
                  onClick={handleRewrite}
                  disabled={rewriteLoading || !originalText.trim()}
                  className={cn(
                    "bg-[#81b29a] text-white font-bold py-2 px-6 rounded-lg hover:bg-[#6a9e82] transition-transform transform hover:scale-105 disabled:bg-gray-400 disabled:cursor-not-allowed disabled:scale-100 flex items-center gap-2 shadow-md",
                    rewriteLoading && "opacity-75"
                  )}
                >
                  {rewriteLoading ? (
                    <>
                      <Loader2 className="w-4 h-4 animate-spin" />
                      Rewriting...
                    </>
                  ) : (
                    <>
                      <Sparkles className="w-4 h-4" />
                      Rewrite Text
                    </>
                  )}
                </button>
                {rewrittenText && (
                  <button
                    onClick={() => {
                      navigator.clipboard.writeText(rewrittenText);
                      setError(null);
                    }}
                    className="bg-white border border-gray-300 text-[#3d405b] font-semibold py-2 px-6 rounded-lg hover:bg-gray-50 transition-colors flex items-center gap-2"
                  >
                    Copy Text
                  </button>
                )}
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
