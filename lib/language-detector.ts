/**
 * ML Model 1: Browser-side Language Detection
 * Uses keyword frequency analysis and pattern matching to detect programming language.
 * Runs entirely in the browser — zero API cost, instant results.
 */

interface LanguageScore {
  language: string;
  score: number;
}

interface DetectionResult {
  language: string;
  confidence: number;
}

type PatternRule = [RegExp, number]; // [pattern, weight]

const LANGUAGE_PATTERNS: Record<string, PatternRule[]> = {
  python: [
    [/\bdef\s+\w+\s*\(/g, 3],
    [/\bimport\s+\w+/g, 2],
    [/\bfrom\s+\w+\s+import/g, 3],
    [/\bprint\s*\(/g, 2],
    [/:\s*$/gm, 1],
    [/\bself\./g, 3],
    [/\bfor\s+\w+\s+in\s+/g, 3],
    [/\belif\b/g, 3],
    [/\b__\w+__\b/g, 3],
    [/\brange\(/g, 2],
    [/\blen\(/g, 1],
    [/\bTrue\b|\bFalse\b|\bNone\b/g, 2],
  ],
  javascript: [
    [/\bfunction\s+\w+\s*\(/g, 3],
    [/\bconst\s+\w+/g, 2],
    [/\blet\s+\w+/g, 2],
    [/\bvar\s+\w+/g, 2],
    [/=>\s*[{(]/g, 3],
    [/console\.log/g, 3],
    [/\bnew\s+Map\(/g, 2],
    [/===|!==/g, 2],
    [/\.forEach\(|\.map\(|\.filter\(/g, 2],
    [/require\(|module\.exports/g, 3],
    [/document\.|window\./g, 2],
  ],
  java: [
    [/\bpublic\s+(static\s+)?(?:void|int|String|boolean)/g, 4],
    [/\bSystem\.out\.print/g, 4],
    [/\bclass\s+\w+/g, 2],
    [/\bprivate\s+\w+/g, 2],
    [/\bArrayList|HashMap|LinkedList/g, 3],
    [/@Override/g, 3],
    [/\bthrows\s+\w+/g, 3],
    [/\bnew\s+\w+\[\]/g, 2],
  ],
  cpp: [
    [/#include\s*</g, 4],
    [/\bvector</g, 4],
    [/\bstd::/g, 4],
    [/\bcout\s*<</g, 3],
    [/\bcin\s*>>/g, 3],
    [/int\s+main\s*\(/g, 3],
    [/\busing\s+namespace\s+std/g, 4],
    [/\btemplate\s*</g, 3],
  ],
  csharp: [
    [/\busing\s+System/g, 4],
    [/\bnamespace\s+\w+/g, 3],
    [/\bConsole\.Write/g, 4],
    [/\basync\s+Task/g, 3],
    [/\.Select\(|\.Where\(/g, 3],
  ],
  go: [
    [/\bpackage\s+\w+/g, 4],
    [/\bfunc\s+\w+\s*\(/g, 3],
    [/\bfmt\.Print/g, 4],
    [/:=/g, 3],
    [/\bgo\s+\w+/g, 2],
    [/\bchan\s+\w+/g, 3],
    [/\bdefer\s+/g, 3],
  ],
  rust: [
    [/\bfn\s+\w+\s*\(/g, 3],
    [/\blet\s+mut\s+/g, 4],
    [/\bimpl\s+\w+/g, 4],
    [/\bprintln!\(/g, 4],
    [/&str|&mut|&self/g, 3],
    [/\bOption<|Result</g, 3],
  ],
  typescript: [
    [/:\s*(string|number|boolean|void)\b/g, 3],
    [/\binterface\s+\w+\s*\{/g, 4],
    [/\btype\s+\w+\s*=/g, 3],
    [/\bas\s+\w+/g, 2],
    [/\benum\s+\w+/g, 3],
  ],
};

export function detectLanguage(code: string): DetectionResult {
  const scores: LanguageScore[] = [];

  for (const [language, patterns] of Object.entries(LANGUAGE_PATTERNS)) {
    let score = 0;
    for (const [pattern, weight] of patterns) {
      // Reset regex lastIndex
      pattern.lastIndex = 0;
      const matches = code.match(pattern);
      if (matches) {
        score += matches.length * weight;
      }
    }
    scores.push({ language, score });
  }

  // TypeScript is a superset of JavaScript — boost TS score with JS patterns
  const jsScore = scores.find((s) => s.language === "javascript")?.score || 0;
  const tsEntry = scores.find((s) => s.language === "typescript");
  if (tsEntry) {
    tsEntry.score += jsScore * 0.3;
  }

  // Sort by score descending
  scores.sort((a, b) => b.score - a.score);

  const totalScore = scores.reduce((sum, s) => sum + s.score, 0);
  const bestScore = scores[0];

  if (totalScore === 0) {
    return { language: "python", confidence: 0 };
  }

  const confidence = Math.min(bestScore.score / totalScore, 0.99);

  return {
    language: bestScore.language,
    confidence: Math.round(confidence * 100) / 100,
  };
}
