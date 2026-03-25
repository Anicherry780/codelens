"use client";

import { EXAMPLES } from "@/lib/example-code";
import { cn } from "@/lib/utils";

interface ExampleSelectorProps {
  onSelect: (code: string, language: string) => void;
  activeLanguage: string;
}

export function ExampleSelector({
  onSelect,
  activeLanguage,
}: ExampleSelectorProps) {
  return (
    <div className="flex items-center gap-2 flex-wrap">
      <span className="text-xs text-muted-foreground font-medium uppercase tracking-wider">
        Examples:
      </span>
      {EXAMPLES.map((example) => (
        <button
          key={example.label}
          onClick={() => onSelect(example.code, example.language)}
          className={cn(
            "px-3 py-1.5 rounded-full text-xs font-medium transition-all",
            "border hover:border-primary/50 hover:text-primary",
            activeLanguage === example.language
              ? "bg-primary/10 border-primary/30 text-primary"
              : "bg-card border-border text-muted-foreground"
          )}
        >
          {example.label}
        </button>
      ))}
    </div>
  );
}
