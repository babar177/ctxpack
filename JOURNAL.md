# Hackathon Reflection Journal

### 1. Three Decisions Made & Rejected
1. **Ranking**: Chosen TF Keyword + Filename Matching over TF-IDF/AST parsing to maintain zero external dependencies and fast processing.
2. **Truncation**: Chosen head truncation line-by-line over tail/middle slicing to keep code entry-points and imports intact.
3. **Noise Handling**: Used predefined ignored folders (`.git`, `node_modules`) over dynamic heuristic checks to ensure determinism.

### 2. Hardest Bug Hit
Unterminated string literal syntax error inside string interpolation blocks when handling Windows-based directory paths and line breaks. Fixed by replacing formatting strings with explicit newline concatenation.

### 3. Something AI Got Wrong
Initially, the AI generated a plain-text path array for `--manifest` output instead of structured JSON. We caught it by cross-checking the manifest section in `STUDENT_BRIEF.md` against test run outputs.

### 4. What We Would Do Differently With Two More Hours
Implement full `.gitignore` parsing logic via fnmatch to respect custom git exclusions dynamically.

### 5. Team Contribution
- Complete architecture design, SPEC writing, Python CLI script implementation, testing, and submission documentation.