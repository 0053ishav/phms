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
| `custom` | Any other document type |

Consumers MUST support safe generic Markdown rendering for every type. They MAY provide specialized renderers for recognized types. Unknown types MUST NOT cause a project to fail to load.

### 5.1 Changelog standard

A PHMS project that maintains a user-facing or maintainer-facing release history SHOULD keep it in a root-level `CHANGELOG.md`. The root path is fixed by convention: a changelog MUST NOT be registered in `PROJECT_HUB.md`, and consumers MUST NOT support manifest-defined alternate changelog paths. PHMS does not require every project to publish releases or maintain a changelog.

The PHMS changelog convention is based on [Keep a Changelog 1.1.0](https://keepachangelog.com/en/1.1.0/) and [Semantic Versioning 2.0.0](https://semver.org/spec/v2.0.0.html), with the requirements below. The file MUST be UTF-8 Markdown and MUST remain a human-maintained project record. Release automation MAY extract a version section, but MUST NOT replace the version-controlled changelog with generated PR summaries.

#### 5.1.1 Document structure

A conforming PHMS changelog MUST:

- Use the exact filename `CHANGELOG.md` at the repository root. The path MUST NOT be overridden through `PROJECT_HUB.md` or any other project manifest.
- Start with a level-one heading named `Changelog`.
- Provide a short explanation that the file records notable changes.
- Place an `[Unreleased]` section before all released versions when unreleased changes are being tracked.
- List released versions in descending version order (newest first).
- Use one level-two heading per release, formatted as `## [MAJOR.MINOR.PATCH] - YYYY-MM-DD`. The date MUST be the release date, not the date the entry was drafted.
- Use the literal `Unreleased` label for unreleased work; do not assign a version number or release date until the release is made.

A version heading MUST use the same version as its Git tag without the leading `v`. For example, tag `v1.2.3` corresponds to heading `## [1.2.3] - 2027-01-01`. Projects MAY link version headings to compare URLs, but the visible heading MUST retain this form.

Pre-release identifiers MAY be appended according to SemVer, for example `## [1.2.3-rc.1] - 2027-01-01`. Build metadata MAY be used in tags but SHOULD NOT be used to distinguish changelog sections.

#### 5.1.2 Change categories

Entries SHOULD be grouped under these level-three headings, in this order when present:

1. `Added` — new user-visible features, capabilities, or supported interfaces.
2. `Changed` — changes to existing behavior, workflows, defaults, or interfaces that are not fixes.
3. `Deprecated` — features or interfaces that remain available but are scheduled for removal.
4. `Removed` — features, interfaces, or behavior removed in this release.
5. `Fixed` — bug fixes and corrections.
6. `Security` — security fixes, hardening, and vulnerability-related changes.

A project MAY add clearly named categories when the standard categories do not fit (for example, `Performance`, `Developer Experience`, or `Infrastructure`). Projects SHOULD prefer the standard categories for interoperability and MUST NOT use a category heading that misrepresents an entry.

#### 5.1.3 Entry requirements

Each entry MUST:

- Describe the outcome or behavior change, not merely repeat a commit message.
- Be understandable without reading the corresponding pull request.
- Be concise and use one bullet per independently meaningful change.
- Avoid confidential information, credentials, private URLs, and exploitable vulnerability details.
- Be placed under the category that best describes its primary effect.

Entries SHOULD mention affected components or users when that context is useful. Breaking changes MUST be clearly identified, preferably with a `**Breaking:**` prefix, and MUST explain the migration or remediation required. A security entry SHOULD describe impact and remediation without publishing exploit instructions; embargoed issues MUST NOT be disclosed before coordinated publication.

Purely internal changes MAY be omitted when they do not materially affect users, operators, contributors, compatibility, security, or the ability to build and maintain the project. Dependency updates SHOULD be recorded when they change supported behavior, security posture, compatibility, or deployment requirements.

#### 5.1.4 Unreleased changes and release preparation

Contributors SHOULD add entries to `[Unreleased]` in the same pull request as the change. Entries SHOULD be written for the eventual reader, not as a chronological development log.

When releasing a version, maintainers MUST:

1. Review and edit the `[Unreleased]` entries for accuracy and clarity.
2. Move those entries under a new version heading with the actual release date.
3. Create a fresh `[Unreleased]` section above the released version.
4. Ensure the version heading matches the release tag (without its `v` prefix).
5. Ensure the release notes published by automation use the corresponding section from `CHANGELOG.md`, when that automation is configured to publish changelog content.

A release MUST NOT be published from a changelog section that is missing or empty. Automation SHOULD fail closed rather than generate substitute notes from commits, pull request titles, or labels.

#### 5.1.5 Example

```markdown
# Changelog

All notable changes to this project are documented in this file.

## [Unreleased]

### Added
- Add an export option for project reports.

### Fixed
- Preserve the selected filter when returning to the project list.

## [1.2.0] - 2027-01-01

### Added
- Add project report exports in CSV format.

### Changed
- Make report date ranges use the project's configured timezone.

### Fixed
- Correct totals when a report contains archived items.

## [1.1.1] - 2026-12-15

### Fixed
- Prevent duplicate report rows after refreshing the page.
```

#### 5.1.6 Validation and compatibility

A PHMS validator MAY provide optional changelog linting. When implemented, it SHOULD check heading syntax, version order, ISO 8601 release dates, duplicate version headings, category names, and the presence of content in released sections. A validator MUST NOT require projects to maintain a changelog unless their manifest or project policy declares one required.

Changelog validation MUST treat the file as Markdown text. It MUST NOT execute embedded HTML, MDX, scripts, or code fences. Consumers MUST render it using the same Markdown safety rules as other PHMS documents.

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
