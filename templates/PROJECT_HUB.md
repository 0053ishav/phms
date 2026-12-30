---
phms_version: "0.1"
project:
  id: "example-project"
  name: "Example Project"
  description: "A short description of what this project does."
  status: "planned"
  repository: "https://github.com/owner/repository"
  default_branch: "main"
  tags:
    - "example"
documents:
  - id: "prd"
    type: "prd"
    title: "Product Requirements"
    path: "docs/PRD.md"
    section: "Product"
    required: true
  - id: "roadmap"
    type: "roadmap"
    title: "Roadmap"
    path: "docs/ROADMAP.md"
    section: "Planning"
  - id: "milestones"
    type: "milestones"
    title: "Milestones"
    path: "docs/MILESTONES.md"
    section: "Planning"
  - id: "architecture"
    type: "architecture"
    title: "Technical Architecture"
    path: "docs/TECHNICAL_ARCHITECTURE.md"
    section: "Engineering"
---

# Example Project

Optional human-readable introduction. Consumers must not treat this body as manifest configuration.
