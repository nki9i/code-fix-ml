"""
Code Fix Suggester
Uses GPT-4o to suggest fixes for flagged buggy code.
"""
import os
from openai import OpenAI
from detector import BugDetector

client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))

SYSTEM_PROMPT = """You are an expert Python code reviewer.
Given a Python function that is likely buggy, identify the bug and return the corrected version.
Format:
BUG: <one-line description of the bug>
FIX:
```python
<corrected code>
```"""


def suggest_fix(code: str) -> str:
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"```python\n{code}\n```"},
        ],
        temperature=0.2,
    )
    return response.choices[0].message.content


def analyze_and_fix(filepath: str, model_path: str = None):
    import ast
    detector = BugDetector(model_path=model_path)
    with open(filepath) as f:
        source = f.read()

    tree = ast.parse(source)
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            snippet = ast.get_source_segment(source, node) or ""
            result = detector.predict(snippet)
            if result["label"] == "buggy" and result["confidence"] > 0.7:
                print(f"\n🐛 Suspected bug in `{node.name}` (line {node.lineno})")
                print(f"   Confidence: {result['confidence']:.2%}")
                print(f"\n{suggest_fix(snippet)}")
                print("\n" + "─" * 60)
