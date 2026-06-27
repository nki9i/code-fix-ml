# 🐛 Code Fix ML

A machine learning pipeline that detects buggy code snippets and suggests fixes — plus a GitHub repo dependency analyzer.

## Features

- 🐛 **Bug Detector** — classifies Python functions as buggy or clean using a fine-tuned CodeBERT model
- 🔧 **Fix Suggester** — uses GPT-4o to propose corrected code for flagged snippets
- 🕸️ **Repo Analyzer** — maps inter-module dependencies in a Python repo as a graph
- 📓 **Jupyter Notebooks** — end-to-end EDA, training, and evaluation walkthroughs
- 📊 Model trained on the [CodeSearchNet](https://github.com/github/CodeSearchNet) + [Bugs2Fix](https://github.com/michiyasunaga/BugNet) datasets

## Structure

```
code-fix-ml/
├── notebooks/
│   ├── 01_eda.ipynb              # Dataset exploration
│   ├── 02_train_bug_detector.ipynb
│   └── 03_repo_dependency_graph.ipynb
├── src/
│   ├── detector.py               # Bug classification
│   ├── fixer.py                  # GPT-4o fix suggestions
│   └── repo_analyzer.py          # Dependency graph builder
├── data/                         # Sample datasets
└── requirements.txt
```

## Quick Start

```bash
git clone https://github.com/nki9i/code-fix-ml
cd code-fix-ml
pip install -r requirements.txt

# Detect bugs in a Python file
python src/detector.py --file your_script.py

# Analyze repo dependencies
python src/repo_analyzer.py --repo /path/to/repo --output graph.html
```

## Tech Stack

Python · PyTorch · HuggingFace Transformers · CodeBERT · NetworkX · Plotly · OpenAI API · Jupyter
