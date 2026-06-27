"""
Bug Detector using CodeBERT
Classifies Python code snippets as buggy or clean.
"""
import argparse
import ast
import os
import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification

MODEL_NAME = "microsoft/codebert-base"
LABELS = ["clean", "buggy"]


class BugDetector:
    def __init__(self, model_path: str = None):
        self.tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
        if model_path and os.path.exists(model_path):
            self.model = AutoModelForSequenceClassification.from_pretrained(model_path)
            print(f"Loaded fine-tuned model from {model_path}")
        else:
            self.model = AutoModelForSequenceClassification.from_pretrained(
                MODEL_NAME, num_labels=2
            )
            print("Using base CodeBERT (not fine-tuned) — run training notebook first for best results")
        self.model.eval()

    def predict(self, code: str) -> dict:
        inputs = self.tokenizer(
            code, return_tensors="pt", truncation=True,
            max_length=512, padding="max_length"
        )
        with torch.no_grad():
            logits = self.model(**inputs).logits
        probs = torch.softmax(logits, dim=-1).squeeze()
        label_idx = probs.argmax().item()
        return {
            "label": LABELS[label_idx],
            "confidence": round(probs[label_idx].item(), 4),
            "clean_prob": round(probs[0].item(), 4),
            "buggy_prob": round(probs[1].item(), 4),
        }

    def analyze_file(self, path: str) -> list[dict]:
        with open(path) as f:
            source = f.read()

        tree = ast.parse(source)
        results = []
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                snippet = ast.get_source_segment(source, node) or ""
                if snippet:
                    result = self.predict(snippet)
                    result["function"] = node.name
                    result["line"] = node.lineno
                    results.append(result)
        return results


def main():
    parser = argparse.ArgumentParser(description="Detect bugs in Python files")
    parser.add_argument("--file", required=True, help="Python file to analyze")
    parser.add_argument("--model", default=None, help="Path to fine-tuned model dir")
    args = parser.parse_args()

    detector = BugDetector(model_path=args.model)
    results = detector.analyze_file(args.file)

    print(f"\n{'Function':<30} {'Line':<6} {'Label':<8} {'Confidence':<12}")
    print("-" * 60)
    for r in results:
        flag = "🐛" if r["label"] == "buggy" else "✅"
        print(f"{flag} {r['function']:<28} {r['line']:<6} {r['label']:<8} {r['confidence']:.2%}")

    buggy = [r for r in results if r["label"] == "buggy"]
    print(f"\n{len(buggy)}/{len(results)} functions flagged as potentially buggy.")


if __name__ == "__main__":
    main()
