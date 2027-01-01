# Contributing to PHMS

Thanks for helping improve PHMS.

## Principles

- Prefer simple conventions that work in ordinary Markdown editors.
- Keep machine-readable fields explicit and small.
- Preserve compatibility where possible.
- Do not make a particular dashboard or framework part of the standard.
- Include examples and update schemas when changing normative structures.

## Proposing a change

1. Open an issue describing the problem and proposed change.
2. Explain whether the change affects manifests, document metadata, structured blocks, or consumer behavior.
3. Include a minimal example.
4. Identify compatibility implications.
5. Update `SPECIFICATION.md`, schemas, templates, examples, and `CHANGELOG.md` as applicable.

## Review checklist

- [ ] The change solves a concrete interoperability problem.
- [ ] The normative wording is unambiguous.
- [ ] Schema and examples agree with the specification.
- [ ] Security and path-safety implications are considered.
- [ ] The `[Unreleased]` section in `CHANGELOG.md` is updated for notable changes.
- [ ] Existing documents can still be rendered safely.

## Versioning

Until PHMS 1.0, breaking changes may be introduced in minor releases. Every released change must be recorded in `CHANGELOG.md`.
