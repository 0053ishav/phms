---
phms_version: "0.1"
type: "milestones"
title: "Delivery Milestones"
status: "draft"
updated_at: "2026-12-31"
---

# Delivery Milestones

Milestones represent meaningful checkpoints. Define completion through verifiable exit criteria, not dates alone.

## Milestone data

```yaml phms:milestones
phms_version: "0.1"
milestones:
  - id: "mvp"
    title: "MVP ready"
    status: "planned"
    start_date: "2027-02-01"
    target_date: "2027-02-28"
    description: "The first usable release meets the agreed product scope."
    exit_criteria:
      - id: "mvp-001"
        description: "Critical user journey passes acceptance testing."
        status: "pending"
      - id: "mvp-002"
        description: "Release and rollback procedures are documented."
        status: "pending"
```

`start_date` and `target_date` are planned dates. When a milestone is completed, add `completed_at` with the actual completion date if it is known. Do not use a target date as a substitute for the actual completion date.

## Milestone notes

Add context, risks, dependencies, and decisions here. Update the structured block when milestone status or criteria change.
