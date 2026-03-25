"use client";

import { useState, useRef, useCallback } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { ChevronDown } from "lucide-react";
import { cn } from "@/lib/utils";
import type { LineExplanation } from "@/lib/types";

interface ExplanationPanelProps {
  lines: LineExplanation[];
  summary: string;
}

export function ExplanationPanel({ lines, summary }: ExplanationPanelProps) {
  const [openLines, setOpenLines] = useState<Set<number>>(() => {
    // First 5 lines open by default
    return new Set(lines.slice(0, 5).map((l) => l.lineNumber));
  });
  const [highlightedLine, setHighlightedLine] = useState<number | null>(null);
  const rightPanelRef = useRef<HTMLDivElement>(null);
  const lineRefs = useRef<Map<number, HTMLDivElement>>(new Map());

  const toggleLine = useCallback((lineNumber: number) => {
    setOpenLines((prev) => {
      const next = new Set(prev);
      if (next.has(lineNumber)) {
        next.delete(lineNumber);
      } else {
        next.add(lineNumber);
      }
      return next;
    });
  }, []);

  const scrollToLine = useCallback(
    (lineNumber: number) => {
      setHighlightedLine(lineNumber);
      // Open the line if closed
      setOpenLines((prev) => {
        const next = new Set(prev);
        next.add(lineNumber);
        return next;
      });
      // Scroll to it
      const el = lineRefs.current.get(lineNumber);
      if (el) {
        el.scrollIntoView({ behavior: "smooth", block: "center" });
      }
    },
    []
  );

  return (
    <div className="space-y-4">
      {/* Summary */}
      <div className="rounded-lg bg-primary/5 border border-primary/20 p-4">
        <p className="text-sm text-foreground">{summary}</p>
      </div>

      {/* Two-column layout */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        {/* Left: Code with line numbers */}
        <div className="rounded-xl border border-border bg-[#282c34] overflow-auto max-h-[500px]">
          <div className="p-4 font-mono text-sm">
            {lines.map((line) => (
              <div
                key={line.lineNumber}
                className={cn(
                  "flex gap-4 px-2 py-0.5 cursor-pointer rounded transition-colors",
                  highlightedLine === line.lineNumber
                    ? "bg-primary/20"
                    : "hover:bg-white/5"
                )}
                onClick={() => scrollToLine(line.lineNumber)}
              >
                <span className="text-muted-foreground select-none w-8 text-right shrink-0">
                  {line.lineNumber}
                </span>
                <span className="text-foreground whitespace-pre">
                  {line.code}
                </span>
              </div>
            ))}
          </div>
        </div>

        {/* Right: Explanations */}
        <div
          ref={rightPanelRef}
          className="rounded-xl border border-border bg-card overflow-auto max-h-[500px] divide-y divide-border"
        >
          {lines.map((line) => (
            <div
              key={line.lineNumber}
              ref={(el) => {
                if (el) lineRefs.current.set(line.lineNumber, el);
              }}
              className={cn(
                "transition-colors",
                highlightedLine === line.lineNumber && "bg-primary/5"
              )}
            >
              <button
                onClick={() => toggleLine(line.lineNumber)}
                className="w-full flex items-center gap-3 px-4 py-2.5 text-left hover:bg-muted/30 transition-colors"
              >
                <span className="text-xs text-muted-foreground font-mono w-6 shrink-0">
                  L{line.lineNumber}
                </span>
                <span className="text-sm font-mono text-foreground truncate flex-1">
                  {line.code}
                </span>
                <ChevronDown
                  className={cn(
                    "w-4 h-4 text-muted-foreground transition-transform shrink-0",
                    openLines.has(line.lineNumber) && "rotate-180"
                  )}
                />
              </button>
              <AnimatePresence>
                {openLines.has(line.lineNumber) && (
                  <motion.div
                    initial={{ height: 0, opacity: 0 }}
                    animate={{ height: "auto", opacity: 1 }}
                    exit={{ height: 0, opacity: 0 }}
                    transition={{ duration: 0.2 }}
                    className="overflow-hidden"
                  >
                    <p className="px-4 pb-3 text-sm text-muted-foreground pl-13">
                      {line.explanation}
                    </p>
                  </motion.div>
                )}
              </AnimatePresence>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
