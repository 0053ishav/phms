---
phms_version: "0.1"
type: "milestones"
title: "Sample Inventory — Milestones"
status: "draft"
updated_at: "2026-12-31"
---

# Sample Inventory — Milestones

```yaml phms:milestones
phms_version: "0.1"
milestones:
  - id: "inventory-alpha"
    title: "Inventory alpha"
    status: "in_progress"
    target_date: "2027-01-31"
    exit_criteria:
      - id: "alpha-crud"
        description: "Create, read, update, and delete item flows work."
        status: "pending"
      - id: "alpha-validation"
        description: "Invalid item quantities are rejected."
        status: "pending"
```
