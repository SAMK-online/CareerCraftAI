import { useState } from "react";
import { NewLandingPage } from "./components/NewLandingPage";
import { VisualizationViewer } from "./components/VisualizationViewer";
import PortfolioArchitect from "./components/PortfolioArchitect";
import { VisualizerLanding } from "./components/VisualizerLanding";
import ResumeATSAnalyzer from "./components/ResumeATSAnalyzer";
import CoverLetterGenerator from "./components/CoverLetterGenerator";
import ColdEmailGenerator from "./components/ColdEmailGenerator";
import LinkedInReachOutGenerator from "./components/LinkedInReachOutGenerator";
import { generateVisualization } from "./services/api";
import type { VisualizationData } from "./types/visualization";

type AppState =
  | "landing"
  | "visualizer"
  | "viewing"
  | "portfolio-architect"
  | "resume-ats-analyzer"
  | "cover-letter-generator"
  | "cold-email-generator"
  | "linkedin-reachout-generator";
const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

function App() {
  const [state, setState] = useState<AppState>("landing");
  const [visualizationData, setVisualizationData] =
    useState<VisualizationData | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleGenerateVisualization = async (topic: string) => {
    setIsLoading(true);
    setError(null);

    try {
      const data = await generateVisualization(topic);

      const demoUrl = data.metadata?.demo_url;
      const shouldRedirectToDemo =
        data.metadata?.demo_redirect &&
        typeof demoUrl === "string" &&
        demoUrl.length > 0;

      if (shouldRedirectToDemo) {
        const targetUrl = demoUrl.startsWith("http")
          ? demoUrl
          : `${API_BASE_URL}${demoUrl}`;
        window.location.href = targetUrl;
        return;
      }

      setVisualizationData(data);
      setState("viewing");
    } catch (err) {
      const errorMessage =
        err instanceof Error ? err.message : "Failed to generate visualization";
      setError(errorMessage);
      console.error("Visualization generation error:", err);
    } finally {
      setIsLoading(false);
    }
  };

  const handleBackToHome = () => {
    setState("landing");
    setVisualizationData(null);
    setError(null);
  };

  const handleOpenPortfolioArchitect = () => {
    setState("portfolio-architect");
  };

  const handleOpenVisualizer = () => {
    setError(null);
    setState("visualizer");
  };

  const handleOpenResumeATSAnalyzer = () => {
    setState("resume-ats-analyzer");
  };

  const handleOpenCoverLetterGenerator = () => {
    setState("cover-letter-generator");
  };

  const handleOpenColdEmailGenerator = () => {
    setState("cold-email-generator");
  };

  const handleOpenLinkedInReachOut = () => {
    setState("linkedin-reachout-generator");
  };

  return (
    <div className="App">
      {state === "landing" && (
        <NewLandingPage
          onOpenVisualizer={handleOpenVisualizer}
          onOpenPortfolioArchitect={handleOpenPortfolioArchitect}
          onOpenResumeATSAnalyzer={handleOpenResumeATSAnalyzer}
          onOpenCoverLetterGenerator={handleOpenCoverLetterGenerator}
          onOpenColdEmailGenerator={handleOpenColdEmailGenerator}
          onOpenLinkedInReachOut={handleOpenLinkedInReachOut}
          isLoading={isLoading}
          error={error}
        />
      )}

      {state === "visualizer" && (
        <VisualizerLanding
          onGenerateVisualization={handleGenerateVisualization}
          onBack={handleBackToHome}
          isLoading={isLoading}
          error={error}
        />
      )}

      {state === "portfolio-architect" && (
        <PortfolioArchitect onBack={handleBackToHome} />
      )}

      {state === "resume-ats-analyzer" && (
        <ResumeATSAnalyzer onBack={handleBackToHome} />
      )}

      {state === "cover-letter-generator" && (
        <CoverLetterGenerator onBack={handleBackToHome} />
      )}

      {state === "cold-email-generator" && (
        <ColdEmailGenerator onBack={handleBackToHome} />
      )}

      {state === "linkedin-reachout-generator" && (
        <LinkedInReachOutGenerator onBack={handleBackToHome} />
      )}

      {state === "viewing" && visualizationData && (
        <VisualizationViewer
          data={visualizationData}
          onBack={handleBackToHome}
        />
      )}
    </div>
  );
}

export default App;
