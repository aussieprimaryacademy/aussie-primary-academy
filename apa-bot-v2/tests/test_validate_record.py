"""Unit tests for the APA Bot V2 worksheet record validator."""

import copy
import json
import tempfile
import unittest
from pathlib import Path

from validate_record import semantic_errors, validate

ROOT = Path(__file__).resolve().parents[1]
SCHEMA = ROOT / "schemas" / "worksheet-record.schema.json"
FIXTURE = ROOT / "examples" / "year-6-science-electrical-circuits.json"


class WorksheetRecordValidatorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.record = json.loads(FIXTURE.read_text(encoding="utf-8"))

    def validate_mutation(self, record):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "record.json"
            path.write_text(json.dumps(record), encoding="utf-8")
            return validate(SCHEMA, path)

    def test_schema_and_pending_pilot_fixture_validate(self):
        self.assertEqual(validate(SCHEMA, FIXTURE), [])

    def test_missing_required_field_fails_schema_validation(self):
        record = copy.deepcopy(self.record)
        del record["identity"]["title"]
        self.assertTrue(any("title" in item for item in self.validate_mutation(record)))

    def test_unknown_field_fails_schema_validation(self):
        record = copy.deepcopy(self.record)
        record["unexpected_field"] = "not allowed"
        self.assertTrue(any("unexpected_field" in item for item in self.validate_mutation(record)))

    def test_verified_claim_without_evidence_fails(self):
        record = copy.deepcopy(self.record)
        record["curriculum"]["code_verification"]["status"] = "verified"
        record["curriculum"]["code_verification"]["evidence"] = []
        self.assertTrue(any("verified status requires evidence" in item
                            for item in semantic_errors(record)))

    def test_pass_without_evidence_fails(self):
        record = copy.deepcopy(self.record)
        record["qa"]["checks"][0]["status"] = "PASS"
        record["qa"]["checks"][0]["evidence"] = []
        self.assertTrue(any("PASS status requires evidence" in item
                            for item in semantic_errors(record)))

    def test_published_without_owner_approval_fails(self):
        record = copy.deepcopy(self.record)
        record["publication"]["release_status"] = "published"
        self.assertTrue(any("owner_approved=true" in item
                            for item in semantic_errors(record)))

    def test_published_without_qa_pass_fails(self):
        record = copy.deepcopy(self.record)
        record["publication"]["release_status"] = "published"
        record["publication"]["owner_approved"] = True
        record["record_status"] = "approved"
        self.assertTrue(any("qa.overall_status=PASS" in item
                            for item in semantic_errors(record)))


if __name__ == "__main__":
    unittest.main()
