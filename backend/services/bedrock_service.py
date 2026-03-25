"""
LLM: Amazon Nova Lite via AWS Bedrock (boto3).
Generates line-by-line explanations, complexity reasoning, and quiz questions.
"""

import os
import json
import boto3

AWS_REGION = os.getenv("AWS_REGION", "us-east-1")
MODEL_ID = "amazon.nova-lite-v1:0"


def _get_client():
    kwargs = {"region_name": AWS_REGION}
    # Use explicit keys if provided, otherwise fall back to ~/.aws/credentials
    access_key = os.getenv("AWS_ACCESS_KEY_ID")
    secret_key = os.getenv("AWS_SECRET_ACCESS_KEY")
    if access_key and secret_key:
        kwargs["aws_access_key_id"] = access_key
        kwargs["aws_secret_access_key"] = secret_key
    return boto3.client("bedrock-runtime", **kwargs)


def analyze_with_nova(code: str, language: str) -> dict:
    """Call Amazon Nova Lite to get explanations, complexity analysis, and quiz."""
    prompt = _build_prompt(code, language)

    try:
        client = _get_client()
        response = client.invoke_model(
            modelId=MODEL_ID,
            contentType="application/json",
            accept="application/json",
            body=json.dumps({
                "messages": [
                    {
                        "role": "user",
                        "content": [{"text": prompt}],
                    }
                ],
                "inferenceConfig": {
                    "maxTokens": 4096,
                    "temperature": 0.3,
                    "topP": 0.9,
                },
            }),
        )

        result = json.loads(response["body"].read())
        output_text = result["output"]["message"]["content"][0]["text"]
        return _parse_response(output_text)

    except Exception as e:
        # Return a structured error fallback
        return _fallback_response(code, language, str(e))


def _build_prompt(code: str, language: str) -> str:
    return f"""You are a code analysis assistant. Analyze the following {language} code and return ONLY a valid JSON object with exactly this structure. Do not include any text, markdown backticks, or explanation outside the JSON.

{{
  "explanation": {{
    "summary": "Brief 1-2 sentence summary of what this code does",
    "lines": [
      {{
        "lineNumber": 1,
        "code": "the actual code on this line",
        "explanation": "What this line does and why"
      }}
    ]
  }},
  "complexity": {{
    "time": {{
      "notation": "O(...)",
      "explanation": "Why this is the time complexity"
    }},
    "space": {{
      "notation": "O(...)",
      "explanation": "Why this is the space complexity"
    }},
    "bottlenecks": [
      {{
        "lineNumbers": [3, 4],
        "description": "What makes these lines a bottleneck"
      }}
    ],
    "fasterAlternative": {{
      "approach": "Name of faster approach",
      "code": "Short code snippet of the faster version",
      "time": "O(...)",
      "space": "O(...)"
    }}
  }},
  "quiz": [
    {{
      "question": "A question about this code",
      "options": ["Option A", "Option B", "Option C", "Option D"],
      "correctIndex": 0,
      "explanation": "Why this answer is correct"
    }}
  ]
}}

Generate 5 quiz questions. Include ALL lines of code in the explanation.lines array.

Code to analyze:
```{language}
{code}
```"""


def _parse_response(text: str) -> dict:
    """Parse JSON from Nova's response with fallback strategies."""
    # Strategy 1: Direct parse
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass

    # Strategy 2: Extract between first { and last }
    try:
        start = text.index("{")
        end = text.rindex("}") + 1
        return json.loads(text[start:end])
    except (ValueError, json.JSONDecodeError):
        pass

    # Strategy 3: Strip markdown fences
    try:
        cleaned = text.replace("```json", "").replace("```", "").strip()
        return json.loads(cleaned)
    except json.JSONDecodeError:
        pass

    raise ValueError(f"Failed to parse Nova response as JSON: {text[:200]}...")


def _fallback_response(code: str, language: str, error: str) -> dict:
    """Generate a basic fallback response when Nova is unavailable."""
    lines = code.strip().split("\n")
    return {
        "explanation": {
            "summary": f"Analysis unavailable ({error}). Showing code structure.",
            "lines": [
                {
                    "lineNumber": i + 1,
                    "code": line,
                    "explanation": "AI analysis temporarily unavailable.",
                }
                for i, line in enumerate(lines)
            ],
        },
        "complexity": {
            "time": {"notation": "Unknown", "explanation": "AI analysis temporarily unavailable."},
            "space": {"notation": "Unknown", "explanation": "AI analysis temporarily unavailable."},
            "bottlenecks": [],
            "fasterAlternative": {
                "approach": "N/A",
                "code": "",
                "time": "N/A",
                "space": "N/A",
            },
        },
        "quiz": [
            {
                "question": "What programming language is this code written in?",
                "options": ["Python", "JavaScript", "Java", "C++"],
                "correctIndex": ["python", "javascript", "java", "cpp"].index(language)
                if language in ["python", "javascript", "java", "cpp"]
                else 0,
                "explanation": f"This code is written in {language}.",
            }
        ],
    }
