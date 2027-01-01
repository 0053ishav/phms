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

Run the automated unit, CLI, security-regression, and JSON Schema integrity tests from the PHMS repository root:

```bash
python -m unittest discover -s tests -v
```

The test suite uses Python's standard-library `unittest` runner and the dependencies already listed in `requirements.txt`. It checks that every JSON Schema declares and conforms to JSON Schema Draft 2020-12.

Run against the current directory:

```bash
python tools/validate_phms.py .
```

If the validator is copied or installed elsewhere, provide the PHMS schema directory:

```bash
python tools/validate_phms.py /path/to/project --schema-dir /path/to/phms/schema
```

The command exits with status 0 when no errors are found and status 1 when validation errors occur. Warnings do not fail validation.

## Reusable GitHub Actions workflow

Projects can run PHMS validation automatically in their own GitHub Actions runners. This avoids a central service cloning and validating every project.

Copy [the caller workflow template](templates/github-actions/phms-validation.yml) into the consuming repository as `.github/workflows/phms-validation.yml`:

```yaml
name: PHMS validation

on:
  push:
    branches: [main]
  pull_request:
    branches: [main]

jobs:
  validate:
    uses: 0053ishav/phms/.github/workflows/reusable-validate.yml@v0.1.0
```

The reusable workflow:

1. Checks out the consuming project.
2. Checks out the PHMS repository at the selected validator reference.
3. Installs the validator's Python dependencies.
4. Validates the consuming project's manifest and registered documents.

The default validator reference is `v0.1.0`. Pin the workflow call to a released PHMS tag (or, for stricter supply-chain control, a full commit SHA) so validation does not change unexpectedly. Before the first release tag exists, use `@main` temporarily and pass `phms-ref: main`:

```yaml
jobs:
  validate:
    uses: 0053ishav/phms/.github/workflows/reusable-validate.yml@main
    with:
      phms-ref: main
```

Optional inputs:

- `project-path`: path to the PHMS project root inside the consuming repository; defaults to `.`.
- `phms-ref`: tag, branch, or commit used to check out the validator and schemas; defaults to `v0.1.0`.
- `python-version`: Python version used by the validator; defaults to `3.12`.

The reusable workflow requests read-only repository contents permission. It does not need a project-specific secret or a central backend runner. GitHub Actions minutes are consumed by the repository that calls the workflow. Configure that repository's branch protection or ruleset to require the `Validate PHMS project` check if invalid changes must be blocked from merging.

## Checks performed

- Root `PROJECT_HUB.md` discovery and required YAML frontmatter.
- Manifest and document-frontmatter JSON Schema validation, including date and URI formats.
- HTTPS-only project repository and website URLs (enforced by both schema and CLI).
- Unique document IDs; duplicate registered paths are reported as warnings.
- Repository-relative Markdown paths, normalized path segments, traversal protection, and symlink rejection.
- Required and optional registered-file existence.
- UTF-8 and file-size limits.
- YAML duplicate-key detection; explicit tags, anchors, and aliases are rejected.
- Regression tests for missing manifests, malformed YAML, unsafe YAML features, oversized/deep YAML, unsafe paths, invalid roadmap/milestone states, duplicate structured IDs, and inert HTML-containing Markdown.
- JSON Schema integrity tests for all schemas under `schema/`, using Draft 2020-12.
- Roadmap and milestone structured-block schema validation, including optional milestone planned start, target, and actual completion dates.
- Duplicate structured-block detection and unique phase, milestone, and per-milestone exit-criterion IDs.
- Milestone date fields use ISO 8601 calendar dates; an actual completion date is only valid for a completed milestone.
- A warning when document frontmatter type disagrees with its manifest type.

## PHMS repository continuous integration

The PHMS repository's own GitHub Actions workflow runs on pushes to `main`, pull requests targeting `main`, and manual dispatch. The `validate` job tests Python 3.12 and 3.13. Each matrix entry installs the declared dependencies, runs the complete test suite, and validates the sample PHMS project as an integration fixture. The validator's declared minimum remains Python 3.10+, although the CI matrix focuses on the primary runtime and the newer compatibility target.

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
## PHMS release validation

The [release validation workflow](.github/workflows/release.yml) runs whenever a version tag matching `v*` is pushed. It checks out the tagged commit, verifies the tag follows `vMAJOR.MINOR.PATCH` and matches the newest version heading in `CHANGELOG.md`, installs dependencies with Python 3.12, runs the complete test suite, and validates the sample PHMS project.

Push the tag to start validation:

```bash
git tag v0.1.0
git push origin v0.1.0
```

Wait for the **Release validation** workflow to pass before publishing the GitHub Release. GitHub automatically provides source ZIP and TAR.GZ archives; this workflow does not build a separate executable or publish a PyPI package.
