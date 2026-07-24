# Specification: ctxpack

## 1. Overview & Goal
`ctxpack` is a zero-dependency Python CLI tool that recursively scans a code repository, scores files based on task relevance, and outputs a context bundle fitting strictly within a specified token budget.

## 2. CLI Contract & Exit Codes
Command:
`ctxpack --path <folder> --task "<task description>" --budget <int> [--out <file>] [--manifest <file>]`

Exit Codes:
- `0`: Success
- `1`: Invalid arguments / Invalid flag values
- `2`: Path not found or unreadable

## 3. Token Counting Rule
Exact mathematical token count formula:
`tokens = math.ceil(len(text) / 4)`
Budget applies strictly to the entire complete output (including headers, markdown wrappers, and tree diagrams).

## 4. Ranking Strategy
Files are ranked using a hybrid scoring model based on Python Standard Library only:
1. **Filename Match (High Weight):** Exact or partial match with words in `--task`.
2. **TF-IDF / Keyword Overlap (Medium Weight):** Frequency of task keywords in text files (ignoring common stopwords).
3. **Directory Depth (Tie Breaker):** Shallow files preferred over deeply nested files.

## 5. Noise Detection & Exclusion
Automatic noise detection rules:
- Hidden folders (`.git`, `.vscode`, etc.)
- Dependencies (`node_modules`, `venv`, `__pycache__`)
- Build/Lock files (`package-lock.json`, `poetry.lock`, `dist/`)
- Non-text/binary files detected using UTF-8 decoding checks.

## 6. Truncation Policy
If a high-ranked file exceeds remaining budget:
- Head truncation is applied: include as many top lines as fit within budget, append a snippet truncation marker `[... truncated remaining content ...]`.
- If remaining budget < 100 tokens, skip truncation and exclude file.

## 7. Definition of Done
- All mandatory requirements 1-7 pass without third-party libraries.
- Pass error handling and edge cases (binary files, small budgets, single massive file).
- Output is 100% deterministic (same input produces byte-identical output).