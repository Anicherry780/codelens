"use client";

import { cn } from "@/lib/utils";
import type { MLComplexity } from "@/lib/types";
import { CheckCircle2, AlertTriangle, Cpu, BrainCircuit } from "lucide-react";

interface ComplexityPanelProps {
  mlComplexity: MLComplexity;
  llmComplexity: {
    time: { notation: string; explanation: string };
    space: { notation: string; explanation: string };
    bottlenecks: Array<{ lineNumbers: number[]; description: string }>;
    fasterAlternative: {
      approach: string;
      code: string;
      time: string;
      space: string;
    };
  };
}

export function ComplexityPanel({
  mlComplexity,
  llmComplexity,
}: ComplexityPanelProps) {
  const modelsAgree =
    mlComplexity.predicted === llmComplexity.time.notation;

  return (
    <div className="space-y-6">
      {/* Confidence Badge */}
      <div
        className={cn(
          "inline-flex items-center gap-2 px-4 py-2 rounded-full text-sm font-medium",
          modelsAgree
            ? "bg-success/10 text-success border border-success/20"
            : "bg-warning/10 text-warning border border-warning/20"
        )}
      >
        {modelsAgree ? (
          <>
            <CheckCircle2 className="w-4 h-4" />
            Models agree — high confidence
          </>
        ) : (
          <>
            <AlertTriangle className="w-4 h-4" />
            Models have different perspectives
          </>
        )}
      </div>

      {/* Two cards side by side */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {/* ML Prediction Card */}
        <div className="rounded-xl border border-border bg-card p-5 space-y-4">
          <div className="flex items-center gap-2 text-sm font-medium text-muted-foreground">
            <Cpu className="w-4 h-4" />
            ML Prediction (scikit-learn)
          </div>

          <div className="text-center py-4">
            <span className="text-4xl font-bold text-primary font-mono">
              {mlComplexity.predicted}
            </span>
            <p className="text-sm text-muted-foreground mt-1">
              {Math.round(mlComplexity.confidence * 100)}% confidence
            </p>
          </div>

          {/* Feature breakdown */}
          <div className="space-y-2">
            <p className="text-xs font-medium text-muted-foreground uppercase tracking-wider">
              Extracted Features
            </p>
            <div className="grid grid-cols-2 gap-2 text-sm">
              <div className="flex justify-between bg-muted/30 rounded px-3 py-1.5">
                <span className="text-muted-foreground">Loops</span>
                <span className="font-mono">{mlComplexity.features.loopCount}</span>
              </div>
              <div className="flex justify-between bg-muted/30 rounded px-3 py-1.5">
                <span className="text-muted-foreground">Max Depth</span>
                <span className="font-mono">{mlComplexity.features.maxNestingDepth}</span>
              </div>
              <div className="flex justify-between bg-muted/30 rounded px-3 py-1.5">
                <span className="text-muted-foreground">Recursion</span>
                <span className="font-mono">
                  {mlComplexity.features.hasRecursion ? "Yes" : "No"}
                </span>
              </div>
              <div className="flex justify-between bg-muted/30 rounded px-3 py-1.5">
                <span className="text-muted-foreground">Data Structures</span>
                <span className="font-mono">
                  {mlComplexity.features.dataStructures.length}
                </span>
              </div>
            </div>
          </div>
        </div>

        {/* LLM Analysis Card */}
        <div className="rounded-xl border border-border bg-card p-5 space-y-4">
          <div className="flex items-center gap-2 text-sm font-medium text-muted-foreground">
            <BrainCircuit className="w-4 h-4" />
            LLM Analysis (Amazon Nova)
          </div>

          <div className="space-y-3">
            <div>
              <p className="text-xs text-muted-foreground mb-1">Time Complexity</p>
              <span className="text-2xl font-bold text-primary font-mono">
                {llmComplexity.time.notation}
              </span>
              <p className="text-sm text-muted-foreground mt-1">
                {llmComplexity.time.explanation}
              </p>
            </div>

            <div>
              <p className="text-xs text-muted-foreground mb-1">Space Complexity</p>
              <span className="text-2xl font-bold text-accent font-mono">
                {llmComplexity.space.notation}
              </span>
              <p className="text-sm text-muted-foreground mt-1">
                {llmComplexity.space.explanation}
              </p>
            </div>
          </div>
        </div>
      </div>

      {/* Bottlenecks */}
      {llmComplexity.bottlenecks.length > 0 && (
        <div className="rounded-xl border border-border bg-card p-5 space-y-3">
          <h3 className="text-sm font-medium">Bottlenecks</h3>
          <div className="space-y-2">
            {llmComplexity.bottlenecks.map((b, i) => (
              <div
                key={i}
                className="flex items-start gap-3 text-sm bg-danger/5 border border-danger/10 rounded-lg p-3"
              >
                <span className="text-xs font-mono text-danger shrink-0">
                  L{b.lineNumbers.join(", L")}
                </span>
                <span className="text-muted-foreground">{b.description}</span>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Faster Alternative */}
      {llmComplexity.fasterAlternative.approach &&
        llmComplexity.fasterAlternative.approach !== "N/A" && (
          <div className="rounded-xl border border-success/20 bg-success/5 p-5 space-y-3">
            <h3 className="text-sm font-medium text-success">
              Faster Alternative: {llmComplexity.fasterAlternative.approach}
            </h3>
            <div className="flex gap-4 text-sm">
              <span className="text-muted-foreground">
                Time:{" "}
                <span className="font-mono text-foreground">
                  {llmComplexity.fasterAlternative.time}
                </span>
              </span>
              <span className="text-muted-foreground">
                Space:{" "}
                <span className="font-mono text-foreground">
                  {llmComplexity.fasterAlternative.space}
                </span>
              </span>
            </div>
            {llmComplexity.fasterAlternative.code && (
              <pre className="bg-[#282c34] rounded-lg p-4 text-sm font-mono text-foreground overflow-auto">
                {llmComplexity.fasterAlternative.code}
              </pre>
            )}
          </div>
        )}
    </div>
  );
}
