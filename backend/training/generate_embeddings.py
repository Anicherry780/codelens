"""
Pre-compute CodeBERT embeddings for the problem database.
Requires HF_API_TOKEN environment variable.

Run: python training/generate_embeddings.py
Output: updates models/problem_embeddings.json with embeddings
"""

import os
import sys
import json
import time
import requests

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

HF_API_TOKEN = os.getenv("HF_API_TOKEN", "")
HF_MODEL = "microsoft/codebert-base"
HF_API_URL = f"https://api-inference.huggingface.co/pipeline/feature-extraction/{HF_MODEL}"
EMBEDDINGS_PATH = os.path.join(os.path.dirname(__file__), "..", "models", "problem_embeddings.json")


def get_embedding(text: str) -> list:
    """Get embedding from Hugging Face Inference API."""
    headers = {"Authorization": f"Bearer {HF_API_TOKEN}"}
    truncated = text[:2000]

    response = requests.post(
        HF_API_URL,
        headers=headers,
        json={"inputs": truncated, "options": {"wait_for_model": True}},
        timeout=60,
    )

    if response.status_code == 200:
        result = response.json()
        # Mean pool across tokens
        if isinstance(result, list) and len(result) > 0:
            if isinstance(result[0], list) and isinstance(result[0][0], list):
                tokens = result[0]
            elif isinstance(result[0], list):
                tokens = result
            else:
                return result

            embedding = [sum(t[i] for t in tokens) / len(tokens) for i in range(len(tokens[0]))]
            return embedding

    raise Exception(f"HF API error: {response.status_code} {response.text[:200]}")


def main():
    if not HF_API_TOKEN:
        print("ERROR: Set HF_API_TOKEN environment variable")
        print("Get a free token at https://huggingface.co/settings/tokens")
        sys.exit(1)

    with open(EMBEDDINGS_PATH, "r") as f:
        problems = json.load(f)

    print(f"Generating embeddings for {len(problems)} problems...")

    for i, problem in enumerate(problems):
        print(f"  [{i+1}/{len(problems)}] {problem['name']}...", end=" ")
        try:
            embedding = get_embedding(problem["code"])
            problem["embedding"] = embedding
            print(f"done ({len(embedding)} dims)")
        except Exception as e:
            print(f"FAILED: {e}")
            problem["embedding"] = []

        # Rate limit: 1 request per second
        if i < len(problems) - 1:
            time.sleep(1)

    with open(EMBEDDINGS_PATH, "w") as f:
        json.dump(problems, f, indent=2)

    success = sum(1 for p in problems if p["embedding"])
    print(f"\nDone: {success}/{len(problems)} embeddings generated")
    print(f"Saved to {EMBEDDINGS_PATH}")


if __name__ == "__main__":
    main()
