import sys
import os
import argparse
import math
import re
import json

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
    return math.ceil(len(text) / 4)

def is_text_file(filepath: str) -> bool:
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
    excluded_files = []
    
    for root, dirs, files in os.walk(base_path):
        for d in list(dirs):
            if d in IGNORED_DIRS or d.startswith('.'):
                excluded_files.append({
                    "path": os.path.relpath(os.path.join(root, d), base_path).replace('\\', '/'),
                    "reason": "Ignored directory / noise"
                })
        
        dirs[:] = [d for d in dirs if d not in IGNORED_DIRS and not d.startswith('.')]
        dirs.sort()

        for file in sorted(files):
            full_path = os.path.join(root, file)
            rel_path = os.path.relpath(full_path, base_path).replace('\\', '/')

            if file in IGNORED_FILES or file.startswith('.'):
                excluded_files.append({
                    "path": rel_path,
                    "reason": "Ignored noise/lock file"
                })
                continue

            if not is_text_file(full_path):
                excluded_files.append({
                    "path": rel_path,
                    "reason": "Binary or non-UTF-8 unreadable file"
                })
                continue

            try:
                with open(full_path, 'r', encoding='utf-8', errors='replace') as f:
                    content = f.read()
            except Exception:
                excluded_files.append({
                    "path": rel_path,
                    "reason": "Unreadable file"
                })
                continue

            score = score_file(rel_path, content, task_keywords)
            scored_files.append({
                'rel_path': rel_path,
                'full_path': full_path,
                'content': content,
                'score': score
            })

    scored_files.sort(key=lambda x: (-x['score'], x['rel_path']))
    return scored_files, excluded_files

def format_tree(files) -> str:
    paths = sorted([f['rel_path'] for f in files])
    tree_lines = ["Repository Structure (Included Files):"]
    for p in paths:
        tree_lines.append(f"  ├── {p}")
    return "\n".join(tree_lines) + "\n\n"

def pack_context(base_path: str, task: str, budget: int, scored_files: list, initial_excluded: list):
    header = f"# Context Bundle for Task: {task}\n\n"
    current_tokens = count_tokens(header)
    
    if current_tokens > budget:
        sys.stderr.write("Error: Budget too small even for header.\n")
        sys.exit(1)

    included_manifest = []
    excluded_manifest = list(initial_excluded)
    file_contents = []
    included_files = []

    for item in scored_files:
        remaining_budget = budget - current_tokens
        rel_path = item['rel_path']
        content = item['content']
        
        file_header = f"## File: {rel_path}\n```\n"
        file_footer = "\n```\n\n"
        wrapper_tokens = count_tokens(file_header + file_footer)

        if wrapper_tokens >= remaining_budget:
            excluded_manifest.append({
                "path": rel_path,
                "reason": "Budget limit exceeded (header/wrapper too large)"
            })
            continue

        available_content_budget = remaining_budget - wrapper_tokens
        full_block_tokens = count_tokens(content)

        if full_block_tokens <= available_content_budget:
            included_files.append(item)
            block_text = f"{file_header}{content}{file_footer}"
            file_contents.append(block_text)
            block_tokens = count_tokens(block_text)
            current_tokens += block_tokens
            
            included_manifest.append({
                "path": rel_path,
                "tokens": block_tokens,
                "reason": f"Rank score: {item['score']:.2f}"
            })
        else:
            lines = content.splitlines()
            truncated_lines = []
            trunc_marker = "\n[... truncated remaining content ...]"
            
            for line in lines:
                candidate = "\n".join(truncated_lines + [line]) + trunc_marker
                if count_tokens(candidate) <= available_content_budget:
                    truncated_lines.append(line)
                else:
                    break
            
            if truncated_lines:
                final_content = "\n".join(truncated_lines) + trunc_marker
                included_files.append(item)
                block_text = f"{file_header}{final_content}{file_footer}"
                file_contents.append(block_text)
                block_tokens = count_tokens(block_text)
                current_tokens += block_tokens

                included_manifest.append({
                    "path": rel_path,
                    "tokens": block_tokens,
                    "reason": f"Head truncated to fit remaining budget (score: {item['score']:.2f})"
                })
            else:
                excluded_manifest.append({
                    "path": rel_path,
                    "reason": "File excluded: Insufficient remaining budget for content"
                })

    tree_str = format_tree(included_files) if included_files else ""
    final_output = header + tree_str + "".join(file_contents)
    total_used = count_tokens(final_output)

    manifest_json = {
        "budget": budget,
        "used": total_used,
        "included": included_manifest,
        "excluded": excluded_manifest
    }

    return final_output, manifest_json

def main():
    parser = argparse.ArgumentParser(description="ctxpack CLI context generator")
    parser.add_argument("--path", required=True, help="Path to the directory to scan")
    parser.add_argument("--task", required=True, help="Task description")
    parser.add_argument("--budget", required=True, type=int, help="Token budget limit")
    parser.add_argument("--out", required=False, help="Output file path")
    parser.add_argument("--manifest", required=False, help="Manifest output path")

    args = parser.parse_args()

    if not os.path.exists(args.path) or not os.path.isdir(args.path):
        sys.stderr.write(f"Error: Path '{args.path}' does not exist or is not a directory.\n")
        sys.exit(2)

    if args.budget <= 0:
        sys.stderr.write("Error: Budget must be greater than 0.\n")
        sys.exit(1)

    task_keywords = get_task_keywords(args.task)
    scored_files, excluded_files = scan_repository(args.path, task_keywords)
    
    output_str, manifest_data = pack_context(args.path, args.task, args.budget, scored_files, excluded_files)

    if args.out:
        with open(args.out, 'w', encoding='utf-8') as f:
            f.write(output_str)
    else:
        sys.stdout.write(output_str)

    if args.manifest:
        with open(args.manifest, 'w', encoding='utf-8') as f:
            json.dump(manifest_data, f, indent=2)
    else:
        sys.stderr.write(f"Packed {len(manifest_data['included'])} files into {manifest_data['used']}/{manifest_data['budget']} tokens.\n")

    sys.exit(0)

if __name__ == "__main__":
    main()