import React, { useState, useRef, useEffect } from "react";
import {
  ArrowLeft,
  Upload,
  FileText,
  Loader2,
  Copy,
  Download,
  Linkedin,
} from "lucide-react";
import {
  generateLinkedInReachOut,
  getJobRoles,
  getSeniorityLevels,
} from "../services/api";
import { cn } from "../lib/utils";

interface LinkedInReachOutGeneratorProps {
  onBack?: () => void;
}

export default function LinkedInReachOutGenerator({
  onBack,
}: LinkedInReachOutGeneratorProps) {
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [jobRole, setJobRole] = useState<string>("");
  const [seniorityLevel, setSeniorityLevel] = useState<string>("");
  const [jobDescription, setJobDescription] = useState<string>("");
  const [recipientName, setRecipientName] = useState<string>("");
  const [recipientTitle, setRecipientTitle] = useState<string>("");
  const [messageType, setMessageType] = useState<string>("connection_request");
  const [tone, setTone] = useState<string>("professional");
  const [creativity, setCreativity] = useState<number>(0.5);
  const [length, setLength] = useState<string>("short");
  const [message, setMessage] = useState<string>("");
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [jobRoles, setJobRoles] = useState<string[]>([]);
  const [seniorityLevels, setSeniorityLevels] = useState<string[]>([]);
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

  const handleGenerate = async () => {
    if (!selectedFile) {
      setError("Please select a resume file");
      return;
    }

    setIsLoading(true);
    setError(null);
    setMessage("");

    try {
      const result = await generateLinkedInReachOut({
        file: selectedFile,
        jobRole: jobRole || undefined,
        seniorityLevel: seniorityLevel || undefined,
        jobDescription: jobDescription || undefined,
        recipientName: recipientName || undefined,
        recipientTitle: recipientTitle || undefined,
        messageType,
        tone,
        creativity,
        length,
      });
      setMessage(result.message);
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Failed to generate LinkedIn message"
      );
    } finally {
      setIsLoading(false);
    }
  };

  const handleCopy = () => {
    if (message) {
      navigator.clipboard.writeText(message);
      setError(null);
    }
  };

  const handleDownload = () => {
    if (message) {
      const blob = new Blob([message], { type: "text/plain" });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = "linkedin-message.txt";
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      URL.revokeObjectURL(url);
    }
  };

  return (
    <div className="min-h-screen bg-[#F0EBE3] text-[#3d405b] p-4 sm:p-6 lg:p-8">
      <div className="max-w-7xl mx-auto">
        {onBack && (
          <button
            onClick={onBack}
            className="flex items-center gap-2 text-[#3d405b] hover:text-[#81b29a] transition-colors mb-6 group"
          >
            <ArrowLeft className="w-5 h-5 group-hover:-translate-x-1 transition-transform" />
            <span className="font-medium">Back to Home</span>
          </button>
        )}

        <header className="text-center mb-8">
          <h1 className="text-4xl md:text-5xl font-bold text-[#81b29a] tracking-tight">
            LinkedIn Reach Out Generator
          </h1>
          <p className="mt-2 text-lg text-[#3d405b]/80">
            Create personalized LinkedIn messages for networking and outreach
          </p>
        </header>

        <div className="grid lg:grid-cols-2 gap-8">
          <div className="space-y-6">
            <div className="bg-white/50 backdrop-blur-sm p-6 rounded-2xl shadow-lg border border-gray-200/50">
              <h2 className="text-xl font-bold text-[#3d405b] mb-4">
                Upload Your Resume
              </h2>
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

            <div className="bg-white/50 backdrop-blur-sm p-6 rounded-2xl shadow-lg border border-gray-200/50">
              <h2 className="text-xl font-bold text-[#3d405b] mb-4">
                Recipient Information
              </h2>
              <div className="space-y-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Recipient Name (Optional)
                  </label>
                  <input
                    type="text"
                    value={recipientName}
                    onChange={(e) => setRecipientName(e.target.value)}
                    placeholder="John Doe"
                    className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-[#81b29a] focus:border-[#81b29a] bg-white text-[#3d405b]"
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Recipient Title (Optional)
                  </label>
                  <input
                    type="text"
                    value={recipientTitle}
                    onChange={(e) => setRecipientTitle(e.target.value)}
                    placeholder="Senior Engineer"
                    className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-[#81b29a] focus:border-[#81b29a] bg-white text-[#3d405b]"
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Message Type
                  </label>
                  <select
                    value={messageType}
                    onChange={(e) => setMessageType(e.target.value)}
                    className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-[#81b29a] focus:border-[#81b29a] bg-white text-[#3d405b]"
                  >
                    <option value="connection_request">
                      Connection Request
                    </option>
                    <option value="follow_up">Follow Up</option>
                    <option value="thank_you">Thank You</option>
                    <option value="informational_interview">
                      Informational Interview
                    </option>
                  </select>
                </div>
              </div>
            </div>

            <div className="bg-white/50 backdrop-blur-sm p-6 rounded-2xl shadow-lg border border-gray-200/50">
              <h2 className="text-xl font-bold text-[#3d405b] mb-4">
                Job Information (Optional)
              </h2>
              <div className="space-y-4">
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Job Role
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
                      Seniority Level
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
                    Job Description
                  </label>
                  <textarea
                    value={jobDescription}
                    onChange={(e) => setJobDescription(e.target.value)}
                    placeholder="Paste job description or context..."
                    className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-[#81b29a] focus:border-[#81b29a] min-h-[100px] bg-white text-[#3d405b]"
                  />
                </div>
              </div>
            </div>

            <div className="bg-white/50 backdrop-blur-sm p-6 rounded-2xl shadow-lg border border-gray-200/50">
              <h2 className="text-xl font-bold text-[#3d405b] mb-4">
                Customization
              </h2>
              <div className="space-y-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Tone: {tone}
                  </label>
                  <select
                    value={tone}
                    onChange={(e) => setTone(e.target.value)}
                    className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-[#81b29a] focus:border-[#81b29a] bg-white text-[#3d405b]"
                  >
                    <option value="professional">Professional</option>
                    <option value="friendly">Friendly</option>
                    <option value="casual">Casual</option>
                  </select>
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Creativity: {Math.round(creativity * 100)}%
                  </label>
                  <input
                    type="range"
                    min="0"
                    max="1"
                    step="0.1"
                    value={creativity}
                    onChange={(e) => setCreativity(parseFloat(e.target.value))}
                    className="w-full"
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Length
                  </label>
                  <select
                    value={length}
                    onChange={(e) => setLength(e.target.value)}
                    className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-[#81b29a] focus:border-[#81b29a] bg-white text-[#3d405b]"
                  >
                    <option value="short">Short (50-100 words)</option>
                    <option value="medium">Medium (100-150 words)</option>
                  </select>
                </div>
              </div>
            </div>

            <button
              onClick={handleGenerate}
              disabled={!selectedFile || isLoading}
              className={cn(
                "w-full bg-[#81b29a] text-white font-bold py-3 px-4 rounded-lg hover:bg-[#6a9e82] transition-transform transform hover:scale-105 disabled:bg-gray-400 disabled:cursor-not-allowed disabled:scale-100 flex items-center justify-center gap-2 shadow-md",
                isLoading && "opacity-75"
              )}
            >
              {isLoading ? (
                <>
                  <Loader2 className="w-5 h-5 animate-spin" />
                  Generating Message...
                </>
              ) : (
                <>
                  <Linkedin className="w-5 h-5" />
                  Generate LinkedIn Message
                </>
              )}
            </button>

            {error && (
              <div className="p-4 bg-red-100 border border-red-400 text-red-700 rounded-lg text-sm">
                {error}
              </div>
            )}
          </div>

          <div className="bg-white/50 backdrop-blur-sm p-6 rounded-2xl shadow-lg border border-gray-200/50">
            <div className="flex items-center justify-between mb-4">
              <h2 className="text-xl font-bold text-[#3d405b]">
                Generated Message
              </h2>
              {message && (
                <div className="flex gap-2">
                  <button
                    onClick={handleCopy}
                    className="p-2 bg-gray-100 hover:bg-gray-200 rounded-lg transition-colors"
                    title="Copy to clipboard"
                  >
                    <Copy className="w-5 h-5 text-[#3d405b]" />
                  </button>
                  <button
                    onClick={handleDownload}
                    className="p-2 bg-gray-100 hover:bg-gray-200 rounded-lg transition-colors"
                    title="Download as text file"
                  >
                    <Download className="w-5 h-5 text-[#3d405b]" />
                  </button>
                </div>
              )}
            </div>
            <div className="min-h-[500px]">
              {message ? (
                <div className="prose max-w-none">
                  <pre className="whitespace-pre-wrap text-sm text-[#3d405b] font-sans leading-relaxed">
                    {message}
                  </pre>
                </div>
              ) : (
                <div className="flex items-center justify-center h-full text-gray-400">
                  <p>Your generated LinkedIn message will appear here</p>
                </div>
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
