import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator

SCHEMA_DIR = Path(__file__).resolve().parents[1] / "schema"
DRAFT_2020_12 = "https://json-schema.org/draft/2020-12/schema"


class SchemaIntegrityTests(unittest.TestCase):
    def test_every_schema_declares_draft_2020_12(self):
        schema_files = sorted(SCHEMA_DIR.glob("*.schema.json"))
        self.assertTrue(schema_files, "No JSON Schema files were found")

        for path in schema_files:
            with self.subTest(schema=path.name):
                schema = json.loads(path.read_text(encoding="utf-8"))
                self.assertEqual(schema.get("$schema"), DRAFT_2020_12)

    def test_changelog_is_not_a_manifest_document_type(self):
        schema = json.loads((SCHEMA_DIR / "project-hub.schema.json").read_text(encoding="utf-8"))
        allowed_types = schema["properties"]["documents"]["items"]["properties"]["type"]["enum"]
        self.assertNotIn("changelog", allowed_types)


    def test_every_schema_is_valid_under_draft_2020_12(self):
        schema_files = sorted(SCHEMA_DIR.glob("*.schema.json"))
        self.assertTrue(schema_files, "No JSON Schema files were found")

        for path in schema_files:
            with self.subTest(schema=path.name):
                schema = json.loads(path.read_text(encoding="utf-8"))
                Draft202012Validator.check_schema(schema)


if __name__ == "__main__":
    unittest.main()
