"use client";

import { useState, useEffect } from "react";
import { Header } from "@/components/header";
import { CodeEditor } from "@/components/code-editor";
import { LanguageSelector } from "@/components/language-selector";
import { ExampleSelector } from "@/components/example-selector";
import { AnalyzeButton } from "@/components/analyze-button";
import { TabBar } from "@/components/tab-bar";
import { ExplanationPanel } from "@/components/explanation-panel";
import { ComplexityPanel } from "@/components/complexity-panel";
import { QuizPanel } from "@/components/quiz-panel";
import { SimilarProblemsPanel } from "@/components/similar-problems-panel";
import { EXAMPLES } from "@/lib/example-code";
import { useLanguageDetection } from "@/hooks/use-language-detection";
import { useAnalysis } from "@/hooks/use-analysis";
import type { AnalysisResponse } from "@/lib/types";

export default function Home() {
  const [code, setCode] = useState(EXAMPLES[0].code);
  const [language, setLanguage] = useState(EXAMPLES[0].language);
  const [activeTab, setActiveTab] = useState("explanation");
  const [result, setResult] = useState<AnalysisResponse | null>(null);

  // ML Model 1: Browser-side language detection
  const detected = useLanguageDetection(code);
  const analysis = useAnalysis();

  // Auto-update language when ML detects it
  useEffect(() => {
    if (detected && detected.confidence > 0.5) {
      setLanguage(detected.language);
    }
  }, [detected]);

  const handleExampleSelect = (exampleCode: string, exampleLang: string) => {
    setCode(exampleCode);
    setLanguage(exampleLang);
    setResult(null);
    analysis.reset();
  };

  const handleAnalyze = () => {
    if (!code.trim()) return;
    setResult(null);
    analysis.mutate(
      { code, language },
      {
        onSuccess: (data) => {
          setResult(data);
          setActiveTab("explanation");
        },
      }
    );
  };

  const isLoading = analysis.isPending;

  return (
    <div className="min-h-screen flex flex-col">
      <Header />

      <main className="flex-1 max-w-7xl mx-auto w-full px-4 sm:px-6 lg:px-8 py-8">
        {/* Code Input Section */}
        <section className="space-y-4">
          <div className="flex items-center justify-between gap-4 flex-wrap">
            <ExampleSelector
              onSelect={handleExampleSelect}
              activeLanguage={language}
            />
            <LanguageSelector
              value={language}
              onChange={setLanguage}
              detectedLanguage={detected?.language}
            />
          </div>

          <CodeEditor value={code} onChange={setCode} language={language} />

          <div className="flex items-center justify-between">
            {detected && (
              <span className="text-xs text-muted-foreground">
                Language detected:{" "}
                <span className="text-accent font-medium">
                  {detected.language}
                </span>{" "}
                ({Math.round(detected.confidence * 100)}% confidence)
              </span>
            )}
            <div className="ml-auto flex items-center gap-3">
              {analysis.isError && (
                <span className="text-xs text-danger">
                  {analysis.error.message}
                </span>
              )}
              <AnalyzeButton
                onClick={handleAnalyze}
                isLoading={isLoading}
                disabled={!code.trim()}
              />
            </div>
          </div>
        </section>

        {/* Results Section */}
        {(result || isLoading) && (
          <section className="mt-8">
            <TabBar
              activeTab={activeTab}
              onTabChange={setActiveTab}
              isLoading={isLoading}
            />

            {!isLoading && result && (
              <div className="mt-6">
                {activeTab === "explanation" && (
                  <ExplanationPanel
                    lines={result.explanation.lines}
                    summary={result.explanation.summary}
                  />
                )}
                {activeTab === "complexity" && (
                  <ComplexityPanel
                    mlComplexity={result.mlComplexity}
                    llmComplexity={result.complexity}
                  />
                )}
                {activeTab === "quiz" && (
                  <QuizPanel questions={result.quiz} />
                )}
                {activeTab === "similar" && (
                  <SimilarProblemsPanel problems={result.similarProblems} />
                )}
              </div>
            )}
          </section>
        )}
      </main>

      {/* Footer */}
      <footer className="border-t border-border py-4 text-center text-sm text-muted-foreground">
        <p>
          Powered by{" "}
          <span className="text-primary font-medium">TensorFlow.js</span> +{" "}
          <span className="text-primary font-medium">scikit-learn</span> +{" "}
          <span className="text-primary font-medium">CodeBERT</span> +{" "}
          <span className="text-primary font-medium">Amazon Nova</span>
        </p>
      </footer>
    </div>
  );
}
