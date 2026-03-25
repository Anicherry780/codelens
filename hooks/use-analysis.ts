"use client";

import { useMutation } from "@tanstack/react-query";
import { analyzeCode } from "@/lib/api";
import type { AnalysisResponse } from "@/lib/types";

export function useAnalysis() {
  return useMutation<AnalysisResponse, Error, { code: string; language: string }>({
    mutationFn: ({ code, language }) => analyzeCode(code, language),
  });
}
