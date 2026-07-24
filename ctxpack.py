import sys
import os
import argparse
import math
import re

# Stopwords for keyword matching
STOPWORDS = {
    'a', 'about', 'above', 'after', 'again', 'against', 'all', 'am', 'an', 'and',
    'any', 'are', "aren't", 'as', 'at', 'be', 'because', 'been', 'before', 'being',
    'below', 'between', 'both', 'but', 'by', 'can', "can't", 'cannot', 'could',
    'did', 'do', 'does', 'doing', 'done', 'down', 'during', 'each', 'few', 'for',
    'from', 'further', 'had', 'has', 'have', 'having', 'he', 'her', 'here', 'hers',
    'herself', 'him', 'himself', 'his', 'how', 'i', 'if', 'in', 'into', 'is', 'it',
    'its', 'itself', 'just', 'me', 'more', 'most', 'my', 'myself', 'no', 'nor',
    'not', 'of', 'off', 'on', 'once', 'only', 'or', 'other', 'our', 'ours',
    'ourselves', 'out', 'over', 'own', 'same', 'she', 'should', 'so', 'some',
    'such', 'than', 'that', 'the', 'their', 'theirs', 'them', 'themselves', 'then',
    'there', 'these', 'they', 'this', 'those', 'through', 'to', 'too', 'under',
    'until', 'up', 'very', 'was', 'we', 'were', 'what', 'when', 'where', 'which',
    'while', 'who', 'whom', 'why', 'will', 'with', 'you', 'your', 'yours'
}

IGNORED_DIRS = {
    '.git', '.vscode', '.idea', '__pycache__', 'node_modules', 'venv', '.venv',
    'env', 'dist', 'build', 'target', '.pytest_cache', '.mypy_cache'
}

IGNORED_FILES = {
    'package-lock.json', 'yarn.lock', 'poetry.lock', 'Pipfile.lock', 'Cargo.lock'
}

def count_tokens(text: str) -> int:
    """Exact mathematical token count formula: math.ceil(len(text) / 4)"""
    return math.ceil(len(text) / 4)

def is_text_file(filepath: str) -> bool:
    """Check if a file is plain text by attempting UTF-8 decode."""
    try:
        with open(filepath, 'rb') as f:
            chunk = f.read(8192)
            if b'\x00' in chunk:
                return False
            chunk.decode('utf-8')
            return True
    except Exception:
        return False

def get_task_keywords(task: str) -> set:
    words = re.findall(r'\w+', task.lower())
    return {w for w in words if w not in STOPWORDS and len(w) > 1}

def score_file(rel_path: str, content: str, task_keywords: set) -> float:
    path_words = set(re.findall(r'\w+', rel_path.lower()))
    filename_matches = sum(1 for kw in task_keywords if kw in path_words)
    filename_score = filename_matches * 10.0

    content_words = re.findall(r'\w+', content.lower())
    content_matches = sum(1 for w in content_words if w in task_keywords)
    tf_score = content_matches * 1.0

    depth = rel_path.count(os.sep)
    depth_penalty = depth * 0.1

    return (filename_score + tf_score) - depth_penalty

def scan_repository(base_path: str, task_keywords: set):
    scored_files = []
    
    for root, dirs, files in os.walk(base_path):
        # Ignore noise directories in-place
        dirs[:] = [d for d in dirs if d not in IGNORED_DIRS and not d.startswith('.')]
        dirs.sort()  # Ensure deterministic traversal order

        for file in sorted(files):
            if file in IGNORED_FILES or file.startswith('.'):
                continue
            
            full_path = os.path.join(root, file)
            rel_path = os.path.relpath(full_path, base_path).replace('\\', '/')

            if not is_text_file(full_path):
                continue

            try:
                with open(full_path, 'r', encoding='utf-8', errors='replace') as f:
                    content = f.read()
            except Exception:
                continue

            score = score_file(rel_path, content, task_keywords)
            scored_files.append({
                'rel_path': rel_path,
                'full_path': full_path,
                'content': content,
                'score': score
            })

    # Sort deterministically: highest score first, then alphabetically by relative path
    scored_files.sort(key=lambda x: (-x['score'], x['rel_path']))
    return scored_files

def format_tree(files) -> str:
    paths = sorted([f['rel_path'] for f in files])
    tree_lines = ["Repository Structure (Included Files):"]
    for p in paths:
        tree_lines.append(f"  ├── {p}")
    return "\n".join(tree_lines) + "\n\n"

def pack_context(base_path: str, task: str, budget: int, scored_files: list):
    task_keywords = get_task_keywords(task)
    
    # 1. Prepare Header
    header = f"# Context Bundle for Task: {task}\n\n"
    current_tokens = count_tokens(header)
    
    if current_tokens > budget:
        sys.stderr.write("Error: Budget too small even for header.\n")
        sys.exit(1)

    included_files = []
    file_contents = []

    # Filter/Truncate files to fit budget
    for item in scored_files:
        remaining_budget = budget - current_tokens
        if remaining_budget < 100:
            break  # Skip if remaining budget is too low for meaningful snippet

        rel_path = item['rel_path']
        content = item['content']
        
        file_header = f"## File: {rel_path}\n```\n"
        file_footer = "\n