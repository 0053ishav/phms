import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
VALIDATOR = REPO_ROOT / "tools" / "validate_phms.py"
SCHEMA_DIR = REPO_ROOT / "schema"


class ValidatorCliTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.project = Path(self.temp_dir.name) / "project"
        self.project.mkdir()
        (self.project / "docs").mkdir()
        self.write_manifest()
        (self.project / "docs" / "PRD.md").write_text("# Product requirements\n", encoding="utf-8")

    def tearDown(self):
        self.temp_dir.cleanup()

    def write_raw_manifest(self, body):
        (self.project / "PROJECT_HUB.md").write_text("---\n" + body + "\n---\n", encoding="utf-8")

    def write_manifest(self, documents=None, version="0.1", extra=""):
        if documents is None:
            documents = [{"id": "prd", "type": "prd", "title": "Product requirements", "path": "docs/PRD.md"}]
        import yaml
        frontmatter = {
            "phms_version": version,
            "project": {"id": "test-project", "name": "Test project", "description": "Fixture project", "status": "planned"},
            "documents": documents,
        }
        self.write_raw_manifest(yaml.safe_dump(frontmatter, sort_keys=False).rstrip() + extra)

    def run_validator(self):
        return subprocess.run(
            [sys.executable, str(VALIDATOR), str(self.project), "--schema-dir", str(SCHEMA_DIR)],
            capture_output=True, text=True, cwd=REPO_ROOT,
        )

    def assert_rejected(self, expected):
        result = self.run_validator()
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn(expected, result.stdout + result.stderr)
        return result

    def test_valid_project_passes(self):
        result = self.run_validator()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("PHMS validation passed.", result.stdout)

    def test_missing_manifest_fails(self):
        (self.project / "PROJECT_HUB.md").unlink()
        self.assert_rejected("PROJECT_HUB.md: file does not exist")

    def test_missing_required_document_fails(self):
        (self.project / "docs" / "PRD.md").unlink()
        self.assert_rejected("required registered document is missing")

    def test_malformed_yaml_is_rejected(self):
        self.write_raw_manifest("phms_version: [unterminated")
        self.assert_rejected("invalid or unsafe YAML")

    def test_duplicate_yaml_keys_are_rejected(self):
        self.write_raw_manifest('phms_version: "0.1"\nphms_version: "0.1"\nproject: {}\ndocuments: []')
        self.assert_rejected("duplicate YAML key")

    def test_explicit_yaml_tags_are_rejected(self):
        self.write_raw_manifest('phms_version: "0.1"\nproject: !custom {}\ndocuments: []')
        self.assert_rejected("YAML anchors and explicit tags are not permitted")

    def test_yaml_anchors_and_aliases_are_rejected(self):
        self.write_raw_manifest(
            'phms_version: "0.1"\nproject: &project\n  id: test\n  name: Test\n'
            '  description: Fixture\n  status: planned\ndocuments: []\ncopy: *project'
        )
        self.assert_rejected("YAML anchors and explicit tags are not permitted")

    def test_oversized_yaml_is_rejected(self):
        self.write_raw_manifest('phms_version: "0.1"\nproject: {}\ndocuments: []\nx: ' + "a" * (512 * 1024))
        self.assert_rejected("YAML exceeds 524288 bytes")

    def test_excessively_deep_yaml_is_rejected(self):
        nested = "value"
        for _ in range(55):
            nested = "[" + nested + "]"
        self.write_raw_manifest('phms_version: "0.1"\nproject: {}\ndocuments: []\nextra: ' + nested)
        self.assert_rejected("YAML nesting exceeds 50 levels")

    def test_duplicate_document_ids_are_rejected(self):
        docs = [
            {"id": "same", "type": "prd", "title": "One", "path": "docs/PRD.md"},
            {"id": "same", "type": "custom", "title": "Two", "path": "docs/PRD.md"},
        ]
        self.write_manifest(docs)
        self.assert_rejected("duplicate document id")

    def test_changelog_cannot_be_registered_in_manifest(self):
        (self.project / "CHANGELOG.md").write_text("# Changelog\\n", encoding="utf-8")
        self.write_manifest([
            {"id": "changelog", "type": "changelog", "title": "Changelog", "path": "CHANGELOG.md"}
        ])
        self.assert_rejected("is not one of")

    def test_path_traversal_is_rejected(self):
        self.write_manifest([{"id": "prd", "type": "prd", "title": "PRD", "path": "../outside.md"}])
        self.assert_rejected("path must be normalized")

    def test_absolute_document_path_is_rejected(self):
        self.write_manifest([{"id": "prd", "type": "prd", "title": "PRD", "path": "/tmp/outside.md"}])
        self.assert_rejected("path must be normalized")

    def test_backslash_document_path_is_rejected(self):
        self.write_manifest([{"id": "prd", "type": "prd", "title": "PRD", "path": "docs\\\\PRD.md"}])
        self.assert_rejected("path must use forward slashes")

    def test_symlink_document_path_is_rejected(self):
        target = self.project / "docs" / "real.md"
        target.write_text("# Real file\n", encoding="utf-8")
        link = self.project / "docs" / "linked.md"
        try:
            link.symlink_to(target)
        except (OSError, NotImplementedError) as exc:
            self.skipTest(f"symlink creation unavailable on this platform: {exc}")
        self.write_manifest([{"id": "prd", "type": "prd", "title": "PRD", "path": "docs/linked.md"}])
        self.assert_rejected("symlink paths are not permitted")


    def test_http_repository_url_is_rejected(self):
        import yaml
        manifest = yaml.safe_load((self.project / "PROJECT_HUB.md").read_text(encoding="utf-8").split("---")[1])
        manifest["project"]["repository"] = "http://example.com/repo"
        self.write_raw_manifest(yaml.safe_dump(manifest, sort_keys=False).rstrip())
        self.assert_rejected("only HTTPS URLs are permitted")

    def test_http_website_url_is_rejected(self):
        import yaml
        manifest = yaml.safe_load((self.project / "PROJECT_HUB.md").read_text(encoding="utf-8").split("---")[1])
        manifest["project"]["website"] = "http://example.com"
        self.write_raw_manifest(yaml.safe_dump(manifest, sort_keys=False).rstrip())
        self.assert_rejected("only HTTPS URLs are permitted")

    def test_unsupported_phms_version_is_rejected(self):
        self.write_manifest(version="9.9")
        self.assert_rejected("phms_version")

    def test_invalid_roadmap_status_is_rejected(self):
        content = (
            "---\nphms_version: \"0.1\"\ntype: roadmap\ntitle: Roadmap\nstatus: draft\n---\n\n"
            "\x60\x60\x60yaml phms:roadmap\nphms_version: \"0.1\"\nphases:\n"
            "  - id: foundation\n    title: Foundation\n    status: finished\n\x60\x60\x60\n"
        )
        (self.project / "docs" / "PRD.md").write_text(content, encoding="utf-8")
        self.write_manifest([{"id": "prd", "type": "roadmap", "title": "Roadmap", "path": "docs/PRD.md"}])
        self.assert_rejected("is not one of")

    def test_invalid_milestone_status_is_rejected(self):
        content = (
            "\x60\x60\x60yaml phms:milestones\nphms_version: \"0.1\"\n"
            "milestones:\n  - id: mvp\n    title: MVP\n    status: finished\n\x60\x60\x60\n"
        )
        (self.project / "docs" / "PRD.md").write_text(content, encoding="utf-8")
        self.write_manifest([{"id": "milestones", "type": "milestones", "title": "Milestones", "path": "docs/PRD.md"}])
        self.assert_rejected("is not one of")

    def test_milestone_planned_and_actual_dates_are_valid(self):
        content = (
            "```yaml phms:milestones\nphms_version: \"0.1\"\n"
            "milestones:\n  - id: mvp\n    title: MVP\n    status: completed\n"
            "    start_date: \"2027-01-01\"\n    target_date: \"2027-01-31\"\n"
            "    completed_at: \"2027-01-29\"\n```\n"
        )
        (self.project / "docs" / "PRD.md").write_text(content, encoding="utf-8")
        self.write_manifest([{"id": "milestones", "type": "milestones", "title": "Milestones", "path": "docs/PRD.md"}])
        result = self.run_validator()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_invalid_milestone_calendar_date_is_rejected(self):
        content = (
            "```yaml phms:milestones\nphms_version: \"0.1\"\n"
            "milestones:\n  - id: mvp\n    title: MVP\n    status: planned\n"
            "    target_date: \"2027-02-30\"\n```\n"
        )
        (self.project / "docs" / "PRD.md").write_text(content, encoding="utf-8")
        self.write_manifest([{"id": "milestones", "type": "milestones", "title": "Milestones", "path": "docs/PRD.md"}])
        self.assert_rejected("is not a \'date\'")

    def test_completed_at_requires_completed_status(self):
        content = (
            "```yaml phms:milestones\nphms_version: \"0.1\"\n"
            "milestones:\n  - id: mvp\n    title: MVP\n    status: in_progress\n"
            "    completed_at: \"2027-01-29\"\n```\n"
        )
        (self.project / "docs" / "PRD.md").write_text(content, encoding="utf-8")
        self.write_manifest([{"id": "milestones", "type": "milestones", "title": "Milestones", "path": "docs/PRD.md"}])
        self.assert_rejected("completed")

    def test_duplicate_milestone_ids_are_rejected(self):
        content = (
            "\x60\x60\x60yaml phms:milestones\nphms_version: \"0.1\"\n"
            "milestones:\n  - id: mvp\n    title: MVP\n    status: planned\n"
            "  - id: mvp\n    title: Second MVP\n    status: planned\n\x60\x60\x60\n"
        )
        (self.project / "docs" / "PRD.md").write_text(content, encoding="utf-8")
        self.write_manifest([{"id": "milestones", "type": "milestones", "title": "Milestones", "path": "docs/PRD.md"}])
        self.assert_rejected("duplicate milestone id")

    def test_duplicate_exit_criterion_ids_are_rejected(self):
        content = (
            "\x60\x60\x60yaml phms:milestones\nphms_version: \"0.1\"\n"
            "milestones:\n  - id: mvp\n    title: MVP\n    status: planned\n"
            "    exit_criteria:\n      - id: test\n        description: First\n"
            "        status: pending\n      - id: test\n        description: Second\n"
            "        status: pending\n\x60\x60\x60\n"
        )
        (self.project / "docs" / "PRD.md").write_text(content, encoding="utf-8")
        self.write_manifest([{"id": "milestones", "type": "milestones", "title": "Milestones", "path": "docs/PRD.md"}])
        self.assert_rejected("duplicate exit criterion id")

    def test_html_and_script_markdown_is_not_executed_or_modified(self):
        content = '# HTML fixture\n\n<script>alert("must remain inert")</script>\n<img src="x" onerror="alert(1)">\n'
        (self.project / "docs" / "PRD.md").write_text(content, encoding="utf-8")
        result = self.run_validator()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual((self.project / "docs" / "PRD.md").read_text(encoding="utf-8"), content)


if __name__ == "__main__":
    unittest.main()
