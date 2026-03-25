"use client";

import { SUPPORTED_LANGUAGES, LANGUAGE_LABELS } from "@/lib/example-code";

interface LanguageSelectorProps {
  value: string;
  onChange: (value: string) => void;
  detectedLanguage?: string;
}

export function LanguageSelector({
  value,
  onChange,
  detectedLanguage,
}: LanguageSelectorProps) {
  return (
    <div className="flex items-center gap-2">
      {detectedLanguage && (
        <span className="text-xs px-2 py-0.5 rounded-full bg-accent/10 text-accent font-medium">
          ML Detected
        </span>
      )}
      <select
        value={value}
        onChange={(e) => onChange(e.target.value)}
        className="h-9 px-3 rounded-lg bg-card border border-border text-sm text-foreground
          focus:outline-none focus:ring-2 focus:ring-primary/50 cursor-pointer"
      >
        {SUPPORTED_LANGUAGES.map((lang) => (
          <option key={lang} value={lang}>
            {LANGUAGE_LABELS[lang]}
          </option>
        ))}
      </select>
    </div>
  );
}
