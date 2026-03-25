"use client";

import { useState, useEffect, useCallback } from "react";
import { detectLanguage } from "@/lib/language-detector";

interface DetectionResult {
  language: string;
  confidence: number;
}

export function useLanguageDetection(code: string) {
  const [detected, setDetected] = useState<DetectionResult | null>(null);

  const detect = useCallback((text: string) => {
    if (!text.trim()) {
      setDetected(null);
      return;
    }
    // Run detection (runs synchronously — instant, no API call)
    const result = detectLanguage(text);
    if (result.confidence > 0.3) {
      setDetected(result);
    } else {
      setDetected(null);
    }
  }, []);

  // Debounce detection on code changes
  useEffect(() => {
    const timer = setTimeout(() => detect(code), 300);
    return () => clearTimeout(timer);
  }, [code, detect]);

  return detected;
}
