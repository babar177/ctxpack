# Guidelines for Claude Code in ctxpack

- **Zero-Dependency Policy**: Only use standard library modules (`sys`, `os`, `argparse`, `math`, `re`, `json`).
- **Token Rule**: Strictly use `math.ceil(len(text) / 4)` for token estimation.
- **Spec First**: Always align changes with `SPEC.md`.