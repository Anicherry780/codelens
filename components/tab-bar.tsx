"use client";

import { BookOpen, Gauge, BrainCircuit, GitCompare } from "lucide-react";
import { cn } from "@/lib/utils";

const TABS = [
  { id: "explanation", label: "Explanation", icon: BookOpen },
  { id: "complexity", label: "Complexity", icon: Gauge },
  { id: "quiz", label: "Quiz", icon: BrainCircuit },
  { id: "similar", label: "Similar Problems", icon: GitCompare },
] as const;

interface TabBarProps {
  activeTab: string;
  onTabChange: (tab: string) => void;
  isLoading: boolean;
}

export function TabBar({ activeTab, onTabChange, isLoading }: TabBarProps) {
  return (
    <div className="space-y-6">
      <div className="flex gap-1 p-1 rounded-xl bg-card border border-border">
        {TABS.map((tab) => {
          const Icon = tab.icon;
          const isActive = activeTab === tab.id;
          return (
            <button
              key={tab.id}
              onClick={() => onTabChange(tab.id)}
              className={cn(
                "flex-1 flex items-center justify-center gap-2 py-2.5 px-4 rounded-lg text-sm font-medium transition-all",
                isActive
                  ? "bg-primary/10 text-primary shadow-sm"
                  : "text-muted-foreground hover:text-foreground hover:bg-muted/50"
              )}
            >
              <Icon className="w-4 h-4" />
              <span className="hidden sm:inline">{tab.label}</span>
            </button>
          );
        })}
      </div>

      {isLoading && (
        <div className="rounded-xl border border-border bg-card p-6 min-h-[300px]">
          <div className="space-y-4">
            {[85, 60, 75, 45, 90, 55].map((width, i) => (
              <div key={i} className="space-y-2">
                <div
                  className="h-4 rounded animate-shimmer"
                  style={{ width: `${width}%` }}
                />
                <div
                  className="h-3 rounded animate-shimmer"
                  style={{ width: `${width - 20}%` }}
                />
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
