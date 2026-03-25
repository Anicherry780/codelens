"use client";

import { cn } from "@/lib/utils";
import type { SimilarProblem } from "@/lib/types";
import { GitCompare } from "lucide-react";

interface SimilarProblemsPanelProps {
  problems: SimilarProblem[];
}

export function SimilarProblemsPanel({ problems }: SimilarProblemsPanelProps) {
  return (
    <div className="space-y-4">
      <div className="flex items-center gap-2 text-sm text-muted-foreground">
        <GitCompare className="w-4 h-4" />
        <span>Similar problems found using CodeBERT embeddings</span>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        {problems.map((problem, idx) => (
          <div
            key={idx}
            className="rounded-xl border border-border bg-card p-5 space-y-3 hover:border-primary/30 transition-colors"
          >
            <div className="flex items-center justify-between">
              <h3 className="text-sm font-semibold">{problem.name}</h3>
              <SimilarityBadge similarity={problem.similarity} />
            </div>

            <span className="inline-block text-xs px-2 py-0.5 rounded-full bg-primary/10 text-primary font-medium">
              {problem.category}
            </span>

            <p className="text-sm text-muted-foreground">
              {problem.description}
            </p>
          </div>
        ))}
      </div>

      {problems.length === 0 && (
        <div className="text-center py-8 text-muted-foreground text-sm">
          No similar problems found.
        </div>
      )}
    </div>
  );
}

function SimilarityBadge({ similarity }: { similarity: number }) {
  const percent = Math.round(similarity * 100);
  return (
    <span
      className={cn(
        "text-xs font-mono px-2 py-0.5 rounded-full",
        percent >= 70
          ? "bg-success/10 text-success"
          : percent >= 40
          ? "bg-warning/10 text-warning"
          : "bg-muted text-muted-foreground"
      )}
    >
      {percent}% match
    </span>
  );
}
