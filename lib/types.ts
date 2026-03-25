export interface LineExplanation {
  lineNumber: number;
  code: string;
  explanation: string;
}

export interface Complexity {
  notation: string;
  explanation: string;
}

export interface Bottleneck {
  lineNumbers: number[];
  description: string;
}

export interface FasterAlternative {
  approach: string;
  code: string;
  time: string;
  space: string;
}

export interface MLComplexity {
  predicted: string;
  confidence: number;
  features: {
    loopCount: number;
    maxNestingDepth: number;
    hasRecursion: boolean;
    dataStructures: string[];
  };
}

export interface SimilarProblem {
  name: string;
  similarity: number;
  description: string;
  category: string;
}

export interface QuizQuestion {
  question: string;
  options: string[];
  correctIndex: number;
  explanation: string;
}

export interface AnalysisResponse {
  detectedLanguage: { language: string; confidence: number };
  mlComplexity: MLComplexity;
  similarProblems: SimilarProblem[];
  explanation: {
    summary: string;
    lines: LineExplanation[];
  };
  complexity: {
    time: Complexity;
    space: Complexity;
    bottlenecks: Bottleneck[];
    fasterAlternative: FasterAlternative;
  };
  quiz: QuizQuestion[];
}
