# ctxpack — CLI Context Bundling Tool

A zero-dependency Python CLI tool designed to bundle project repository files into an optimized markdown context package for AI models based on a specific task and token budget.

## Features
- **Zero External Dependencies**: Built strictly using the Python standard library.
- **Exact Token Enforcement**: Uses the formula `ceil(len(text) / 4)` to respect context limits.
- **Deterministic Scanning**: Guarantees identical byte output across multiple runs.
- **Noise Filtering**: Automatically ignores binary files, `.git`, `node_modules`, and lockfiles.
- **Audit Manifest**: Exports a structured JSON log accounting for every included/excluded file.

## Requirements
- Python 3.10+

## Quickstart

Run the tool directly against any codebase folder:

```bash
python ctxpack.py --path . --task "implement authentication logic" --budget 4000 --out context_bundle.md --manifest manifest.json