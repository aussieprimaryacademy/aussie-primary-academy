"""Temporary-hold tests (Batch 1). Run from scripts/: python -m unittest test_temporary_holds"""
import tempfile
import unittest
from pathlib import Path

from worksheet_page_paths import (
    TEMPORARY_HOLD_PDFS,
    is_temporarily_held_pdf,
    validate_temporary_holds,
)

ELECTRICAL = "worksheets/year-6/science/year6-electrical-circuits-worksheet-free-printable-australia-colour.pdf"
COMPARE = "worksheets/year-1/maths/year-1-maths-compare-length-mass-capacity-duration-ac9m1m01-free-printable.pdf"
MEASURE = "worksheets/year-1/maths/year-1-maths-measure-length-uniform-informal-units-ac9m1m02-free-printable.pdf"
NAPLAN = "worksheets/year-5/english/naplan-practice-reading-worksheet-year-5-free-printable-australia.pdf"


class TemporaryHoldTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        for relative in (ELECTRICAL, COMPARE, MEASURE, NAPLAN):
            path = self.root / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(b"pdf")

    def tearDown(self):
        self.temp.cleanup()

    def test_exactly_three_active_holds_naplan_staged_only(self):
        self.assertEqual(TEMPORARY_HOLD_PDFS, frozenset({ELECTRICAL, COMPARE, MEASURE}))
        self.assertNotIn(NAPLAN, TEMPORARY_HOLD_PDFS)

    def test_exact_paths_are_held(self):
        for relative in (ELECTRICAL, COMPARE, MEASURE):
            self.assertTrue(is_temporarily_held_pdf(self.root / relative, self.root))

    def test_near_miss_and_same_name_different_folder_are_not_held(self):
        near_miss = self.root / "worksheets/year-6/science/year6-electrical-circuits-worksheet-free-printable-australia-colour-v2.pdf"
        other_folder = self.root / "worksheets/year-2/maths" / Path(MEASURE).name
        self.assertFalse(is_temporarily_held_pdf(near_miss, self.root))
        self.assertFalse(is_temporarily_held_pdf(other_folder, self.root))
        self.assertFalse(is_temporarily_held_pdf(self.root / NAPLAN, self.root))

    def test_validate_passes_when_all_held_files_exist(self):
        self.assertEqual(validate_temporary_holds(self.root), tuple(sorted(TEMPORARY_HOLD_PDFS)))

    def test_typo_or_missing_hold_fails_loudly(self):
        typo = frozenset({ELECTRICAL.replace("electrical", "electricl")})
        with self.assertRaises(RuntimeError):
            validate_temporary_holds(self.root, typo)

    def test_malformed_hold_paths_fail_loudly(self):
        for bad in ("../worksheets/x.pdf", "/worksheets/x.pdf", "worksheets/x.html", "./worksheets/x.pdf"):
            with self.assertRaises(RuntimeError):
                validate_temporary_holds(self.root, frozenset({bad}))

    def test_both_generators_are_wired_to_the_hold(self):
        here = Path(__file__).parent
        catalogue = (here / "generate-worksheet-index.py").read_text(encoding="utf-8")
        year_pages = (here / "generate-year-pages.py").read_text(encoding="utf-8")
        for source in (catalogue, year_pages):
            self.assertIn("validate_temporary_holds(ROOT)", source)
            self.assertIn("is_temporarily_held_pdf", source)
        # update() and update_foundation() both filter.
        self.assertGreaterEqual(year_pages.count("not is_temporarily_held_pdf(p, ROOT)"), 2)


if __name__ == "__main__":
    unittest.main()
