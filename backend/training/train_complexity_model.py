"""
Train a scikit-learn Random Forest classifier to predict Big-O complexity
from code structural features.

Run: python training/train_complexity_model.py
Output: models/complexity_model.joblib
"""

import os
import sys
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import cross_val_score
import joblib

# Add parent dir to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Features: [loopCount, maxNestingDepth, hasRecursion, numDataStructures,
#             hasSorting, hasBinaryDivision, nestedLoopCount, funcCallCount, lineCount]
# Labels:  0=O(1), 1=O(log n), 2=O(n), 3=O(n log n), 4=O(n²), 5=O(2^n)

COMPLEXITY_CLASSES = ["O(1)", "O(log n)", "O(n)", "O(n log n)", "O(n²)", "O(2^n)"]

# Training data: curated examples representing different complexity patterns
# Each row: [loopCount, maxNesting, hasRecursion, numDS, hasSorting, hasBinaryDiv, nestedLoops, funcCalls, lineCount]
TRAINING_DATA = np.array([
    # O(1) — constant time examples
    [0, 0, 0, 0, 0, 0, 0, 1, 3],
    [0, 1, 0, 1, 0, 0, 0, 0, 5],
    [0, 0, 0, 0, 0, 0, 0, 2, 4],
    [0, 1, 0, 1, 0, 0, 0, 1, 6],
    [0, 0, 0, 0, 0, 0, 0, 0, 2],
    [0, 1, 0, 0, 0, 0, 0, 3, 8],
    [0, 0, 0, 1, 0, 0, 0, 1, 4],
    [0, 1, 0, 0, 0, 0, 0, 0, 3],

    # O(log n) — binary search, binary division
    [1, 2, 0, 0, 0, 1, 0, 1, 10],
    [1, 1, 0, 1, 0, 1, 0, 0, 8],
    [1, 2, 0, 0, 0, 1, 0, 2, 12],
    [1, 1, 1, 0, 0, 1, 0, 1, 7],
    [1, 2, 0, 0, 0, 1, 0, 0, 9],
    [0, 2, 1, 0, 0, 1, 0, 2, 8],
    [1, 1, 0, 0, 0, 1, 0, 1, 6],
    [1, 2, 0, 1, 0, 1, 0, 0, 11],

    # O(n) — single loop
    [1, 1, 0, 0, 0, 0, 0, 1, 8],
    [1, 1, 0, 1, 0, 0, 0, 2, 10],
    [1, 2, 0, 0, 0, 0, 0, 0, 6],
    [1, 1, 0, 1, 0, 0, 0, 3, 12],
    [2, 1, 0, 0, 0, 0, 0, 1, 15],
    [1, 1, 0, 2, 0, 0, 0, 2, 9],
    [1, 2, 0, 0, 0, 0, 0, 1, 7],
    [2, 1, 0, 1, 0, 0, 0, 0, 11],
    [1, 1, 0, 0, 0, 0, 0, 4, 14],
    [1, 2, 0, 1, 0, 0, 0, 2, 10],

    # O(n log n) — sorting, merge sort patterns
    [1, 2, 1, 0, 0, 1, 0, 3, 20],
    [1, 1, 0, 0, 1, 0, 0, 1, 5],
    [2, 3, 1, 0, 0, 1, 0, 4, 25],
    [1, 2, 0, 0, 1, 0, 0, 2, 8],
    [2, 2, 1, 1, 0, 1, 0, 3, 18],
    [1, 1, 0, 0, 1, 0, 0, 1, 6],
    [1, 3, 1, 0, 0, 1, 0, 5, 22],
    [2, 2, 0, 0, 1, 0, 0, 2, 10],

    # O(n²) — nested loops
    [2, 2, 0, 0, 0, 0, 1, 1, 12],
    [2, 3, 0, 1, 0, 0, 1, 2, 15],
    [3, 2, 0, 0, 0, 0, 2, 0, 10],
    [2, 2, 0, 0, 0, 0, 1, 3, 18],
    [2, 3, 0, 1, 0, 0, 1, 1, 14],
    [3, 3, 0, 0, 0, 0, 2, 2, 20],
    [2, 2, 0, 0, 0, 0, 1, 0, 9],
    [2, 2, 0, 1, 0, 0, 1, 4, 16],
    [3, 3, 0, 0, 0, 0, 2, 1, 13],
    [2, 3, 0, 0, 0, 0, 1, 2, 11],

    # O(2^n) — recursion without memoization
    [0, 2, 1, 0, 0, 0, 0, 2, 6],
    [0, 3, 1, 0, 0, 0, 0, 3, 8],
    [1, 2, 1, 0, 0, 0, 0, 4, 10],
    [0, 3, 1, 1, 0, 0, 0, 3, 12],
    [0, 2, 1, 0, 0, 0, 0, 2, 5],
    [1, 3, 1, 0, 0, 0, 0, 5, 15],
    [0, 2, 1, 0, 0, 0, 0, 3, 7],
    [0, 3, 1, 1, 0, 0, 0, 4, 9],
])

LABELS = np.array(
    [0] * 8 +  # O(1)
    [1] * 8 +  # O(log n)
    [2] * 10 + # O(n)
    [3] * 8 +  # O(n log n)
    [4] * 10 + # O(n²)
    [5] * 8    # O(2^n)
)


def train():
    print("Training complexity prediction model...")
    print(f"Training samples: {len(TRAINING_DATA)}")
    print(f"Classes: {COMPLEXITY_CLASSES}")

    model = RandomForestClassifier(
        n_estimators=100,
        max_depth=10,
        random_state=42,
        class_weight="balanced",
    )

    # Cross-validation
    scores = cross_val_score(model, TRAINING_DATA, LABELS, cv=5, scoring="accuracy")
    print(f"Cross-validation accuracy: {scores.mean():.2f} (+/- {scores.std():.2f})")

    # Train on full data
    model.fit(TRAINING_DATA, LABELS)

    # Feature importance
    feature_names = [
        "loopCount", "maxNestingDepth", "hasRecursion", "numDataStructures",
        "hasSorting", "hasBinaryDivision", "nestedLoopCount", "funcCallCount", "lineCount"
    ]
    importances = model.feature_importances_
    print("\nFeature importances:")
    for name, imp in sorted(zip(feature_names, importances), key=lambda x: -x[1]):
        print(f"  {name}: {imp:.3f}")

    # Save model
    output_path = os.path.join(os.path.dirname(__file__), "..", "models", "complexity_model.joblib")
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    joblib.dump(model, output_path)
    print(f"\nModel saved to {output_path}")

    # Test predictions
    print("\nTest predictions:")
    test_cases = [
        ([0, 0, 0, 0, 0, 0, 0, 1, 3], "Simple getter"),
        ([1, 2, 0, 0, 0, 1, 0, 1, 10], "Binary search"),
        ([1, 1, 0, 1, 0, 0, 0, 2, 8], "Single loop with hashmap"),
        ([2, 2, 0, 0, 0, 0, 1, 1, 12], "Nested loops"),
        ([0, 2, 1, 0, 0, 0, 0, 2, 6], "Recursive without memo"),
    ]
    for features, desc in test_cases:
        pred = model.predict([features])[0]
        proba = model.predict_proba([features])[0]
        print(f"  {desc}: {COMPLEXITY_CLASSES[pred]} (confidence: {max(proba):.2f})")


if __name__ == "__main__":
    train()
