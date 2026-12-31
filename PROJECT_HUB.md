---
phms_version: "0.1"
project:
  id: "phms"
  name: "Project Hub Markdown Standard"
  description: "An open, repository-friendly convention for describing projects with Markdown and structured metadata."
  status: "active"
  repository: "https://github.com/0053ishav/phms"
  default_branch: "main"
  tags:
    - "specification"
    - "markdown"
    - "yaml"
    - "project-documentation"
documents:
  - id: "overview"
    type: "custom"
    title: "PHMS Overview"
    path: "README.md"
    section: "Overview"
    required: true
  - id: "specification"
    type: "custom"
    title: "PHMS Specification"
    path: "SPECIFICATION.md"
    section: "Specification"
    required: true
  - id: "validation"
    type: "testing"
    title: "Validation Guide"
    path: "VALIDATION.md"
    section: "Tooling"
    required: true
  - id: "commands"
    type: "operations"
    title: "Developer Commands"
    path: "COMMANDS.md"
    section: "Tooling"
    required: true
  - id: "contributing"
    type: "custom"
    title: "Contributing Guide"
    path: "CONTRIBUTING.md"
    section: "Contributing"
    required: true
  - id: "changelog"
    type: "changelog"
    title: "Changelog"
    path: "CHANGELOG.md"
    section: "Releases"
    required: true
---

# Project Hub Markdown Standard

The PHMS specification repository and its implementation resources.

This manifest registers the repository's primary documentation for PHMS-compatible consumers such as Project Hub.
