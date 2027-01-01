# Changelog

All notable changes to PHMS are recorded here. This file follows the PHMS changelog convention in [SPECIFICATION.md](SPECIFICATION.md#51-changelog-standard), based on Keep a Changelog and Semantic Versioning.

## [Unreleased]

### Changed

- Make the root `CHANGELOG.md` path a fixed convention and prohibit registering changelogs in `PROJECT_HUB.md`.
- Clarify root-level manifest and changelog discovery in the README.

### Added

- Optional milestone `start_date` and actual `completed_at` fields, clarifying planned dates versus verified completion dates.
- Schema and validator regression coverage for milestone date formats and completion-date status rules.

## [0.1.0] — 2026-12-31

### Added

- Initial PHMS specification and root manifest convention.
- Manifest JSON Schema and common document frontmatter schema.
- Templates for project manifests, PRDs, roadmaps, milestones, and architecture.
- Sample project demonstrating registered documents and structured roadmap/milestone blocks.
- Initial safety, validation, and compatibility requirements.
- JSON Schemas for structured roadmap and milestone blocks.
- Normative milestone exit-criterion objects with explicit pending/met/not_met states.
- Python command-line validator for manifest, document frontmatter, safe paths, and roadmap/milestone structured data.
- Validator usage documentation, dependency pins, and a GitHub Actions workflow for the sample project.
- Expanded validator regression suite covering missing and malformed manifests, YAML resource limits and unsafe features, absolute/traversal/backslash/symlink paths, invalid milestone states, duplicate milestone and exit-criterion IDs, and inert handling of HTML-containing Markdown.
- CI execution of the validator unit-test suite.
- Clarified normative HTTPS-only URL requirements and strict YAML rejection requirements.
- Reusable GitHub Actions workflow for projects to validate their own PHMS documents on pull requests and pushes.
- Consumer workflow template and documentation for pinning the PHMS validator version.
- Tag-triggered release validation workflow that checks the changelog version, runs the test suite, and validates the sample project.
