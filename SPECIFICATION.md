# PHMS Specification 0.1.0

**Status:** Draft  
**Specification identifier:** PHMS  
**Manifest filename:** `PROJECT_HUB.md`  
**Normative language:** The words MUST, MUST NOT, SHOULD, SHOULD NOT, and MAY are to be interpreted as requirements.

## 1. Scope

PHMS defines a portable convention for organizing project documentation in Git repositories. It specifies a project manifest, document metadata, known document types, and structured data conventions.

PHMS does not define a project-management methodology, task tracker, UI framework, hosting service, or Git provider API. A consumer may integrate those systems, but they are outside the core format.

## 2. Repository discovery

A PHMS project MUST contain a UTF-8 Markdown file named `PROJECT_HUB.md` at the repository root. A consumer MAY support an explicitly configured alternate location, but MUST NOT silently guess.

The manifest MUST begin with YAML frontmatter delimited by a line containing exactly `---`. The first frontmatter block is machine-readable YAML. The remainder is optional human-readable Markdown and MUST NOT be treated as configuration.

## 3. Manifest format

The manifest MUST include:

- `phms_version`: PHMS version string, currently `0.1`.
- `project.id`: stable project identifier.
- `project.name`: human-readable project name.
- `project.description`: short summary.
- `project.status`: one of `planned`, `active`, `paused`, `completed`, or `archived`.
- `documents`: array registering project documents.

Each document entry MUST have a unique `id`, a `type`, a `title`, and a `path`. The path MUST be repository-relative, use forward slashes, and identify a Markdown file. It MUST NOT be absolute, contain a `..` segment, or escape the repository root after normalization.

Document IDs MUST be unique within the manifest. Paths SHOULD be unique. A consumer MUST reject duplicate IDs and SHOULD report duplicate paths.

Optional project fields include `repository`, `default_branch`, `website`, `owner`, `tags`, and `created_at`. When present, `repository` and `website` MUST be absolute HTTPS URLs. Consumers MUST treat URLs as untrusted input and MUST NOT fetch arbitrary schemes.

Optional document fields include `section`, `description`, and `required`. Unknown fields SHOULD be preserved by tools that rewrite manifests.

## 4. Document frontmatter

Registered documents SHOULD begin with YAML frontmatter:

```yaml
---
phms_version: "0.1"
type: "prd"
title: "Product Requirements"
status: "draft"
updated_at: "2026-12-31"
---
```

The `type` SHOULD match the corresponding manifest entry. The manifest remains authoritative for discovery and navigation; a mismatch MUST be reported as a validation warning or error according to consumer policy.

Documents MAY omit frontmatter when they are ordinary Markdown notes. In that case the manifest entry still provides their type and title.

## 5. Document types

PHMS 0.1 defines these initial types:

| Type | Purpose |
|---|---|
| `prd` | Product requirements and acceptance criteria |
| `strategy` | Product or business strategy |
| `roadmap` | Planned phases and outcomes |
| `milestones` | Delivery checkpoints and exit criteria |
| `architecture` | Technical architecture and design decisions |
| `security` | Security requirements and controls |
| `data-model` | Entities, relationships, and data constraints |
| `ux` | User experience flows and interaction requirements |
| `api` | API contracts and integration details |
| `operations` | Operational procedures and runbooks |
| `testing` | Test strategy and quality requirements |
| `changelog` | Human-readable change history |
| `custom` | Any other document type |

Consumers MUST support safe generic Markdown rendering for every type. They MAY provide specialized renderers for recognized types. Unknown types MUST NOT cause a project to fail to load.

## 6. Structured data blocks

Markdown prose is for people. Software MUST NOT infer machine state from headings, prose, checkboxes, or wording.

When a renderer needs structured data, authors SHOULD provide a fenced YAML block with a PHMS type marker:

```yaml phms:roadmap
phms_version: "0.1"
phases:
  - id: "foundation"
    title: "Foundation"
    status: "in_progress"
    start_date: "2026-12-01"
    target_date: "2027-01-31"
    outcomes:
      - "Project structure is agreed"
```

The info string MUST be exactly `yaml phms:<type>` for a PHMS structured block. A document MAY contain prose and multiple structured blocks. A consumer SHOULD use the first valid block for a given structured type and MUST report duplicates rather than silently merging them. This draft defines `phms:roadmap` and `phms:milestones` blocks. Other types may be added in later versions.

Structured blocks MUST be parsed as data only. Consumers MUST reject explicit YAML tags, anchors, aliases, and duplicate mapping keys. Consumers MUST apply documented size and nesting limits before or during parsing. Safe parsing MUST NOT construct application-specific objects.

