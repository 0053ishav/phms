import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
VALIDATOR = REPO_ROOT / 'tools' / 'validate_phms.py'
SCHEMA_DIR = REPO_ROOT / 'schema'


class ValidatorCliTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.project = Path(self.temp_dir.name) / 'project'
        self.project.mkdir()
        (self.project / 'docs').mkdir()
        self.write_manifest()
        (self.project / 'docs' / 'PRD.md').write_text('# Product requirements\n', encoding='utf-8')

    def tearDown(self):
        self.temp_dir.cleanup()

    def write_manifest(self, documents=None, version='0.1', extra=''):
        if documents is None:
            documents = [{'id': 'prd', 'type': 'prd', 'title': 'Product requirements', 'path': 'docs/PRD.md'}]
        import yaml
        frontmatter = {'phms_version': version, 'project': {'id': 'test-project', 'name': 'Test project', 'description': 'Fixture project', 'status': 'planned'}, 'documents': documents}
        text = yaml.safe_dump(frontmatter, sort_keys=False)
        (self.project / 'PROJECT_HUB.md').write_text('---\n' + text + '---\n' + extra, encoding='utf-8')

    def run_validator(self):
        return subprocess.run([sys.executable, str(VALIDATOR), str(self.project), '--schema-dir', str(SCHEMA_DIR)], capture_output=True, text=True, cwd=REPO_ROOT)

    def test_valid_project_passes(self):
        result = self.run_validator()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn('PHMS validation passed.', result.stdout)

    def test_missing_required_document_fails(self):
        (self.project / 'docs' / 'PRD.md').unlink()
        result = self.run_validator()
        self.assertEqual(result.returncode, 1)
        self.assertIn('required registered document is missing', result.stdout)

    def test_path_traversal_is_rejected(self):
        self.write_manifest([{'id': 'prd', 'type': 'prd', 'title': 'PRD', 'path': '../outside.md'}])
        result = self.run_validator()
        self.assertEqual(result.returncode, 1)
        self.assertIn('path must be normalized', result.stdout)

    def test_duplicate_document_ids_are_rejected(self):
        docs = [{'id': 'same', 'type': 'prd', 'title': 'One', 'path': 'docs/PRD.md'}, {'id': 'same', 'type': 'custom', 'title': 'Two', 'path': 'docs/PRD.md'}]
        self.write_manifest(docs)
        result = self.run_validator()
        self.assertEqual(result.returncode, 1)
        self.assertIn('duplicate document id', result.stdout)

    def test_duplicate_yaml_keys_are_rejected(self):
        (self.project / 'PROJECT_HUB.md').write_text('---\nphms_version: "0.1"\nphms_version: "0.1"\nproject: {}\ndocuments: []\n---\n', encoding='utf-8')
        result = self.run_validator()
        self.assertEqual(result.returncode, 1)
        self.assertIn('duplicate YAML key', result.stdout)

    def test_unsupported_phms_version_is_rejected(self):
        self.write_manifest(version='9.9')
        result = self.run_validator()
        self.assertEqual(result.returncode, 1)
        self.assertIn('phms_version', result.stdout)

    def test_invalid_roadmap_status_is_rejected(self):
        (self.project / 'docs' / 'PRD.md').write_text('```yaml phms:roadmap\nphms_version: "0.1"\nphases:\n  - id: foundation\n    title: Foundation\n    status: finished\n```\n', encoding='utf-8')
        docs = [{'id': 'prd', 'type': 'roadmap', 'title': 'Roadmap', 'path': 'docs/PRD.md'}]
        self.write_manifest(docs)
        result = self.run_validator()
        self.assertEqual(result.returncode, 1)
        self.assertIn('is not one of', result.stdout)

    def test_yaml_aliases_are_rejected(self):
        (self.project / 'PROJECT_HUB.md').write_text('---\nphms_version: "0.1"\nproject: &project\n  id: test-project\n  name: Test\n  description: Fixture\n  status: planned\ndocuments: []\ncopy: *project\n---\n', encoding='utf-8')
        result = self.run_validator()
        self.assertEqual(result.returncode, 1)
        self.assertIn('YAML anchors and explicit tags are not permitted', result.stdout)


if __name__ == '__main__':
    unittest.main()
