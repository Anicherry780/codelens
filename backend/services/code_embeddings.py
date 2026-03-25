"""
ML Model 3: Code Similarity via CodeBERT embeddings (Hugging Face Inference API).
Finds semantically similar problems from a pre-built database.
"""

import os
import json
import math
import requests

HF_API_TOKEN = os.getenv("HF_API_TOKEN", "")
HF_MODEL = "microsoft/codebert-base"
HF_API_URL = f"https://api-inference.huggingface.co/pipeline/feature-extraction/{HF_MODEL}"

EMBEDDINGS_PATH = os.path.join(os.path.dirname(__file__), "..", "models", "problem_embeddings.json")

# Load pre-computed embeddings at import time
_problem_db = None


def _get_problem_db() -> list:
    global _problem_db
    if _problem_db is None:
        if os.path.exists(EMBEDDINGS_PATH):
            with open(EMBEDDINGS_PATH, "r") as f:
                _problem_db = json.load(f)
        else:
            _problem_db = []
    return _problem_db


def _get_embedding(text: str) -> list | None:
    """Get embedding from Hugging Face Inference API."""
    if not HF_API_TOKEN:
        return None

    headers = {"Authorization": f"Bearer {HF_API_TOKEN}"}
    # Truncate to first 512 tokens worth of text
    truncated = text[:2000]

    try:
        response = requests.post(
            HF_API_URL,
            headers=headers,
            json={"inputs": truncated, "options": {"wait_for_model": True}},
            timeout=30,
        )
        if response.status_code == 200:
            result = response.json()
            # CodeBERT returns [batch][tokens][hidden_dim]
            # Mean pool across tokens to get a single vector
            if isinstance(result, list) and len(result) > 0:
                if isinstance(result[0], list) and isinstance(result[0][0], list):
                    # Shape: [1][seq_len][768] — mean pool
                    tokens = result[0]
                    embedding = [sum(t[i] for t in tokens) / len(tokens) for i in range(len(tokens[0]))]
                    return embedding
                elif isinstance(result[0], list):
                    # Shape: [seq_len][768] — mean pool
                    tokens = result
                    embedding = [sum(t[i] for t in tokens) / len(tokens) for i in range(len(tokens[0]))]
                    return embedding
                elif isinstance(result[0], (int, float)):
                    return result
        return None
    except Exception:
        return None


def _cosine_similarity(a: list, b: list) -> float:
    """Compute cosine similarity between two vectors."""
    dot = sum(x * y for x, y in zip(a, b))
    norm_a = math.sqrt(sum(x * x for x in a))
    norm_b = math.sqrt(sum(x * x for x in b))
    if norm_a == 0 or norm_b == 0:
        return 0.0
    return dot / (norm_a * norm_b)


def find_similar_problems(code: str, top_k: int = 3) -> list:
    """Find similar problems from the pre-built database using CodeBERT embeddings."""
    problem_db = _get_problem_db()

    if not problem_db:
        return _fallback_similar_problems(code)

    # Get embedding for input code
    code_embedding = _get_embedding(code)

    if code_embedding is None:
        return _fallback_similar_problems(code)

    # Compute similarities
    scored = []
    for problem in problem_db:
        if "embedding" in problem and problem["embedding"]:
            sim = _cosine_similarity(code_embedding, problem["embedding"])
            scored.append({
                "name": problem["name"],
                "similarity": round(sim, 2),
                "description": problem["description"],
                "category": problem["category"],
            })

    # Sort by similarity descending
    scored.sort(key=lambda x: x["similarity"], reverse=True)
    return scored[:top_k]


def _fallback_similar_problems(code: str) -> list:
    """Keyword-based fallback when embeddings are unavailable."""
    code_lower = code.lower()

    problems = [
        {"name": "Two Sum", "keywords": ["hashmap", "map", "dict", "complement", "target", "sum"], "category": "Hash Map", "description": "Find two numbers that add up to target using a hash map for O(n) lookup."},
        {"name": "Binary Search", "keywords": ["left", "right", "mid", "binary", "sorted", "bisect"], "category": "Binary Search", "description": "Search a sorted array by repeatedly dividing the search interval in half."},
        {"name": "Fibonacci Sequence", "keywords": ["fibonacci", "fib", "n-1", "n-2", "memoize", "memo"], "category": "Dynamic Programming", "description": "Compute the nth Fibonacci number using recursion or dynamic programming."},
        {"name": "Merge Sort", "keywords": ["merge", "divide", "conquer", "left", "right", "mid", "sort"], "category": "Divide & Conquer", "description": "Sort by dividing array in half, sorting each half, then merging."},
        {"name": "BFS / Level Order", "keywords": ["queue", "bfs", "level", "breadth", "neighbor", "visited"], "category": "Graph/Tree", "description": "Traverse a graph or tree level by level using a queue."},
        {"name": "DFS / Backtracking", "keywords": ["dfs", "depth", "stack", "backtrack", "recurse", "visited"], "category": "Graph/Tree", "description": "Explore as far as possible along each branch before backtracking."},
        {"name": "Sliding Window", "keywords": ["window", "left", "right", "substring", "subarray", "shrink", "expand"], "category": "Two Pointers", "description": "Maintain a window that slides over the array to find optimal subarrays."},
        {"name": "Linked List Reversal", "keywords": ["next", "prev", "node", "head", "linked", "reverse"], "category": "Linked List", "description": "Reverse a linked list by reassigning pointers iteratively or recursively."},
        {"name": "Quick Sort", "keywords": ["pivot", "partition", "quick", "swap"], "category": "Divide & Conquer", "description": "Sort by selecting a pivot and partitioning around it."},
        {"name": "Dynamic Programming (Tabulation)", "keywords": ["dp", "table", "bottom-up", "memo", "subproblem", "optimal"], "category": "Dynamic Programming", "description": "Break problem into overlapping subproblems and store results."},
        {"name": "Tree Traversal (Inorder/Preorder)", "keywords": ["inorder", "preorder", "postorder", "tree", "root", "left", "right"], "category": "Tree", "description": "Visit all nodes in a binary tree in a specific order."},
        {"name": "Heap / Priority Queue", "keywords": ["heap", "priority", "heapq", "min", "max", "extract"], "category": "Heap", "description": "Use a heap to efficiently find min/max elements."},
    ]

    scored = []
    for problem in problems:
        score = sum(1 for kw in problem["keywords"] if kw in code_lower)
        if score > 0:
            similarity = min(round(score / len(problem["keywords"]), 2), 0.99)
            scored.append({
                "name": problem["name"],
                "similarity": similarity,
                "description": problem["description"],
                "category": problem["category"],
            })

    scored.sort(key=lambda x: x["similarity"], reverse=True)
    return scored[:3] if scored else [
        {"name": "General Algorithm", "similarity": 0.3, "description": "A general algorithmic pattern.", "category": "General"},
    ]