### 6.1 Roadmap block

A roadmap block contains `phms_version` and a `phases` array. Each phase MUST have `id`, `title`, and `status`. Allowed status values are `planned`, `in_progress`, `completed`, and `cancelled`. Optional fields are `description`, `start_date`, `target_date`, `owner`, `outcomes`, and `dependencies`. Phase IDs MUST be unique within the block.

Dates MUST use ISO 8601 calendar date form (`YYYY-MM-DD`). A phase's dates are planning targets, not proof of completion.

### 6.2 Milestones block

A milestones block contains `phms_version` and a `milestones` array. Each milestone MUST have `id`, `title`, and `status`. Allowed status values are `planned`, `in_progress`, `completed`, and `blocked`. Optional fields are `target_date`, `description`, `owner`, `goal`, `deliverables`, and `exit_criteria`.

Optional milestone date fields are:
- `start_date`: planned start date for the milestone.
- `target_date`: planned target or due date for the milestone.
- `completed_at`: actual calendar date on which the milestone was completed.

All milestone dates MUST use ISO 8601 calendar date form (`YYYY-MM-DD`). `start_date` and `target_date` describe the plan; they MUST NOT be treated as evidence that work started or finished. `completed_at` records an actual completion date and MUST only be present when the milestone status is `completed`. When the status is completed but the actual date is unknown, `completed_at` MAY be omitted. Consumers MUST NOT infer it from `target_date`, the current date, commit timestamps, or milestone ordering.

Each exit criterion MUST be an object with `id`, `description`, and `status`; criterion status is `pending`, `met`, or `not_met`. A criterion ID MUST be unique within its milestone. Milestone IDs MUST be unique within the block. A milestone MUST NOT be automatically marked completed merely because its target date has passed.

These fields describe the current milestone record, not a history of status changes. PHMS does not define a milestone event log or status-transition history.

The normative JSON Schemas are `schema/roadmap-block.schema.json` and `schema/milestones-block.schema.json`. Consumers SHOULD validate structured blocks against the matching schema after safe YAML parsing. JSON Schema validation does not replace duplicate-ID checks, duplicate-key rejection, YAML resource limits, or validation of the Markdown fence info string.

## 7. Markdown compatibility and safety

Documents MUST be valid UTF-8. Consumers SHOULD support CommonMark. Consumers MAY support widely used GitHub Flavored Markdown features.

Consumers MUST NOT execute MDX, JavaScript, scripts, shell commands, or other embedded code. Raw HTML SHOULD be disabled or sanitized with a restrictive allowlist. Links and images MUST be validated; consumers SHOULD block dangerous schemes such as `javascript:`, `data:`, and `file:`.

Consumers MUST prevent path traversal and MUST resolve document paths within the selected repository and revision. They SHOULD impose file-size, YAML-size, and nesting limits.

## 8. Validation

A conforming consumer MUST validate the manifest's required fields, field types, enums, duplicate document IDs, and document paths. It SHOULD validate document frontmatter and structured blocks where present.

A missing registered file MUST be reported clearly. A consumer MUST NOT silently substitute a similarly named file. Validation errors SHOULD identify the file and field or block involved.

The JSON Schema in `schema/project-hub.schema.json` validates the manifest frontmatter object. It does not validate Markdown body content or the existence of repository files.

## 9. Integrations and source of truth

A manifest MAY declare integration metadata such as a GitHub repository or project board reference. Integration metadata is descriptive only. Credentials MUST be supplied through the consuming application's secure connection mechanism and MUST NOT be committed to the repository.

Project documentation remains in the repository. If a project uses GitHub Issues or another tracker for executable tasks, the tracker should remain the source of truth for task state rather than duplicating task records in Markdown.

## 10. Version compatibility

A consumer MUST read `phms_version` and SHOULD reject unsupported major versions. During 0.x, minor versions may introduce breaking changes. Consumers SHOULD preserve unknown optional fields when editing manifests.

## 11. Conformance

A **PHMS project** has a valid root manifest and registered Markdown documents. A **PHMS consumer** follows discovery, validation, path-safety, and rendering requirements in this specification. A consumer may support only a subset of specialized renderers, but it must preserve generic Markdown access.

## 12. Open draft areas

The following are intentionally not standardized in 0.1: task synchronization, permissions, dependencies across repositories, custom renderer plugins, localization, binary assets, and release automation. These should be considered through proposals rather than improvised incompatible conventions.
