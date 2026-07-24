# Key Prompts Log

### Prompt 1: Initial Specification Generation
- **Input**: "Generate a SPEC.md for a context bundling tool called ctxpack that uses pure standard library Python."
- **Output**: Provided CLI architecture, deterministic ranking formula, and error handling contract.

### Prompt 2: Core Algorithm
- **Input**: "Write `ctxpack.py` with AST/TF keyword matching, token budget constraints, and noise folder exclusions."
- **Output**: Generates full scanning and context packing logic.

### Prompt 3: Handling Truncation
- **Input**: "How do we handle files that exceed the remaining token budget?"
- **Output**: Implemented line-by-line head truncation with a marker tag instead of discarding entire files.

### Prompt 4: Fixing Syntax & Pathing
- **Input**: "Resolve string literal syntax error in file_footer variable."
- **Output**: Fixed multi-line code string formatting inside wrapper blocks.

### Prompt 5: JSON Manifest Schema Alignment
- **Input**: "Update manifest generation to produce exact JSON schema matching `budget`, `used`, `included`, and `excluded` arrays."
- **Output**: Rewrote manifest engine to export validated JSON logs with human-readable rationale.