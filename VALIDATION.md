# PHMS Validator

The PHMS validator checks a project repository against the PHMS 0.1 schemas and repository-safety rules.

## Requirements

- Python 3.10+
- Dependencies from `requirements.txt`

## Run

From the PHMS repository:

```bash
python -m pip install -r requirements.txt
python tools/validate_phms.py /path/to/project
```

Run the automated CLI test suite (20 regression tests) from the PHMS repository root:

```bash
python -m unittest discover -s tests -v
```

The test suite uses Python's standard-library `unittest` runner and the dependencies already listed in `requirements.txt`.

Run against the current directory:

```bash
python tools/validate_phms.py .
```

If the validator is copied or installed elsewhere, provide the PHMS schema directory:

```bash
python tools/validate_phms.py /path/to/project --schema-dir /path/to/phms/schema
```

The command exits with status 0 when no errors are found and status 1 when validation errors occur. Warnings do not fail validation.

## Checks performed

- Root `PROJECT_HUB.md` discovery and required YAML frontmatter.
- Manifest and document-frontmatter JSON Schema validation, including date and URI formats.
- HTTPS-only project repository and website URLs (enforced by both schema and CLI).
- Unique document IDs; duplicate registered paths are reported as warnings.
- Repository-relative Markdown paths, normalized path segments, traversal protection, and symlink rejection.
- Required and optional registered-file existence.
- UTF-8 and file-size limits.
- YAML duplicate-key detection; explicit tags, anchors, and aliases are rejected.
- YAML size and nesting-depth limits.\n- Regression coverage for missing/malformed manifests, unsafe YAML features and resource limits, unsafe paths, invalid roadmap/milestone states, duplicate structured IDs, and inert HTML-containing Markdown.
- Automated regression tests for missing manifests, malformed YAML, explicit tags and anchors/aliases, oversized/deep YAML, absolute/traversal/backslash/symlink paths, invalid roadmap/milestone states, duplicate structured IDs, and inert HTML-containing Markdown.
- Roadmap and milestone structured-block schema validation.
- Duplicate structured-block detection and unique phase, milestone, and per-milestone exit-criterion IDs.
- A warning when document frontmatter type disagrees with its manifest type.

## Deliberate boundaries

- A registered document may omit frontmatter; its manifest entry remains authoritative.
- Generic Markdown and unknown document types remain valid.
- The validator does not execute Markdown, HTML, MDX, JavaScript, or embedded code.
- It validates local repository contents only; it does not fetch repository URLs or external links.
- It does not validate GitHub Issues, Projects, or other task-tracker state.
- This is a PHMS 0.1 validator, not a promise of compatibility with future PHMS versions.

## Example output

```text
Validating PHMS project: /workspace/my-project

Result: 0 error(s), 1 warning(s)
PHMS validation passed.
```
