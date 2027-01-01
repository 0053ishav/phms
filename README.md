# PHMS — Project Hub Markdown Standard

**PHMS** is an open, repository-friendly convention for describing software and business projects with Markdown and structured metadata.

It separates project documentation from the tools that display or process it. A PHMS-compatible repository can be consumed by Project Hub or another implementation without depending on a particular website.

> Status: **Draft 0.1.0**. This version is intended for experimentation and feedback; breaking changes are possible before 1.0.

## Goals

- Keep project documentation human-readable and Git-friendly.
- Make project identity and document discovery machine-readable.
- Support multiple documents and document types in one project.
- Use Markdown for narrative and YAML for data that software must reliably interpret.
- Allow tools to render known document types while preserving unknown documents as ordinary Markdown.
- Keep project repositories as the source of truth.

## Quick start

1. Copy [the project manifest template](templates/PROJECT_HUB.md) to the root of your repository as `PROJECT_HUB.md`.
2. Register your documents in its `documents` list using repository-relative paths.
3. Add PHMS frontmatter to documents where a typed document is useful.
4. Use the templates for [PRDs](templates/PRD.md), [roadmaps](templates/ROADMAP.md), [milestones](templates/MILESTONES.md), and [architecture](templates/ARCHITECTURE.md).
5. Optionally maintain a root-level `CHANGELOG.md` for notable changes. It follows the fixed PHMS changelog convention and is discovered automatically; do not register it in `PROJECT_HUB.md`.
6. Run the validator:

   ```bash
   python -m pip install -r requirements.txt
   python tools/validate_phms.py /path/to/your-project
   ```

For automatic validation on every pull request and push to your default branch, add the [reusable GitHub Actions workflow](templates/github-actions/phms-validation.yml) to your project at `.github/workflows/phms-validation.yml`. See [VALIDATION.md](VALIDATION.md) for setup details.

See [the sample project](examples/sample-project/PROJECT_HUB.md) for a complete example, [CHANGELOG.md](CHANGELOG.md) for PHMS's own version history, and [VALIDATION.md](VALIDATION.md) for validator options and checks.

## Repository layout

A compatible project can use any directory structure. PHMS does not require projects to move existing files. PHMS defines two root-level discovery conventions: the required `PROJECT_HUB.md` manifest and the optional `CHANGELOG.md` release history. The changelog path is fixed and MUST NOT be registered or overridden in the manifest.

This specification repository is organized as follows:

- `SPECIFICATION.md` — normative format rules.
- `schema/` — machine-readable JSON Schemas for manifests, document frontmatter, roadmap blocks, and milestone blocks.
- `templates/` — starter documents and a reusable GitHub Actions caller workflow.
- `examples/` — complete sample project.
- `tools/validate_phms.py` — reusable PHMS 0.1 command-line validator.
- `.github/workflows/reusable-validate.yml` — reusable GitHub Actions workflow for consuming repositories.
- `VALIDATION.md` — validator setup, usage, and validation boundaries.
- `CHANGELOG.md` — version history following the PHMS changelog convention in §5.1 of the specification.

## Core principles

1. **Manifest is the registry.** Consumers discover registered documents from `PROJECT_HUB.md`; the root `CHANGELOG.md` is the sole fixed-path exception and is discovered automatically when present.
2. **Markdown is the content format.** Documents remain readable in GitHub and standard Markdown viewers.
3. **Structured data is explicit.** A renderer must not infer status, dates, ownership, or progress from prose.
4. **Unknown types remain usable.** Consumers should fall back to safe Markdown rendering when a document type is not recognized.
5. **No executable content.** PHMS documents are data, not programs. Consumers must not execute scripts, MDX, or embedded JavaScript.
6. **Credentials stay out of repositories.** Manifests may describe integrations but never contain tokens, passwords, or private keys.

## Versioning

PHMS follows semantic versioning once stable releases begin. During 0.x, minor releases may introduce incompatible changes. A manifest declares the specification version with `phms_version`.

## Contributing

Read [CONTRIBUTING.md](CONTRIBUTING.md) before proposing changes. The format is deliberately conservative: additions should improve interoperability without making ordinary Markdown difficult to write.

## License

The specification and accompanying materials are dedicated to the public domain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). Implementations remain free to choose their own licenses.
