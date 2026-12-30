#!/usr/bin/env python3
"""Validate a PHMS 0.1 project repository."""
from __future__ import annotations
import argparse, json, re, sys
from pathlib import Path, PurePosixPath
from typing import Any
from urllib.parse import urlparse
import yaml
from jsonschema import Draft202012Validator, FormatChecker
from yaml.events import AliasEvent
from yaml.tokens import AnchorToken, TagToken

MAX_FILE_BYTES = 2 * 1024 * 1024
MAX_YAML_BYTES = 512 * 1024
MAX_NESTING = 50
FENCE_RE = re.compile(r"(?m)^(\x60{3,}|~{3,})([^\r\n]*)\r?\n(.*?)^\1[ \t]*$", re.DOTALL | re.MULTILINE)
FRONTMATTER_RE = re.compile(r"\A---[ \t]*\r?\n(.*?)\r?\n---[ \t]*(?:\r?\n|\Z)", re.DOTALL)

class DuplicateKeyError(yaml.YAMLError):
    pass

class StrictSafeLoader(yaml.SafeLoader):
    def construct_mapping(self, node, deep=False):
        mapping = {}
        for key_node, value_node in node.value:
            key = self.construct_object(key_node, deep=deep)
            try:
                duplicate = key in mapping
            except TypeError as exc:
                raise yaml.constructor.ConstructorError("while constructing a mapping", node.start_mark, "unhashable mapping key", key_node.start_mark) from exc
            if duplicate:
                raise DuplicateKeyError(f"duplicate YAML key {key!r} at line {key_node.start_mark.line + 1}")
            mapping[key] = self.construct_object(value_node, deep=deep)
        return mapping

StrictSafeLoader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, StrictSafeLoader.construct_mapping)

class Reporter:
    def __init__(self):
        self.errors = 0
        self.warnings = 0
    def error(self, where, message):
        self.errors += 1
        print(f"ERROR {where}: {message}")
    def warning(self, where, message):
        self.warnings += 1
        print(f"WARN  {where}: {message}")
    def info(self, message):
        print(message)

def nesting_depth(value, depth=0):
    if isinstance(value, dict):
        return max([depth] + [nesting_depth(k, depth + 1) for k in value] + [nesting_depth(v, depth + 1) for v in value.values()])
    if isinstance(value, list):
        return max([depth] + [nesting_depth(v, depth + 1) for v in value])
    return depth

def load_yaml(text, where, reporter):
    if len(text.encode("utf-8")) > MAX_YAML_BYTES:
        reporter.error(where, f"YAML exceeds {MAX_YAML_BYTES} bytes")
        return None
    try:
        for token in yaml.scan(text, Loader=StrictSafeLoader):
            if isinstance(token, (AnchorToken, TagToken)):
                reporter.error(where, "YAML anchors and explicit tags are not permitted")
                return None
        if any(isinstance(event, AliasEvent) for event in yaml.parse(text, Loader=StrictSafeLoader)):
            reporter.error(where, "YAML aliases are not permitted")
            return None
        value = yaml.load(text, Loader=StrictSafeLoader)
    except (yaml.YAMLError, UnicodeError, ValueError) as exc:
        reporter.error(where, f"invalid or unsafe YAML: {exc}")
        return None
    if value is None:
        reporter.error(where, "YAML document is empty")
        return None
    if nesting_depth(value) > MAX_NESTING:
        reporter.error(where, f"YAML nesting exceeds {MAX_NESTING} levels")
        return None
    return value

def read_text(path, where, reporter):
    try:
        if path.stat().st_size > MAX_FILE_BYTES:
            reporter.error(where, f"file exceeds {MAX_FILE_BYTES} bytes")
            return None
        return path.read_text(encoding="utf-8")
    except FileNotFoundError:
        reporter.error(where, "file does not exist")
    except UnicodeDecodeError as exc:
        reporter.error(where, f"file is not valid UTF-8: {exc}")
    except OSError as exc:
        reporter.error(where, f"cannot read file: {exc}")
    return None

def frontmatter(text, where, reporter, required):
    match = FRONTMATTER_RE.match(text)
    if not match:
        if required:
            reporter.error(where, "missing YAML frontmatter (expected opening and closing --- lines)")
        return None
    return load_yaml(match.group(1), where + " frontmatter", reporter)

def validate_schema(instance, schema_path, where, reporter):
    try:
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(schema)
        validator = Draft202012Validator(schema, format_checker=FormatChecker())
        failures = sorted(validator.iter_errors(instance), key=lambda e: list(map(str, e.absolute_path)))
        for failure in failures:
            location = ".".join(str(part) for part in failure.absolute_path) or "<root>"
            reporter.error(where, f"{location}: {failure.message}")
    except (OSError, ValueError) as exc:
        reporter.error(str(schema_path), f"cannot load valid JSON Schema: {exc}")

def safe_document_path(root, raw, where, reporter):
    if not isinstance(raw, str) or not raw:
        reporter.error(where, "path must be a non-empty string")
        return None
    if "\\" in raw:
        reporter.error(where, "path must use forward slashes")
        return None
    posix = PurePosixPath(raw)
    if posix.is_absolute() or any(part in ("", ".", "..") for part in raw.split("/")):
        reporter.error(where, "path must be normalized and contain no . or .. segments")
        return None
    if posix.suffix.lower() != ".md":
        reporter.error(where, "registered document path must end in .md")
        return None
    candidate = root.joinpath(*posix.parts)
    try:
        resolved_root = root.resolve(strict=True)
        resolved = candidate.resolve(strict=False)
        if not resolved.is_relative_to(resolved_root):
            reporter.error(where, "path resolves outside the repository root")
            return None
        current = root
        for part in posix.parts:
            current = current / part
            if current.is_symlink():
                reporter.error(where, "symlink paths are not permitted")
                return None
    except OSError as exc:
        reporter.error(where, f"cannot resolve path: {exc}")
        return None
    return candidate

