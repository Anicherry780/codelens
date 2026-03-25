"""
ML Model 2: Complexity Predictor (scikit-learn)
Extracts code features and predicts Big-O complexity class.
"""

import re
import os
import joblib
import numpy as np

MODEL_PATH = os.path.join(os.path.dirname(__file__), "..", "models", "complexity_model.joblib")

# Complexity classes
COMPLEXITY_CLASSES = ["O(1)", "O(log n)", "O(n)", "O(n log n)", "O(n²)", "O(2^n)"]

# Load model at import time if available
_model = None


def _get_model():
    global _model
    if _model is None and os.path.exists(MODEL_PATH):
        _model = joblib.load(MODEL_PATH)
    return _model


def extract_features(code: str, language: str) -> dict:
    """Extract structural features from code for complexity prediction."""
    lines = code.strip().split("\n")
    code_lower = code.lower()

    # Count loops
    loop_keywords = ["for ", "while ", "foreach"]
    loop_count = sum(code_lower.count(kw) for kw in loop_keywords)

    # Nesting depth (approximate via indentation)
    max_nesting = 0
    for line in lines:
        stripped = line.lstrip()
        if stripped:
            indent = len(line) - len(stripped)
            # Approximate nesting: 4 spaces or 1 tab = 1 level
            level = indent // 4 if "	" not in line else line.count("	")
            max_nesting = max(max_nesting, level)

    # Recursion detection
    # Look for function definitions and self-calls
    has_recursion = False
    func_names = re.findall(r"(?:def|function|void|int|public\s+\w+)\s+(\w+)\s*\(", code)
    for name in func_names:
        # Check if function name appears in its own body (rough recursion check)
        pattern = rf"\b{re.escape(name)}\s*\("
        matches = list(re.finditer(pattern, code))
        if len(matches) > 1:  # More than just the definition
            has_recursion = True
            break

    # Data structure detection
    data_structures = []
    ds_patterns = {
        "array": r"\[.*\]|Array|list|vector|int\[\]",
        "hashmap": r"dict|Map|HashMap|map\[|{}|set\(|HashSet",
        "tree": r"TreeNode|BinaryTree|BST|root\.left|root\.right",
        "stack": r"stack|Stack|\.push|\.pop",
        "queue": r"queue|Queue|deque|\.enqueue",
        "heap": r"heap|heapq|PriorityQueue|heappush",
        "graph": r"graph|Graph|adjacency|visited|neighbors",
    }
    for ds_name, pattern in ds_patterns.items():
        if re.search(pattern, code, re.IGNORECASE):
            data_structures.append(ds_name)

    # Sorting detection
    has_sorting = bool(re.search(r"\.sort|sorted\(|Arrays\.sort|Collections\.sort|merge.*sort|quick.*sort", code, re.IGNORECASE))

    # Division/binary pattern detection (log n indicator)
    has_binary_division = bool(re.search(r"//\s*2|/\s*2|>>|mid|binary|bisect", code, re.IGNORECASE))

    # Nested loop detection (n² indicator)
    nested_loop_count = 0
    in_loop = False
    for line in lines:
        stripped = line.strip()
        is_loop = any(stripped.startswith(kw) for kw in ["for ", "while "])
        if is_loop:
            if in_loop:
                nested_loop_count += 1
            in_loop = True

    # Function call count
    func_calls = len(re.findall(r"\w+\s*\(", code)) - len(func_names)

    features = {
        "loopCount": loop_count,
        "maxNestingDepth": max_nesting,
        "hasRecursion": has_recursion,
        "dataStructures": data_structures,
        "hasSorting": has_sorting,
        "hasBinaryDivision": has_binary_division,
        "nestedLoopCount": nested_loop_count,
        "funcCallCount": max(func_calls, 0),
        "lineCount": len(lines),
    }

    return features


def features_to_vector(features: dict) -> np.ndarray:
    """Convert feature dict to numpy array for model input."""
    return np.array([
        features["loopCount"],
        features["maxNestingDepth"],
        int(features["hasRecursion"]),
        len(features["dataStructures"]),
        int(features["hasSorting"]),
        int(features["hasBinaryDivision"]),
        features["nestedLoopCount"],
        features["funcCallCount"],
        features["lineCount"],
    ]).reshape(1, -1)


def predict_complexity(code: str, language: str) -> dict:
    """Predict Big-O complexity from code features."""
    features = extract_features(code, language)
    feature_vector = features_to_vector(features)

    model = _get_model()
    if model is not None:
        # Use trained model
        prediction_idx = model.predict(feature_vector)[0]
        probabilities = model.predict_proba(feature_vector)[0]
        confidence = float(max(probabilities))
        predicted = COMPLEXITY_CLASSES[prediction_idx]
    else:
        # Heuristic fallback when model not trained yet
        predicted, confidence = _heuristic_predict(features)

    return {
        "predicted": predicted,
        "confidence": round(confidence, 2),
        "features": {
            "loopCount": features["loopCount"],
            "maxNestingDepth": features["maxNestingDepth"],
            "hasRecursion": features["hasRecursion"],
            "dataStructures": features["dataStructures"],
        },
    }


def _heuristic_predict(features: dict) -> tuple:
    """Rule-based fallback for when the ML model isn't available."""
    if features["hasRecursion"] and not features["hasBinaryDivision"]:
        if features["loopCount"] == 0:
            return "O(2^n)", 0.7
        return "O(n²)", 0.6

    if features["hasRecursion"] and features["hasBinaryDivision"]:
        return "O(n log n)", 0.65

    if features["nestedLoopCount"] > 0:
        return "O(n²)", 0.8

    if features["hasSorting"]:
        return "O(n log n)", 0.75

    if features["hasBinaryDivision"] and features["loopCount"] > 0:
        return "O(log n)", 0.7

    if features["loopCount"] > 0:
        return "O(n)", 0.75

    return "O(1)", 0.8
