"""
Utility for building prompts and parsing AI responses.
Shared by bedrock_service and other services.
"""

import re


def detect_language(code: str) -> dict:
    """
    Server-side language detection using keyword/pattern analysis.
    Fallback for when the browser TF.js model isn't available.
    """
    code_lower = code.lower().strip()

    language_scores = {
        "python": 0,
        "javascript": 0,
        "java": 0,
        "cpp": 0,
        "csharp": 0,
        "go": 0,
        "rust": 0,
        "typescript": 0,
    }

    # Python indicators
    python_patterns = [
        (r"\bdef\s+\w+\s*\(", 3),
        (r"\bimport\s+\w+", 2),
        (r"\bfrom\s+\w+\s+import", 3),
        (r"print\s*\(", 2),
        (r":\s*$", 1),  # Colon at end of line
        (r"\bself\.", 3),
        (r"\bif\s+.*:", 1),
        (r"\bfor\s+\w+\s+in\s+", 3),
        (r"\belif\b", 3),
        (r"\b__\w+__\b", 3),
        (r"range\(", 2),
        (r"len\(", 1),
    ]

    # JavaScript indicators
    js_patterns = [
        (r"\bfunction\s+\w+\s*\(", 3),
        (r"\bconst\s+\w+", 2),
        (r"\blet\s+\w+", 2),
        (r"\bvar\s+\w+", 2),
        (r"=>\s*\{", 3),
        (r"console\.log", 3),
        (r"\bnew\s+Map\(", 2),
        (r"===|!==", 2),
        (r"\.forEach\(|\.map\(|\.filter\(", 2),
        (r"require\(|module\.exports", 3),
    ]

    # Java indicators
    java_patterns = [
        (r"\bpublic\s+(static\s+)?(?:void|int|String|boolean)", 4),
        (r"\bSystem\.out\.print", 4),
        (r"\bclass\s+\w+", 2),
        (r"\bprivate\s+\w+", 2),
        (r"\bnew\s+\w+\[", 2),
        (r"\bArrayList|HashMap|LinkedList", 3),
        (r"@Override", 3),
        (r"\bthrows\s+\w+", 3),
    ]

    # C++ indicators
    cpp_patterns = [
        (r"#include\s*<", 4),
        (r"\bvector<", 4),
        (r"\bstd::", 4),
        (r"\bcout\s*<<", 3),
        (r"\bcin\s*>>", 3),
        (r"int\s+main\s*\(", 3),
        (r"\busing\s+namespace\s+std", 4),
        (r"\btemplate\s*<", 3),
    ]

    # C# indicators
    csharp_patterns = [
        (r"\busing\s+System", 4),
        (r"\bnamespace\s+\w+", 3),
        (r"\bConsole\.Write", 4),
        (r"\bvar\s+\w+\s*=", 1),
        (r"\basync\s+Task", 3),
        (r"\bLINQ|\.Select\(|\.Where\(", 3),
    ]

    # Go indicators
    go_patterns = [
        (r"\bpackage\s+\w+", 4),
        (r"\bfunc\s+\w+\s*\(", 3),
        (r"\bfmt\.Print", 4),
        (r":=", 3),
        (r"\bgo\s+\w+", 2),
        (r"\bchan\s+\w+", 3),
        (r"\bdefer\s+", 3),
    ]

    # Rust indicators
    rust_patterns = [
        (r"\bfn\s+\w+\s*\(", 3),
        (r"\blet\s+mut\s+", 4),
        (r"\bimpl\s+\w+", 4),
        (r"\bprintln!\(", 4),
        (r"&str|&mut|&self", 3),
        (r"\bmatch\s+\w+\s*\{", 3),
        (r"->", 1),
        (r"\bOption<|Result<", 3),
    ]

    # TypeScript indicators
    ts_patterns = [
        (r":\s*(string|number|boolean|void)\b", 3),
        (r"\binterface\s+\w+\s*\{", 4),
        (r"\btype\s+\w+\s*=", 3),
        (r"<\w+>", 1),
        (r"\bas\s+\w+", 2),
    ]

    pattern_map = {
        "python": python_patterns,
        "javascript": js_patterns,
        "java": java_patterns,
        "cpp": cpp_patterns,
        "csharp": csharp_patterns,
        "go": go_patterns,
        "rust": rust_patterns,
        "typescript": ts_patterns,
    }

    for lang, patterns in pattern_map.items():
        for pattern, weight in patterns:
            matches = len(re.findall(pattern, code, re.MULTILINE))
            language_scores[lang] += matches * weight

    # Also add JS score to TS (since TS is a superset)
    language_scores["typescript"] += language_scores["javascript"] * 0.3

    best_lang = max(language_scores, key=language_scores.get)
    total = sum(language_scores.values())
    confidence = language_scores[best_lang] / total if total > 0 else 0

    return {
        "language": best_lang,
        "confidence": round(min(confidence, 0.99), 2),
    }