def validate_unique_ids(items, field, where, reporter):
    if not isinstance(items, list):
        return
    seen = set()
    for index, item in enumerate(items):
        if isinstance(item, dict) and isinstance(item.get("id"), str):
            identifier = item["id"]
            if identifier in seen:
                reporter.error(f"{where}[{index}]", f"duplicate {field} id {identifier!r}")
            seen.add(identifier)

def validate_structured_blocks(text, doc_type, where, schema_dir, reporter):
    specs = {
        "roadmap": ("yaml phms:roadmap", "roadmap-block.schema.json", "phases"),
        "milestones": ("yaml phms:milestones", "milestones-block.schema.json", "milestones"),
    }
    for kind, (info, schema_name, collection) in specs.items():
        matches = [m.group(3) for m in FENCE_RE.finditer(text) if m.group(2).strip() == info]
        if len(matches) > 1:
            reporter.error(where, f"duplicate {kind} structured blocks found ({len(matches)})")
        for index, body in enumerate(matches, 1):
            block_where = f"{where} {kind} block #{index}"
            data = load_yaml(body, block_where, reporter)
            if data is None:
                continue
            validate_schema(data, schema_dir / schema_name, block_where, reporter)
            if isinstance(data, dict):
                validate_unique_ids(data.get(collection), "phase" if kind == "roadmap" else "milestone", block_where, reporter)
                if kind == "milestones" and isinstance(data.get("milestones"), list):
                    for mi, milestone in enumerate(data["milestones"]):
                        if isinstance(milestone, dict):
                            validate_unique_ids(milestone.get("exit_criteria"), "exit criterion", f"{block_where}.milestones[{mi}]", reporter)
        if matches and doc_type not in ("roadmap", "milestones"):
            reporter.warning(where, f"contains {info} block but manifest type is {doc_type!r}")

def validate_project(root, schema_dir, reporter):
    manifest_text = read_text(root / "PROJECT_HUB.md", "PROJECT_HUB.md", reporter)
    if manifest_text is None:
        return
    manifest = frontmatter(manifest_text, "PROJECT_HUB.md", reporter, True)
    if manifest is None:
        return
    if not isinstance(manifest, dict):
        reporter.error("PROJECT_HUB.md frontmatter", "manifest must be a YAML mapping")
        return
    validate_schema(manifest, schema_dir / "project-hub.schema.json", "PROJECT_HUB.md", reporter)
    project = manifest.get("project")
    if isinstance(project, dict):
        for field in ("repository", "website"):
            value = project.get(field)
            if value:
                parsed = urlparse(value) if isinstance(value, str) else None
                if not parsed or parsed.scheme != "https" or not parsed.netloc:
                    reporter.error(f"PROJECT_HUB.md project.{field}", "only HTTPS URLs are permitted")
    documents = manifest.get("documents")
    if not isinstance(documents, list):
        return
    validate_unique_ids(documents, "document", "PROJECT_HUB.md documents", reporter)
    seen_paths = set()
    for index, document in enumerate(documents):
        where = f"PROJECT_HUB.md documents[{index}]"
        if not isinstance(document, dict):
            continue
        raw_path = document.get("path")
        if isinstance(raw_path, str):
            if raw_path in seen_paths:
                reporter.warning(where, f"duplicate registered path {raw_path!r}")
            seen_paths.add(raw_path)
        path = safe_document_path(root, raw_path, where, reporter)
        if path is None:
            continue
        if not path.exists():
            if document.get("required", True):
                reporter.error(str(raw_path), "required registered document is missing")
            else:
                reporter.warning(str(raw_path), "optional registered document is missing")
            continue
        if not path.is_file():
            reporter.error(str(raw_path), "registered path is not a regular file")
            continue
        content = read_text(path, str(raw_path), reporter)
        if content is None:
            continue
        metadata = frontmatter(content, str(raw_path), reporter, False)
        if metadata is not None:
            if not isinstance(metadata, dict):
                reporter.error(str(raw_path) + " frontmatter", "document frontmatter must be a YAML mapping")
            else:
                validate_schema(metadata, schema_dir / "document-frontmatter.schema.json", str(raw_path) + " frontmatter", reporter)
                if metadata.get("type") and metadata.get("type") != document.get("type"):
                    reporter.warning(str(raw_path), "frontmatter type does not match manifest document type")
        validate_structured_blocks(content, str(document.get("type", "")), str(raw_path), schema_dir, reporter)

def main():
    parser = argparse.ArgumentParser(description="Validate a PHMS 0.1 project repository.")
    parser.add_argument("project_dir", nargs="?", default=".", help="project repository root (default: current directory)")
    parser.add_argument("--schema-dir", help="directory containing PHMS JSON Schemas")
    args = parser.parse_args()
    root = Path(args.project_dir).expanduser().resolve()
    schema_dir = Path(args.schema_dir).expanduser().resolve() if args.schema_dir else Path(__file__).resolve().parent.parent / "schema"
    reporter = Reporter()
    if not root.is_dir():
        reporter.error(str(root), "project directory does not exist or is not a directory")
    elif not (schema_dir / "project-hub.schema.json").is_file():
        reporter.error(str(schema_dir), "PHMS schemas not found; pass --schema-dir")
    else:
        reporter.info(f"Validating PHMS project: {root}")
        validate_project(root, schema_dir, reporter)
    reporter.info(f"\nResult: {reporter.errors} error(s), {reporter.warnings} warning(s)")
    if reporter.errors:
        return 1
    reporter.info("PHMS validation passed.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
